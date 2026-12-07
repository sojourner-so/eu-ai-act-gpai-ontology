"""Consistency audit across all stages: every number, term, rule, citation and file reference.

Recomputes facts from the Epoch CSV independently (no project code reused), then checks that the
Stage 1 specification, the ontology, the knowledge graph, HermiT's output, the SPARQL queries and
their Fuseki results, the diagram, the web app and the write-up drafts all agree.
Run from the repo root:  python3 stage-3/scripts/audit.py [path/to/drafts.md]
Prints PASS/FAIL per check and a summary. Exit code 1 if anything fails.
"""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

DRAFTS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
SPEC = Path("stage-1-specification.md").read_text(encoding="utf-8")
TTL = Path("stage-2/aim.ttl").read_text(encoding="utf-8")
DATA = Path("stage-2/data/aim-data.ttl").read_text(encoding="utf-8")
INF = Path("stage-2/data/aim-inferred.ttl").read_text(encoding="utf-8")
CQRES = Path("stage-3/cq-results.md").read_text(encoding="utf-8")
METRICS = Path("stage-3/quality-metrics-results.md").read_text(encoding="utf-8")
REPORT = Path("stage-2/data/conversion-report.md").read_text(encoding="utf-8")
APP = Path("stage-4/app/app.py").read_text(encoding="utf-8")
DRAFT = DRAFTS.read_text(encoding="utf-8") if DRAFTS else ""
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


# ------------------------------------------------------------------ A. independent recount from the CSV
rows = list(csv.DictReader(open("stage-2/data/source/all_ai_models.csv", encoding="utf-8")))
TEXT = set(re.findall(r'"([^"]+)"', re.search(r"TEXT_TASKS = \{(.*?)\}", Path("stage-2/scripts/build_kg.py").read_text(), re.S).group(1)))
check("A0 text-output task list has 36 entries", len(TEXT) == 36, len(TEXT))
tasks = lambda r: {t.strip() for t in r["Task"].split(",") if t.strip()}
released = lambda r: r["Model accessibility"] not in ("Unreleased", "Limited access")
S = [r for r in rows if "Language" in r["Domain"] and released(r) and tasks(r) & TEXT]
f = lambda r: float(r["Training compute (FLOP)"]) if r["Training compute (FLOP)"].strip() else 0.0
G = [r for r in S if f(r) > 1e23]
SR = [r for r in G if f(r) > 1e25]
OSE = [r for r in G if f(r) <= 1e25 and r["Model accessibility"] == "Open weights (unrestricted)"]
FT = [r for r in S if r["Base model"].strip()]
D27 = [r for r in G if r["Publication date"] < "2025-08-02"]
D25 = [r for r in G if r["Publication date"] >= "2025-08-02"]
spec_ = [r for r in G if r["Confidence"] == "Speculative"]
sectors = Counter(s for r in G for s in {x.strip() for x in r["Organization categorization"].split(",") if x.strip()})
sr_orgs = Counter(o for r in SR for o in {x.strip() for x in re.split(r",(?! )", r["Organization"]) if x.strip()})
limited = [r for r in rows if r["Model accessibility"] == "Limited access" and "Language" in r["Domain"]]
sr_open = [r for r in SR if r["Model accessibility"].startswith("Open weights")]
truth = {"scope": len(S), "gpai": len(G), "sr": len(SR), "ose": len(OSE), "ft": len(FT), "d27": len(D27),
         "d25": len(D25), "sr_pre": sum(1 for r in SR if r["Publication date"] < "2025-08-02"),
         "speculative": len(spec_), "ind": sectors["Industry"], "aca": sectors["Academia"],
         "gov": sectors["Government"], "rc": sectors["Research collective"]}
print("Recount from CSV:", truth)
emu = next(r for r in rows if r["Model"].strip() == "Emu3.5")
check("A1 Emu3.5 facts (BAAI, China, 2 parents, open unrestricted, 2025-10-30)",
      "BAAI" in emu["Organization"] and emu["Country (of organization)"] == "China"
      and set(x.strip() for x in emu["Base model"].split(",")) == {"Whisper v2", "Qwen3-32B"}
      and emu["Model accessibility"] == "Open weights (unrestricted)" and emu["Publication date"] == "2025-10-30")
