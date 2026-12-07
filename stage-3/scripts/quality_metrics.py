"""Stage 3 quality metrics, measured directly from the Turtle files (no reasoner needed).

Dimensions follow Topic 9 (Zaveri et al. LOD quality dimensions as used in the lecture).
Run from the repo root:  python3 stage-3/scripts/quality_metrics.py
Output: stage-3/quality-metrics-results.md
Reasoner-dependent checks (consistency, class counts) are in stage-2/data/reasoning-output.txt.
"""
import re
from collections import Counter

SCHEMA = open("stage-2/aim.ttl", encoding="utf-8").read()
DATA = open("stage-2/data/aim-data.ttl", encoding="utf-8").read()
try:  # reasoner output and R3 results, if already produced
    INFERRED = open("stage-2/data/aim-inferred.ttl", encoding="utf-8").read()
except FileNotFoundError:
    INFERRED = ""
OUT = "stage-3/quality-metrics-results.md"


def blocks(text, start):
    """Statement blocks whose subject starts with `start` (leading prefix/comment lines skipped)."""
    out = []
    for b in text.split(" .\n"):
        lines = b.strip().split("\n")
        k = next((n for n, l in enumerate(lines) if l.startswith(start)), None)
        if k is not None:
            out.append("\n".join(lines[k:]))
    return out


def objs(b, p):
    return re.findall(r"aim:" + p + r' ("(?:[^"\\]|\\.)*"(?:\^\^\S+|@en)?|<[^>]+>|aim:\w+)', b)


# Schema terms
terms = {}
for b in blocks(SCHEMA, "aim:"):
    head = b.strip().split("\n")[0]
    name = head.split()[0][4:]
    kind = "class" if "owl:Class" in head else "object property" if "owl:ObjectProperty" in head else \
        "data property" if "owl:DatatypeProperty" in head else "individual"
    terms[name] = (kind, "rdfs:label" in b, "rdfs:comment" in b, "rdfs:isDefinedBy" in b)

D = {b.strip().split("\n")[0]: b for b in blocks(DATA, "<http") if "a owl:Ontology" not in b}
models = {i: b for i, b in D.items() if "\n    a aim:AIModel" in b}
inscope = {i: b for i, b in models.items() if "aim:generates" in b}
orgs = {i: b for i, b in D.items() if "a aim:Organisation" in b}
countries = {i: b for i, b in D.items() if "a aim:Country" in b}


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.1f}%)"


def comp(b):
    v = objs(b, "trainingCompute")
    return int(v[0].split('"')[1]) if v else 0


gpai = {i for i, b in inscope.items() if comp(b) > 10 ** 23}

rows = []
# Understandability
lab = sum(1 for t in terms.values() if t[1] and t[2])
rows.append(("Understandability", "Schema terms with an English label and a definition (rdfs:comment)",
             pct(lab, len(terms))))
rows.append(("Understandability", "Schema terms with a source (rdfs:isDefinedBy)",
             pct(sum(1 for t in terms.values() if t[3]), len(terms))))
rows.append(("Understandability", "Data individuals with a label",
             pct(sum(1 for b in D.values() if "rdfs:label" in b), len(D))))
# Schema completeness: terms used by the data
used = set(re.findall(r"aim:(\w+)", DATA + INFERRED))
for b in blocks(SCHEMA, "aim:"):  # value-set classes count as used when their values are used
    head = b.strip().split("\n")[0].split()
    if "owl:NamedIndividual" in b and head[0][4:] in used:
        used.update(re.findall(r"aim:(\w+)", " ".join(head[2:])))
    if "aim:deadlineDate" in b:
        used.add("deadlineDate")
unused = sorted(n for n, t in terms.items() if t[0] in ("class", "object property", "data property") and n not in used)
src = "aim-data.ttl + aim-inferred.ttl" if INFERRED else "aim-data.ttl only (reasoner output not yet produced)"
rows.append(("Schema completeness", f"Schema classes and properties never used ({src})",
             f"{len(unused)}: {', '.join(unused) or 'none'}"
             + ("; SubstantiallyModifiedModel is assigned only by rule R3 in Fuseki (1 model, Emu3.5)"
                if "SubstantiallyModifiedModel" in unused else "")))
# Property completeness (in-scope models)
for p, label in (("developedBy", "developer"), ("trainingCompute", "training compute"),
                 ("releaseDate", "release date"), ("hasReleaseType", "release type"),
                 ("hasComputeConfidence", "confidence rating"), ("sourceLink", "source link"),
                 ("epochLastModified", "last-modified date")):
    rows.append(("Property completeness", f"In-scope models with a {label}",
                 pct(sum(1 for b in inscope.values() if objs(b, p)), len(inscope))))
