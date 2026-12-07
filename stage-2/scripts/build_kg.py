"""Convert Epoch AI's Data on AI Models CSV into the aim knowledge graph (ABox).

Rules: Stage 1 data dictionary (stage-1-specification.md, section 3.2) plus the
edge-case rules approved on 27 Nov 2026 (see claude/cmm304-log-stage2.md).
Run from the repo root:  python3 stage-2/scripts/build_kg.py
Inputs:  stage-2/data/source/all_ai_models.csv (Epoch AI, CC BY 4.0, downloaded 22 Nov 2026)
Outputs: stage-2/data/aim-data.ttl, stage-2/data/conversion-report.md,
         stage-2/data/wikidata-check.rq (query to verify the country links)
"""
import csv
import re
from collections import Counter, defaultdict
from decimal import Decimal

CSV = "stage-2/data/source/all_ai_models.csv"
OUT = "stage-2/data/aim-data.ttl"
REPORT = "stage-2/data/conversion-report.md"
WDCHECK = "stage-2/data/wikidata-check.rq"

NS = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#"
SCHEMA = NS.rstrip("#")
DATA = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim/data/"

RELEASE = {
    "Open weights (unrestricted)": "OpenUnrestricted",
    "Open weights (restricted use)": "OpenRestricted",
    "Open weights (non-commercial)": "OpenNonCommercial",
    "API access": "APIAccess",
    "Hosted access (no API)": "HostedAccess",
}
CONFIDENCE = {"Confident": "Confident", "Likely": "Likely", "Speculative": "Speculative", "Unknown": "Unknown"}
SECTOR = {"Industry": "Industry", "Academia": "Academia",
          "Research collective": "ResearchCollective", "Government": "Government"}

# Tasks whose output is text (approved list of 36, 27 Nov 2026)
TEXT_TASKS = {
    "Language modeling/generation", "Language modeling", "Language generation", "Japanese language modeling",
    "Text autocompletion", "Constrained text output", "Chat", "Question answering", "(Visual) Question answering",
    "Visual question answering", "Audio question answering", "Protein question answering", "Translation",
    "Morse translation", "Text summarization", "Retrieval-augmented generation", "Code generation", "Coding",
    "Code autocompletion", "Code edit prediction", "Reasoning", "Quantitative reasoning", "Mathematical reasoning",
    "Mathematical problem solving", "Automated theorem proving", "Theorem proving", "Proof writing",
    "Proof generation", "Image captioning", "Video description", "Vision-language generation",
    "Character recognition (OCR)", "Speech recognition (ASR)", "Speech-to-text", "Transcription",
    "Verb conjugation",
}
SPEECH_TASKS = {"Speech synthesis", "Text-to-speech (TTS)", "Speech-to-speech"}
IMAGE_TASKS = {"Image generation", "Text-to-image"}
VIDEO_TASKS = {"Video generation", "Text-to-video"}

# Wikidata items for Epoch's country values (checked with stage-2/data/wikidata-check.rq)
WIKIDATA = {
    "United States of America": "Q30", "China": "Q148", "France": "Q142", "Canada": "Q16",
    "United Kingdom": "Q145", "South Korea": "Q884", "Hong Kong": "Q8646", "Japan": "Q17",
    "Germany": "Q183", "Singapore": "Q334", "Russia": "Q159", "United Arab Emirates": "Q878",
    "Thailand": "Q869", "Israel": "Q801", "Switzerland": "Q39", "India": "Q668", "Netherlands": "Q55",
    "Poland": "Q36", "Taiwan": "Q865", "Austria": "Q40", "Saudi Arabia": "Q851", "Spain": "Q29",
    "Finland": "Q33", "Lebanon": "Q822", "Ukraine": "Q212", "Sweden": "Q34", "Australia": "Q408",
    "Indonesia": "Q252", "Belgium": "Q31", "Czechia": "Q213", "Greece": "Q41", "Bulgaria": "Q219",
    "Hungary": "Q28", "Norway": "Q20", "Ireland": "Q27",
}
NO_COUNTRY = {"Multinational"}  # not a country: no basedIn link