check("A2 Limited access language models: 4, none with compute", len(limited) == 4 and all(not f(r) for r in limited), len(limited))
check("A3 open-weight-only scope would drop 17 of 25 systemic-risk models", len(SR) - len(sr_open) == 17, len(SR) - len(sr_open))
check("A4 RCQ2 OpenAI 5, xAI 3, four orgs with 2",
      sr_orgs["OpenAI"] == 5 and sr_orgs["xAI"] == 3 and sum(1 for v in sr_orgs.values() if v == 2) == 4, dict(sr_orgs))

# ------------------------------------------------------------------ B. Stage 1 spec numbers
check("B1 spec SCQ3: 15 models", "| 15 models" in SPEC and truth["sr_pre"] == 15)
check("B2 spec RCQ4: 24 models", "| 24 models |" in SPEC and truth["speculative"] == 24)
check("B3 spec RCQ5 sectors", f"Industry {truth['ind']}, Academia {truth['aca']}, Government {truth['gov']}, Research collective {truth['rc']}" in SPEC)
check("B4 spec RCQ2 text", "OpenAI 5, xAI 3, four others 2 each" in SPEC)
check("B5 spec approach: 17 of the 25", "17 of the 25" in SPEC)
check("B6 spec scope: four Limited access models", 'four "Limited access" models' in SPEC)

# ------------------------------------------------------------------ C. knowledge graph recount
def blocks(text):
    out = {}
    for b in text.split(" .\n"):
        lines = b.strip().split("\n")
        k = next((i for i, l in enumerate(lines) if l.startswith("<http")), None)
        if k is not None:
            out[lines[k].strip()] = "\n".join(lines[k:])
    return out


DB = blocks(DATA)
models = {i: b for i, b in DB.items() if "\n    a aim:AIModel" in b}
inscope = {i: b for i, b in models.items() if "aim:generates" in b}
comp = lambda b: int(re.search(r'aim:trainingCompute "(\d+)"', b).group(1)) if "aim:trainingCompute" in b else 0
check("C1 KG in-scope models = CSV scope", len(inscope) == truth["scope"], (len(inscope), truth["scope"]))
check("C2 KG GPAI-level = CSV", sum(1 for b in inscope.values() if comp(b) > 10**23) == truth["gpai"])
subjects = re.findall(r"\n(<http[^>]+>)\n    a aim:", DATA)
check("C3 no duplicate subject IRIs in KG", len(subjects) == len(set(subjects)), len(subjects) - len(set(subjects)))
check("C4 conversion report scope line", f"in scope (Language domain, released, text-output task): {truth['scope']}" in REPORT)

# ------------------------------------------------------------------ D. HermiT output
ic = Counter(re.findall(r" a aim:(\w+) \.", INF))
dl = Counter(re.findall(r"aim:hasComplianceDeadline aim:(\w+) \.", INF))
check("D1 HermiT GPAI", ic["GeneralPurposeAIModel"] == truth["gpai"], ic["GeneralPurposeAIModel"])
check("D2 HermiT systemic risk", ic["SystemicRiskModel"] == truth["sr"], ic["SystemicRiskModel"])
check("D3 HermiT open-source exempt", ic["OpenSourceExemptModel"] == truth["ose"], ic["OpenSourceExemptModel"])
check("D4 HermiT fine-tuned", ic["FineTunedModel"] == truth["ft"], (ic["FineTunedModel"], truth["ft"]))
check("D5 HermiT deadlines 2027/2025", dl["Deadline2027"] == truth["d27"] and dl["Deadline2025"] == truth["d25"], dict(dl))
check("D6 HermiT inferred SR and OSE subclass of GPAI",
      re.search(r"#SystemicRiskModel> rdfs:subClassOf <[^>]+#GeneralPurposeAIModel>", INF) and
      re.search(r"#OpenSourceExemptModel> rdfs:subClassOf <[^>]+#GeneralPurposeAIModel>", INF))