for p, label in (("trainingCompute", "training compute"), ("hasComputeConfidence", "confidence rating")):
    rows.append(("Property completeness", f"General-purpose-level models with a {label}",
                 pct(sum(1 for i in gpai if objs(inscope[i], p)), len(gpai))))
rows.append(("Property completeness", "Organisations with a sector",
             pct(sum(1 for b in orgs.values() if objs(b, "hasOrganisationType")), len(orgs))))
rows.append(("Property completeness", "Organisations with a country",
             pct(sum(1 for b in orgs.values() if objs(b, "basedIn")), len(orgs))))
# Linkability
rows.append(("Linkability", "Countries linked to Wikidata (owl:sameAs)",
             pct(sum(1 for b in countries.values() if "owl:sameAs" in b), len(countries))))
linked_orgs = set(o for b in models.values() for o in objs(b, "developedBy"))
rows.append(("Linkability", "Organisations linked to at least one model", pct(len(linked_orgs & set(orgs)), len(orgs))))
# Validity (constraint checks)
multi = [i for i, b in models.items() if len(objs(b, "trainingCompute")) > 1]
rows.append(("Validity", "Models with more than one training-compute value (functional property)", str(len(multi))))
pairs = {(i, p) for i, b in models.items() for p in objs(b, "fineTunedFrom")}
rows.append(("Validity", "fineTunedFrom pairs in both directions or self-links (asymmetric property)",
             str(sum(1 for i, p in pairs if (p, i) in pairs or i == p))))
over = [i for i, b in inscope.items() if objs(b, "fineTuneCompute") and comp(b) and
        int(objs(b, "fineTuneCompute")[0].split('"')[1]) > comp(b)]
rows.append(("Validity", "Models whose fine-tune compute exceeds their total training compute",
             f"{len(over)}: " + ", ".join(re.search(r'rdfs:label "([^"]+)"', inscope[i]).group(1) for i in over)))
dates = sorted(objs(b, "releaseDate")[0].split('"')[1][:10] for b in inscope.values() if objs(b, "releaseDate"))
rows.append(("Validity", "Release dates range", f"{dates[0]} to {dates[-1]}"))
# Timeliness
lm = sorted(objs(b, "epochLastModified")[0].split('"')[1][:10] for b in inscope.values() if objs(b, "epochLastModified"))
rows.append(("Timeliness", "Epoch record last-modified dates (in scope)", f"{lm[0]} to {lm[-1]}; median {lm[len(lm) // 2]}"))
# Conciseness
labels = Counter(re.search(r'rdfs:label "((?:[^"\\]|\\.)*)"', b).group(1) for b in models.values())
rows.append(("Conciseness", "Model labels used by more than one individual",
             ", ".join(f"{k} ({v})" for k, v in labels.items() if v > 1) or "none"))
# Representativeness (bias)
org_country = {i: [c for c in objs(b, "basedIn")] for i, b in orgs.items()}
cl = {i: re.search(r'rdfs:label "([^"]+)"', b).group(1) for i, b in countries.items()}
cc = Counter()
for i in gpai:
    cs = {cl[c] for o in objs(inscope[i], "developedBy") for c in org_country.get(o, [])}
    for c in cs:
        cc[c] += 1
top = ", ".join(f"{k} {v}" for k, v in cc.most_common(4))
rows.append(("Representativeness", "Country of developers of general-purpose-level models (model counted once per country)",
             f"{top} (of {len(gpai)})"))
rows.append(("Representativeness", "Languages of labels and definitions", "English only"))
# Population completeness (approved 7 Dec): no independent list of all AI models exists
rows.append(("Population completeness", "Real-world coverage of AI models",
             "Not measured: no independent reference list exists; coverage is Epoch's"))
rows.append(("Population completeness", "Epoch's published list of models above 10^25 FLOP (33, June 2025) found as systemic-risk models",
             "12/33; 15 have no compute figure in the dataset; 5 out of scope (unreleased or no text output); 1 below 10^25 (stage-3/population-check.md)"))

lines = ["# Quality metrics (generated by stage-3/scripts/quality_metrics.py)", "",
         "| Dimension | Metric | Result |", "|---|---|---|"]
lines += [f"| {a} | {b} | {c} |" for a, b, c in rows]
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