def split_names(s):
    """Split on commas NOT followed by a space (Epoch separates names with ',';
    names such as 'Co., Ltd.' keep their ', ')."""
    return [x.strip() for x in re.split(r",(?! )", s.replace("\n", " ")) if x.strip()]


def split_values(s):
    return [x.strip() for x in s.split(",") if x.strip()]


def slug(name):
    s = re.sub(r"[^A-Za-z0-9.\-]+", "_", name).strip("_.")
    return s or "unnamed"


_taken = {}


def unique_iri(kind, key, name):
    """One IRI per key; a name whose tidied form is already taken gets -2, -3 ...
    (e.g. 'Command R' and 'Command R+' would otherwise both become Command_R)."""
    reg = _taken.setdefault(kind, {})
    if key in reg:
        return reg[key]
    base, n = slug(name), 1
    used = set(reg.values())
    iri = f"<{DATA}{kind}/{base}>"
    while iri in used:
        n += 1
        iri = f"<{DATA}{kind}/{base}-{n}>"
    reg[key] = iri
    return iri


def org_iri(name):
    return unique_iri("org", name, name)


def lit(text, lang=True):
    t = text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")
    return f'"{t}"@en' if lang else f'"{t}"'


def decimal(value):
    d = Decimal(value.strip())
    out = format(d, "f")
    if "." in out:
        out = out.rstrip("0").rstrip(".")
    return f'"{out}"^^xsd:decimal'


def date_time(value):
    v = value.strip()
    if len(v) == 10:
        return f'"{v}T00:00:00Z"^^xsd:dateTime'
    return f'"{v.replace(" ", "T")}"^^xsd:dateTime'


def in_scope(r):
    return ("Language" in r["Domain"]
            and r["Model accessibility"] not in ("Unreleased", "Limited access")
            and bool(set(split_values(r["Task"])) & TEXT_TASKS))