prog = Path("stage-2/data/reasoning-progress.txt").read_text().split()
check("D7 HermiT run covered every model", len(set(prog)) == len(models), (len(set(prog)), len(models)))

# ------------------------------------------------------------------ E. queries: expected vs Stage 1 vs Fuseki results
qdir = Path("stage-3/queries")
check("E1 one query per Stage 1 CQ (14 + data part of MpCQ1)", len(list(qdir.glob("*.rq"))) == 15)
for cq in ["SCQ1", "SCQ2", "SCQ3", "RCQ1", "RCQ2", "RCQ3", "RCQ4", "RCQ5", "VCQ1", "VCQ2", "FCQ1", "FCQ2", "MpCQ1", "MpCQ2"]:
    check(f"E2 {cq} in Stage 1 table and has a query", f"| {cq} |" in SPEC and (qdir / f"{cq.lower()}.rq").exists())


def section(name):
    m = re.search(rf"## {name}\n(.*?)(?=\n## |\Z)", CQRES, re.S)
    return m.group(1) if m else ""


check("E3 Fuseki SCQ1: 4 categories", "Result: 4 row(s)" in section("scq1"))
check("E4 Fuseki SCQ2: 5 release types", "Result: 5 row(s)" in section("scq2"))
check("E5 Fuseki SCQ3: 15 rows, GPT-4 (Mar 2023) first, Grok 4 last",
      "Result: 15 row(s)" in section("scq3") and
      re.findall(r"^\| ([^|]+) \|", section("scq3").split("Result:")[1], re.M)[1].strip() == "GPT-4 (Mar 2023)" and
      re.findall(r"^\| ([^|]+) \|", section("scq3").split("Result:")[1], re.M)[-1].strip() == "Grok 4")
check("E6 Fuseki RCQ1 Emu3.5 BAAI/China/parents", all(x in section("rcq1") for x in ["BAAI", "China", "Whisper v2", "Qwen3-32B"]))
check("E7 Fuseki RCQ2 OpenAI 5, xAI 3", "| OpenAI | 5 |" in section("rcq2") and "| xAI | 3 |" in section("rcq2"))
check("E8 Fuseki RCQ3 Emu3.5 true, Code Llama false",
      "| Emu3.5 | true |" in section("rcq3") and "| Code Llama-70B | false |" in section("rcq3"))
check("E9 Fuseki RCQ4 24", "Result: 24 row(s)" in section("rcq4"))
check("E10 Fuseki RCQ5 sectors", all(f"| {k} | {v} |" in section("rcq5") for k, v in
      [("industry", truth["ind"]), ("academia", truth["aca"]), ("government", truth["gov"]), ("research collective", truth["rc"])]))
check("E11 Fuseki VCQ1/VCQ2 false", "**false**" in section("vcq1") and "**false**" in section("vcq2"))
check("E12 Fuseki FCQ1, MpCQ1, MpCQ2 true", all("**true**" in section(x) for x in ["fcq1", "mpcq1", "mpcq2"]))
check("E13 Fuseki FCQ2 ObjectProperty + AsymmetricProperty", "ObjectProperty" in section("fcq2") and "AsymmetricProperty" in section("fcq2"))
check("E14 Fuseki MpCQ1 data: 12", "| 12 |" in section("mpcq1-data"))

# ------------------------------------------------------------------ F. spec glossary <-> ontology
def table(heading):
    lines = SPEC.split("\n")
    i = next(k for k, l in enumerate(lines) if l.startswith(heading))
    out, seen = [], False
    for l in lines[i + 1:]:
        if l.startswith("|"):
            seen = True
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            if not set("".join(c)) <= set("-: "):
                out.append(c)
        elif seen:
            break
    return out[1:]


gloss = {}
for heading, ti, di in [("**Classes**", 0, 1), ("**Object properties", 0, 2), ("**Data properties", 0, 3)]:
    for c in table(heading):
        gloss[c[ti]] = c[di]
