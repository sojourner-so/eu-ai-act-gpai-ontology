"""Live test of the web app's SPARQL Update logic (create -> rules -> edit -> delete) against Fuseki.

Uses the same SPARQL strings as stage-4/app/app.py (imported from it), without needing Flask.
Run from the repo root with Fuseki running and loaded:  python3 stage-4/crud_test.py
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

DS = "http://localhost:3030/aim"
src = Path("stage-4/app/app.py").read_text(encoding="utf-8")
NS = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#"
DATA = NS.replace("aim#", "aim/data/")
PREFIXES = re.search(r'PREFIXES = f"""(.*?)"""', src, re.S).group(1).replace("{NS}", NS)
RULES = re.search(r'RULES_FOR_ONE_MODEL = """(.*?)"""', src, re.S).group(1)
ASSERTED = "".join(re.findall(r'"([^"]*)"', re.search(r"ASSERTED_PROPS = \((.*?)\)", src, re.S).group(1)))


def post(path, field, text, accept=None):
    req = urllib.request.Request(DS + path, data=urllib.parse.urlencode({field: text}).encode(),
                                 headers={"Accept": accept} if accept else {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r) if accept else None


def update(q):
    post("/update", "update", PREFIXES + q)


def select(q):
    return post("/query", "query", PREFIXES + q, "application/sparql-results+json")["results"]["bindings"]


M = f"{DATA}model/user-TEST-crud"
QWEN = select('SELECT ?m WHERE { ?m rdfs:label "Qwen3-32B"@en }')[0]["m"]["value"]
BAAI = select('SELECT ?o WHERE { ?o rdfs:label "Beijing Academy of Artificial Intelligence / BAAI"@en }')[0]["o"]["value"]
QWEN_C = int(select(f"SELECT ?c WHERE {{ <{QWEN}> aim:trainingCompute ?c }}")[0]["c"]["value"])


def state():
    cats = sorted(b["c"]["value"].split("#")[1] for b in select(f"SELECT ?c WHERE {{ <{M}> a ?c }}"))
    dl = [b["d"]["value"].split("#")[1] for b in select(f"SELECT ?d WHERE {{ <{M}> aim:hasComplianceDeadline ?d }}")]
    n = int(select(f"SELECT (COUNT(*) AS ?n) WHERE {{ {{ <{M}> ?p ?o }} UNION {{ ?s ?p <{M}> }} }}")[0]["n"]["value"])
    return cats, dl, n


checks = []
ft = QWEN_C * 2 // 5  # 0.4 of the parent: above one third, total stays below 10^25
update(f"""INSERT DATA {{ <{M}> a aim:AIModel ; rdfs:label "TEST model"@en ; aim:developedBy <{BAAI}> ;
  aim:fineTunedFrom <{QWEN}> ; aim:generates aim:Text ; aim:hasReleaseType aim:OpenUnrestricted ;
  aim:trainingCompute "{QWEN_C + ft}"^^xsd:decimal ; aim:fineTuneCompute "{ft}"^^xsd:decimal ;
  aim:releaseDate "2025-09-01T00:00:00Z"^^xsd:dateTime }}""")
update(RULES.format(m=f"<{M}>"))
cats, dl, n = state()
checks.append(("create + rules", cats == ["AIModel", "FineTunedModel", "GeneralPurposeAIModel", "OpenSourceExemptModel",
                                          "SubstantiallyModifiedModel"] and dl == ["Deadline2025"], cats, dl))
# Edit: compute below 1e23 and release before Aug 2025 -> no longer GPAI, no deadline, not exempt/SMM
update(f"""DELETE {{ <{M}> ?p ?o }} WHERE {{ <{M}> ?p ?o . VALUES ?p {{ {ASSERTED} rdf:type }} }} ;
INSERT DATA {{ <{M}> a aim:AIModel ; rdfs:label "TEST model"@en ; aim:developedBy <{BAAI}> ; aim:generates aim:Text ;
  aim:trainingCompute "50000000000000000000000"^^xsd:decimal ; aim:releaseDate "2024-01-01T00:00:00Z"^^xsd:dateTime }}""")
update(RULES.format(m=f"<{M}>"))
cats, dl, n = state()
checks.append(("edit + rules", cats == ["AIModel"] and dl == [], cats, dl))
update(f"DELETE WHERE {{ <{M}> ?p ?o }} ; DELETE WHERE {{ ?s ?p <{M}> }}")
cats, dl, n = state()
checks.append(("delete", n == 0, f"{n} triples left", ""))
for name, ok, a, b in checks:
    print(("PASS" if ok else "FAIL"), name, a, b)
sys.exit(0 if all(c[1] for c in checks) else 1)