def main():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    scope = [r for r in rows if in_scope(r)]
    first_row = {}
    for r in rows:
        first_row.setdefault(r["Model"].strip(), r)

    # Model IRIs (second record with the same name gets "-2")
    seen, model_iri, dupes = Counter(), {}, []
    for r in scope:
        n = r["Model"].strip()
        seen[n] += 1
        if seen[n] > 1:
            dupes.append(n)
        model_iri[id(r)] = unique_iri("model", ("row", id(r)), n)
    scope_iri_by_name = {}
    for r in scope:
        scope_iri_by_name.setdefault(r["Model"].strip(), model_iri[id(r)])

    # Organisation sector and country: per-organisation values (approved rules)
    def resolve(col, rows_):
        val, unresolved_rows = defaultdict(set), 0
        for r in rows_:
            o, c = split_names(r["Organization"]), split_values(r[col])
            if not o or not c:
                continue
            if len(o) == len(c):
                for a, b in zip(o, c):
                    val[a].add(b)
            elif len(o) == 1:
                val[o[0]].update(c)
            elif len(set(c)) == 1:
                for a in o:
                    val[a].add(c[0])
            else:
                unresolved_rows += 1
        return val, unresolved_rows

    # All CSV rows are used as evidence: the same organisation's values in other records
    sector, sector_unres = resolve("Organization categorization", rows)
    country, country_unres = resolve("Country (of organization)", rows)

    triples = []
    orgs_used = set()
    parents_out, parents_missing, cases = {}, [], []

    def add(subject, preds):
        triples.append(subject + "\n    " + " ;\n    ".join(preds) + " .\n")

    # In-scope models
    for r in scope:
        m = model_iri[id(r)]
        p = ["a aim:AIModel", f"rdfs:label {lit(r['Model'].strip())}"]
        for o in split_names(r["Organization"]):
            orgs_used.add(o)
            p.append(f"aim:developedBy {org_iri(o)}")
        if r["Model accessibility"] in RELEASE:
            p.append(f"aim:hasReleaseType aim:{RELEASE[r['Model accessibility']]}")
        tasks = set(split_values(r["Task"]))
        p.append("aim:generates aim:Text")
        for tset, mod in ((SPEECH_TASKS, "Speech"), (IMAGE_TASKS, "Image"), (VIDEO_TASKS, "Video")):
            if tasks & tset:
                p.append(f"aim:generates aim:{mod}")
        if r["Training compute (FLOP)"].strip():
            p.append(f"aim:trainingCompute {decimal(r['Training compute (FLOP)'])}")
        if r["Finetune compute (FLOP)"].strip():
            p.append(f"aim:fineTuneCompute {decimal(r['Finetune compute (FLOP)'])}")
        if r["Publication date"].strip():
            p.append(f"aim:releaseDate {date_time(r['Publication date'])}")
        if r["Confidence"].strip() in CONFIDENCE:
            p.append(f"aim:hasComputeConfidence aim:{CONFIDENCE[r['Confidence'].strip()]}")
        for url in re.split(r"\s+", r["Link"].strip()):
            if url.startswith("http"):
                p.append(f"aim:sourceLink {lit(url, lang=False)}^^xsd:anyURI")
        if r["Last modified"].strip():
            p.append(f"aim:epochLastModified {date_time(r['Last modified'])}")
        for parent in split_names(r["Base model"]):
            if parent in scope_iri_by_name:
                p.append(f"aim:fineTunedFrom {scope_iri_by_name[parent]}")
            else:
                iri = unique_iri("model", ("parent", parent), parent)
                parents_out[parent] = iri
                p.append(f"aim:fineTunedFrom {iri}")
                if parent not in first_row:
                    parents_missing.append((r["Model"].strip(), parent))
        add(m, p)

    # Parents outside scope: label, developer and training compute only (approved rule 3)
    for parent, iri in sorted(parents_out.items()):
        p = ["a aim:AIModel", f"rdfs:label {lit(parent)}"]
        pr = first_row.get(parent)
        if pr:
            for o in split_names(pr["Organization"]):
                orgs_used.add(o)
                p.append(f"aim:developedBy {org_iri(o)}")
            if pr["Training compute (FLOP)"].strip():
                p.append(f"aim:trainingCompute {decimal(pr['Training compute (FLOP)'])}")
        add(iri, p)

    # Organisations
    no_sector, no_country, unknown_countries = [], [], set()
    countries_used = set()
    for o in sorted(orgs_used):
        p = ["a aim:Organisation", f"rdfs:label {lit(o)}"]
        for s in sorted(sector.get(o, ())):
            if s in SECTOR:
                p.append(f"aim:hasOrganisationType aim:{SECTOR[s]}")
        if not sector.get(o):
            no_sector.append(o)
        for c in sorted(country.get(o, ())):
            if c in NO_COUNTRY:
                continue
            if c not in WIKIDATA:
                unknown_countries.add(c)
                continue
            countries_used.add(c)
            p.append(f"aim:basedIn <{DATA}country/{slug(c)}>")
        if not country.get(o):
            no_country.append(o)
        add(org_iri(o), p)

    # Countries, linked to Wikidata
    for c in sorted(countries_used):
        add(f"<{DATA}country/{slug(c)}>",
            ["a aim:Country", f"rdfs:label {lit(c)}", f"owl:sameAs <http://www.wikidata.org/entity/{WIKIDATA[c]}>"])

    # Compute consistency check (report only; Epoch figures unchanged). Tolerance fixed before running: 1%.
    for r in scope:
        ft, tot = r["Finetune compute (FLOP)"].strip(), r["Training compute (FLOP)"].strip()
        for parent in split_names(r["Base model"]):
            pr = first_row.get(parent)
            if ft and tot and pr and pr["Training compute (FLOP)"].strip():
                pc, f, t = float(pr["Training compute (FLOP)"]), float(ft), float(tot)
                diff = abs(t - (pc + f)) / t
                cases.append((r["Model"].strip(), parent, t, pc, f, diff))

    header = f"""@prefix aim: <{NS}> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .

# Generated by stage-2/scripts/build_kg.py from Epoch AI's Data on AI Models. Do not edit by hand.

<{DATA.rstrip('/')}> a owl:Ontology ;
    owl:imports <{SCHEMA}> ;
    dcterms:title "AI models under the EU AI Act GPAI rules: knowledge graph"@en ;
    dcterms:source <https://epoch.ai/data/ai-models> ;
    dcterms:license <https://creativecommons.org/licenses/by/4.0/> ;
    dcterms:creator "Solomon Odubanjo" ;
    rdfs:comment "Instances converted from Epoch AI, Data on AI Models (CC BY 4.0), downloaded 22 November 2026, by stage-2/scripts/build_kg.py."@en .

"""
    open(OUT, "w", encoding="utf-8").write(header + "\n".join(triples))

    # Wikidata check query
    values = " ".join(f'(wd:{WIKIDATA[c]} "{c}")' for c in sorted(countries_used))
    open(WDCHECK, "w", encoding="utf-8").write(
        "# Paste into https://query.wikidata.org . Every row should show matching names.\n"
        "SELECT ?item ?epochName ?wikidataLabel WHERE {\n"
        f"  VALUES (?item ?epochName) {{ {values} }}\n"
        '  ?item rdfs:label ?wikidataLabel . FILTER(lang(?wikidataLabel) = "en")\n}\n')

    # Report
    G = [r for r in scope if r["Training compute (FLOP)"].strip() and float(r["Training compute (FLOP)"]) > 1e23]
    flagged = [c for c in cases if c[5] > 0.01]
    lines = [
        "# Conversion report (generated by stage-2/scripts/build_kg.py)", "",
        f"- CSV rows: {len(rows)}; in scope (Language domain, released, text-output task): {len(scope)}",
        f"- Above 10^23 FLOP in scope: {len(G)}; above 10^25: {sum(1 for r in G if float(r['Training compute (FLOP)']) > 1e25)}",
        f"- Parents outside scope added with minimal data: {len(parents_out)}",
        f"- Parent names not found in the CSV: {len(parents_missing)} {parents_missing}",
        f"- Duplicate model names (second record given '-2'): {dupes}",
        f"- Organisations: {len(orgs_used)}; without a sector: {len(no_sector)}; without a country: {len(no_country)}",
        f"- Rows where sector values could not be matched to organisations: {sector_unres}; country: {country_unres}",
        f"- Country values with no Wikidata mapping: {sorted(unknown_countries)}",
        f"- Countries linked: {len(countries_used)}",
        "", "## Organisation names containing ', ' (kept whole)", "",
        *[f"- {o}" for o in sorted(o for o in orgs_used if ", " in o)],
        "", "## Organisations without a sector", "", *[f"- {o}" for o in no_sector],
        "", "## Organisations without a country", "", *[f"- {o}" for o in no_country],
        "", "## Compute consistency (total vs parent + fine-tune; tolerance 1%, fixed before running)", "",
        f"Checked {len(cases)} fine-tune/parent pairs; {len(flagged)} differ by more than 1%.", "",
        "| Model | Parent | Total | Parent | Fine-tune | Difference |", "|---|---|---|---|---|---|",
        *[f"| {a} | {b} | {t:.3g} | {pc:.3g} | {f:.3g} | {d:.1%} |" for a, b, t, pc, f, d in flagged],
    ]
    open(REPORT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"Wrote {OUT} ({len(scope)} models in scope, {len(parents_out)} parents, {len(orgs_used)} organisations, "
          f"{len(countries_used)} countries)")


if __name__ == "__main__":
    main()