for c in table("**Individuals (fixed values)**"):
    for n in [x.strip() for x in c[0].split(",")]:
        gloss[n] = c[2]
ttl_terms = set(re.findall(r"^aim:(\w+) a ", TTL, re.M))
check("F1 every glossary term is in aim.ttl", set(gloss) <= ttl_terms, sorted(set(gloss) - ttl_terms))
check("F2 every aim.ttl term is in the glossary", ttl_terms <= set(gloss), sorted(ttl_terms - set(gloss)))
bad = []
for t, d in gloss.items():
    m = re.search(rf'^aim:{t} a [^\n]*\n(?:[^\n]*\n)*?    rdfs:comment "((?:[^"\\]|\\.)*)"@en', TTL, re.M)
    if not m or (m.group(1).replace('\\"', '"') != d and "respectively" not in d):
        bad.append(t)
check("F3 rdfs:comment equals the glossary definition", not bad, bad)
check("F4 R1 threshold 10^23 in ontology", 'minExclusive "100000000000000000000000"^^xsd:decimal' in TTL)
check("F5 R2/R4 threshold 10^25 in ontology", TTL.count('"10000000000000000000000000"^^xsd:decimal') == 2)
check("F6 R6 cut-off 2025-08-02 in ontology", TTL.count('"2025-08-02T00:00:00Z"^^xsd:dateTime') == 3)
check("F7 R3 query uses 3 x fine-tune > parent compute", "FILTER (3 * ?ft > ?pc)" in Path("stage-2/queries/r3-substantial-modification.ru").read_text())
check("F8 SR disjoint with OSE", "owl:disjointWith aim:OpenSourceExemptModel" in TTL)
check("F9 fineTunedFrom asymmetric; trainingCompute functional",
      re.search(r"aim:fineTunedFrom a owl:ObjectProperty ;[^.]*owl:AsymmetricProperty", TTL, re.S) and
      re.search(r"aim:trainingCompute a owl:DatatypeProperty ;\s*a owl:FunctionalProperty", TTL))
cq_rows = [l for l in SPEC.split("\n") if re.match(r"\| (SCQ|RCQ|VCQ|FCQ|MpCQ)\d", l)]
tmpl_terms = set(re.findall(r"\[(\w+)\]", " ".join(l.split("|")[3] for l in cq_rows)))
tmpl_terms -= {"A", "B", "R", "Date"}
check("F10 CQ template terms exist in glossary", tmpl_terms <= set(gloss), sorted(tmpl_terms - set(gloss)))

# ------------------------------------------------------------------ G. diagram <-> ontology
root = ET.parse("stage-1/conceptual-model.drawio").getroot()
diag = " ".join(c.get("value", "") for c in root.iter("mxCell"))
diag_terms = set(re.findall(r"aim:(\w+)", diag))
check("G1 every diagram term is in aim.ttl", diag_terms <= ttl_terms, sorted(diag_terms - ttl_terms))
check("G2 every ontology term is in the diagram", not (ttl_terms - diag_terms), sorted(ttl_terms - diag_terms))
check("G3 diagram namespace = ontology namespace",
      "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#" in diag)

# ------------------------------------------------------------------ H. app and queries use only defined terms
used = set(re.findall(r"aim:(\w+)", APP)) | set(re.findall(r"aim:(\w+)", " ".join(p.read_text() for p in qdir.glob("*.rq"))))
check("H1 app and queries use only ontology terms", used <= ttl_terms, sorted(used - ttl_terms))
check("H2 app EU query ignores ended memberships", "pq:P582" in APP)

# ------------------------------------------------------------------ I. citations
refs = SPEC.split("## References")[1]
cites = set(re.findall(r"([A-Z][A-Za-zá-ú\-]+)(?: et al\.)?(?:,| and [A-Z][a-z]+(?:,)?| and [A-Z][a-z]+ and [A-Z][a-z]+,)? \(?(\d{4})\)?", SPEC.split("## References")[0]))
MONTHS = {"Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "March", "August", "November"}
cited = {(a, y) for a, y in cites if a not in {"Act", "Art", "Stage", "Epoch", "Regulation", "Topic"} | MONTHS and 1990 < int(y) < 2027}
missing_refs = [f"{a} {y}" for a, y in cited if not re.search(rf"{a}[^\n]*\({y}\)", refs)]
check("I1 every cited author-year in Stage 1 has a reference", not missing_refs, missing_refs)
if DRAFT:
    check("I2 drafts' Heist and Paulheim (2021) citation needs a reference list entry",
          "Heist" not in DRAFT or "Heist, N." in DRAFT, "add reference in Stage 2")

# ------------------------------------------------------------------ J. drafts' numbers vs evidence
if DRAFT:
    for claim, ok in [
        ("1,539 models", f"{truth['scope']:,}" in DRAFT),
        ("23 parents", "23 parents" in DRAFT and "parents outside scope added with minimal data: 23" in REPORT.lower()),
        ("433 organisations", "433 organisations" in DRAFT and "Organisations: 433" in REPORT),
        ("330/25/150", "330 general-purpose, 25 systemic-risk and 150 exempt" in DRAFT),
        ("41.7% compute", "41.7%" in DRAFT and "41.7%" in METRICS),
        ("92.6% / 97.5%", "92.6% / 97.5%" in DRAFT and "92.6%" in METRICS and "97.5%" in METRICS),
        ("29 of 78", "29 of 78" in DRAFT and "29 differ" in REPORT),
        ("3 models over compute", "3 models" in DRAFT and "| 3:" in METRICS),
        ("46/46", "46/46" in DRAFT and "46/46" in METRICS),
        ("34/34", "34/34" in DRAFT and "34/34" in METRICS),
        ("China 146, USA 127", "China 146, USA 127" in DRAFT and "China 146, United States of America 127" in METRICS),
        ("Last modified range", "2025-11-28 to 2026-11-20" in DRAFT and "2025-11-28 to 2026-11-20" in METRICS),
        ("FOOPS 72% / 86%", "72%" in DRAFT and "86%" in DRAFT and "86%" in Path("stage-3/foops-results.md").read_text()),
        ("12 models without developer", "12 models without" in DRAFT),
    ]:
        check(f"J {claim}", ok)
    for fpath in set(re.findall(r"`(stage-[^`]+)`", DRAFT)):
        check(f"K file exists: {fpath}", Path(fpath.rstrip("/")).exists())

# ------------------------------------------------------------------ L. style and word counts
for name, text in [("spec", SPEC), ("drafts", DRAFT)]:
    check(f"L1 no em dashes in {name}", "—" not in text)


def counted(text):
    body = text.split("## References")[0]
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    n = 0
    for l in body.split("\n"):
        if l.startswith("|") or not l.strip() or l.startswith("!["):
            continue
        if l.startswith("**") and l.rstrip().endswith("**"):
            continue  # table captions, treated as part of tables
        n += len(re.findall(r"[A-Za-z0-9][\w'’\-\.²³⁵,()/]*", l.replace("`", "")))
    return n


spec_words = counted(SPEC)
check(f"L2 Stage 1 counted words within 800 ({spec_words})", spec_words <= 800, spec_words)
if DRAFT:
    parts = re.split(r"\n---\n", DRAFT)[1:]
    counts = {p.strip().split("\n")[0]: counted(p) for p in parts}
    check("L3 drafts within allocations (S2 200, S3 200, reflective 500)",
          counts.get("# Stage 2: Formalisation, Implementation and Population", 0) <= 200
          and counts.get("# Stage 3: Evaluation", 0) <= 200 and counts.get("# Reflective Statement", 0) <= 500, counts)
    check("L4 total words within 1,700", spec_words + sum(counts.values()) <= 1700, spec_words + sum(counts.values()))

fails = [r for r in results if not r[1]]
for n, ok, d in results:
    print(("PASS " if ok else "FAIL ") + n + ("" if ok or d == "" else f"  -> {d}"))
print(f"\n{len(results) - len(fails)}/{len(results)} checks passed")
sys.exit(1 if fails else 0)
