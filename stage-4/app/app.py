"""Flask web app over the aim knowledge graph in Apache Jena Fuseki.

- Competency questions: one button per CQ; runs the same SPARQL files as Stage 3 (stage-3/queries)
  and shows the expected answer recorded in each file next to the live result.
- CRUD for AI models with SPARQL Update (create, read/search, update, delete).
  After every create or update the app re-applies the classification rules to that one model
  (SPARQL versions of R1-R6; see RULES_FOR_ONE_MODEL), because Fuseki does not run HermiT.
  HermiT (stage-2/scripts/reason.sh) remains the reference for the whole graph.
- Federation: the countries page joins local data with Wikidata (SERVICE) to show each country's
  Wikidata label (checks the owl:sameAs links) and whether it is an EU member state.
Run: see stage-4/README.md.
"""
import os
import re
import time
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path

import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, Response, abort, flash, redirect, render_template, request, url_for
from SPARQLWrapper import JSON, POST, SPARQLWrapper

FUSEKI = os.environ.get("FUSEKI_DATASET", "http://localhost:3030/aim")
QUERY_DIR = Path(__file__).resolve().parents[2] / "stage-3" / "queries"
NS = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#"
DATA = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim/data/"
PREFIXES = f"""PREFIX aim: <{NS}>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
"""
RELEASE_TYPES = ["OpenUnrestricted", "OpenRestricted", "OpenNonCommercial", "APIAccess", "HostedAccess"]
CONFIDENCE = ["Confident", "Likely", "Speculative", "Unknown"]
MODALITIES = ["Text", "Speech", "Image", "Video"]

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-only")


# ---------------------------------------------------------------- SPARQL helpers
def select(query):
    s = SPARQLWrapper(FUSEKI + "/query")
    s.setQuery(query)
    s.setReturnFormat(JSON)
    res = s.query().convert()
    if "boolean" in res:
        return {"ask": res["boolean"]}
    cols = res["head"]["vars"]
    rows = [[b.get(c, {}).get("value", "") for c in cols] for b in res["results"]["bindings"]]
    return {"cols": cols, "rows": rows}


def update(query):
    s = SPARQLWrapper(FUSEKI + "/update")
    s.setMethod(POST)
    s.setQuery(query)
    s.query()


def esc(text):
    """Escape a user-supplied string for a SPARQL literal."""
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")


def iri_ok(iri):
    """Only accept IRIs of our own data namespace from forms and URLs."""
    return iri.startswith(DATA) and re.fullmatch(r"[A-Za-z0-9:/._\-]+", iri) is not None


def to_decimal(text):
    """'2.1e25' or '21000000000000000000000000' -> full-digit xsd:decimal literal, or None."""
    text = (text or "").strip()
    if not text:
        return None
    try:
        d = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Not a number: {text}")
    if d < 0:
        raise ValueError("Compute cannot be negative")
    out = format(d, "f")
    if "." in out:
        out = out.rstrip("0").rstrip(".")
    return f'"{out}"^^xsd:decimal'


# ---------------------------------------------------------------- rules for one model
# SPARQL counterparts of the OWL rules, applied to a single model after create/update.
RULES_FOR_ONE_MODEL = """
DELETE {{ ?m a ?c }} WHERE {{ VALUES ?m {{ {m} }} ?m a ?c .
  VALUES ?c {{ aim:GeneralPurposeAIModel aim:SystemicRiskModel aim:OpenSourceExemptModel
               aim:FineTunedModel aim:SubstantiallyModifiedModel }} }} ;
DELETE {{ ?m aim:hasComplianceDeadline ?d }} WHERE {{ VALUES ?m {{ {m} }} ?m aim:hasComplianceDeadline ?d }} ;
# R5 fine-tuned
INSERT {{ ?m a aim:FineTunedModel }} WHERE {{ VALUES ?m {{ {m} }} ?m aim:fineTunedFrom ?p }} ;
# R1 general-purpose
INSERT {{ ?m a aim:GeneralPurposeAIModel }} WHERE {{ VALUES ?m {{ {m} }}
  ?m aim:trainingCompute ?tc ; aim:generates ?o . FILTER (?tc > 100000000000000000000000) }} ;
# R2 systemic risk
INSERT {{ ?m a aim:SystemicRiskModel }} WHERE {{ VALUES ?m {{ {m} }}
  ?m a aim:GeneralPurposeAIModel ; aim:trainingCompute ?tc . FILTER (?tc > 10000000000000000000000000) }} ;
# R4 open-source exemption
INSERT {{ ?m a aim:OpenSourceExemptModel }} WHERE {{ VALUES ?m {{ {m} }}
  ?m a aim:GeneralPurposeAIModel ; aim:hasReleaseType aim:OpenUnrestricted ; aim:trainingCompute ?tc .
  FILTER (?tc <= 10000000000000000000000000) }} ;
# R6 compliance deadline
INSERT {{ ?m aim:hasComplianceDeadline ?d }} WHERE {{ VALUES ?m {{ {m} }}
  ?m a aim:GeneralPurposeAIModel ; aim:releaseDate ?r .
  BIND (IF(?r < "2025-08-02T00:00:00Z"^^xsd:dateTime, aim:Deadline2027, aim:Deadline2025) AS ?d) }} ;
# R3 substantial modification
INSERT {{ ?m a aim:SubstantiallyModifiedModel }} WHERE {{ VALUES ?m {{ {m} }}
  ?m a aim:FineTunedModel , aim:GeneralPurposeAIModel ; aim:fineTunedFrom ?p ;
     aim:fineTuneCompute ?ft ; aim:developedBy ?anyMDev .
  ?p aim:trainingCompute ?pc ; aim:developedBy ?anyPDev .
  FILTER (3 * ?ft > ?pc)
  FILTER NOT EXISTS {{ ?m aim:developedBy ?shared . ?p aim:developedBy ?shared }} }}
"""


def apply_rules(model_iri):
    update(PREFIXES + RULES_FOR_ONE_MODEL.format(m=f"<{model_iri}>"))


# ---------------------------------------------------------------- competency questions
def load_cqs():
    cqs = []
    # Stage 1 order: SCQ, RCQ, VCQ, FCQ, MpCQ; a "-data" part follows its main question
    order = ["scq", "rcq", "vcq", "fcq", "mpcq"]
    def key(f):
        m = re.match(r"([a-z]+?)(\d+)(-data)?$", f.stem)
        return (order.index(m.group(1)), int(m.group(2)), bool(m.group(3))) if m and m.group(1) in order else (99, 0, False)
    for f in sorted(QUERY_DIR.glob("*.rq"), key=key):
        text = f.read_text(encoding="utf-8")
        comments = [l[1:].strip() for l in text.splitlines() if l.startswith("#")]
        title = comments[0] if comments else f.stem
        expected = " ".join(c[c.lower().index("expected"):] for c in comments if "expected" in c.lower()) or "-"
        cqs.append({"id": f.stem, "title": title, "expected": expected, "query": text})
    return cqs


@app.route("/")
def index():
    return render_template("index.html", cqs=load_cqs())


SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def readable(v):
    """Display only: an ontology IRI becomes its short name; a number of 13+ digits becomes a power of ten.
    The query and its results are unchanged."""
    if v.startswith(("http://www.semanticweb.org/solomonodubanjo/", "http://www.w3.org/")) and ("#" in v or "/" in v):
        return re.split(r"[#/]", v)[-1]
    if re.fullmatch(r"\d{13,}(\.\d+)?", v):
        mant, exp = f"{Decimal(v):.1e}".split("e")
        return f"{mant} × 10{str(int(exp)).translate(SUP)}"
    return v


@app.route("/cq/<cq_id>")
def run_cq(cq_id):
    cq = next((c for c in load_cqs() if c["id"] == cq_id), None)
    if cq is None:
        abort(404)
    try:
        result = select(cq["query"])
        error = None
    except Exception as e:  # show the endpoint's message rather than a stack trace
        result, error = None, str(e)
    if result and "rows" in result:
        result = {"cols": result["cols"], "rows": [[readable(v) for v in r] for r in result["rows"]]}
    return render_template("result.html", cq=cq, result=result, error=error)


# ---------------------------------------------------------------- CRUD: read
@app.route("/models")
def models():
    q = request.args.get("q", "").strip()
    rows = []
    if q:
        rows = select(PREFIXES + f"""
SELECT ?m ?name ?compute ?release
       (GROUP_CONCAT(DISTINCT ?catLabel; separator=", ") AS ?categories)
       (SAMPLE(?deadlineDate) AS ?deadline)
WHERE {{
  ?m a aim:AIModel ; rdfs:label ?name .
  FILTER (CONTAINS(LCASE(STR(?name)), LCASE("{esc(q)}")))
  OPTIONAL {{ ?m aim:trainingCompute ?compute }}
  OPTIONAL {{ ?m aim:releaseDate ?release }}
  OPTIONAL {{ ?m a ?cat . ?cat rdfs:label ?catLabel .
             VALUES ?cat {{ aim:GeneralPurposeAIModel aim:SystemicRiskModel aim:OpenSourceExemptModel
                           aim:FineTunedModel aim:SubstantiallyModifiedModel }} }}
  OPTIONAL {{ ?m aim:hasComplianceDeadline/aim:deadlineDate ?deadlineDate }}
}}
GROUP BY ?m ?name ?compute ?release
ORDER BY ?name
LIMIT 100""")["rows"]
    return render_template("models.html", q=q, rows=rows)


def model_details(iri):
    res = select(PREFIXES + f"""
SELECT ?name ?compute ?ftCompute ?release ?rt ?conf
       (GROUP_CONCAT(DISTINCT STR(?org); separator=" ") AS ?orgs)
       (GROUP_CONCAT(DISTINCT STR(?parent); separator=" ") AS ?parents)
       (GROUP_CONCAT(DISTINCT STR(?gen); separator=" ") AS ?gens)
WHERE {{
  <{iri}> rdfs:label ?name .
  OPTIONAL {{ <{iri}> aim:trainingCompute ?compute }}
  OPTIONAL {{ <{iri}> aim:fineTuneCompute ?ftCompute }}
  OPTIONAL {{ <{iri}> aim:releaseDate ?release }}
  OPTIONAL {{ <{iri}> aim:hasReleaseType ?rt }}
  OPTIONAL {{ <{iri}> aim:hasComputeConfidence ?conf }}
  OPTIONAL {{ <{iri}> aim:developedBy ?org }}
  OPTIONAL {{ <{iri}> aim:fineTunedFrom ?parent }}
  OPTIONAL {{ <{iri}> aim:generates ?gen }}
}} GROUP BY ?name ?compute ?ftCompute ?release ?rt ?conf""")
    if not res["rows"]:
        return None
    return dict(zip(res["cols"], res["rows"][0]))


# Display labels as in the ontology (rdfs:label of each release type)
RT_LABELS = {"OpenUnrestricted": "open weights, unrestricted", "OpenRestricted": "open weights, restricted",
             "OpenNonCommercial": "open weights, non-commercial", "APIAccess": "API access",
             "HostedAccess": "hosted access"}


def form_options():
    orgs = select(PREFIXES + "SELECT ?o ?name WHERE { ?o a aim:Organisation ; rdfs:label ?name } ORDER BY ?name")["rows"]
    parents = select(PREFIXES + """SELECT ?m ?name WHERE { ?m a aim:AIModel ; rdfs:label ?name ;
        aim:trainingCompute ?c } ORDER BY ?name""")["rows"]
    return {"orgs": orgs, "parents": parents, "release_types": RELEASE_TYPES, "rt_labels": RT_LABELS,
            "confidence": CONFIDENCE, "modalities": MODALITIES}


def form_values(f):
    """The submitted form in the same shape as model_details(), so a rejected form is shown again as typed."""
    return {"name": f.get("name", ""), "orgs": " ".join(f.getlist("orgs")), "parents": " ".join(f.getlist("parents")),
            "gens": " ".join(f.getlist("modalities")), "compute": f.get("compute", ""),
            "ftCompute": f.get("ft_compute", ""), "release": f.get("release_date", ""),
            "rt": f.get("release_type", ""), "conf": f.get("confidence", "")}


def triples_from_form(iri, f):
    """Build the asserted triples for one model from the submitted form (validated)."""
    name = f.get("name", "").strip()
    if not name:
        raise ValueError("Name is required")
    t = [f'<{iri}> a aim:AIModel ; rdfs:label "{esc(name)}"@en']
    for o in f.getlist("orgs"):
        if not iri_ok(o):
            raise ValueError("Unknown organisation")
        t.append(f"<{iri}> aim:developedBy <{o}>")
    for p in f.getlist("parents"):
        if not iri_ok(p) or p == iri:
            raise ValueError("Invalid parent model")
        t.append(f"<{iri}> aim:fineTunedFrom <{p}>")
    for g in f.getlist("modalities"):
        if g not in MODALITIES:
            raise ValueError("Unknown modality")
        t.append(f"<{iri}> aim:generates aim:{g}")
    if f.get("release_type") in RELEASE_TYPES:
        t.append(f"<{iri}> aim:hasReleaseType aim:{f['release_type']}")
    if f.get("confidence") in CONFIDENCE:
        t.append(f"<{iri}> aim:hasComputeConfidence aim:{f['confidence']}")
    for field, prop in (("compute", "trainingCompute"), ("ft_compute", "fineTuneCompute")):
        v = to_decimal(f.get(field))
        if v:
            t.append(f"<{iri}> aim:{prop} {v}")
    date = f.get("release_date", "").strip()
    if date:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
            raise ValueError("Release date must be YYYY-MM-DD")
        t.append(f'<{iri}> aim:releaseDate "{date}T00:00:00Z"^^xsd:dateTime')
    return " .\n".join(t) + " ."


ASSERTED_PROPS = ("rdfs:label aim:developedBy aim:fineTunedFrom aim:generates aim:hasReleaseType "
                  "aim:hasComputeConfidence aim:trainingCompute aim:fineTuneCompute aim:releaseDate")


# ---------------------------------------------------------------- CRUD: create
@app.route("/models/new", methods=["GET", "POST"])
def create_model():
    if request.method == "POST":
        slug = re.sub(r"[^A-Za-z0-9.\-]+", "_", request.form.get("name", "")).strip("_.") or "model"
        iri = f"{DATA}model/user-{slug}-{uuid.uuid4().hex[:6]}"
        try:
            update(PREFIXES + "INSERT DATA {\n" + triples_from_form(iri, request.form) + "\n}")
        except ValueError as e:
            flash(str(e))
            return render_template("model_form.html", model=form_values(request.form), editing=False,
                                   **form_options()), 400
        apply_rules(iri)
        flash("Model created and classified.")
        return redirect(url_for("view_model", iri=iri))
    return render_template("model_form.html", model=None, editing=False, **form_options())


@app.route("/model")
def view_model():
    iri = request.args.get("iri", "")
    if not iri_ok(iri):
        abort(400)
    m = model_details(iri)
    if m is None:
        abort(404)
    cats = select(PREFIXES + f"""SELECT ?label WHERE {{ <{iri}> a ?c . ?c rdfs:label ?label .
        FILTER (?c != aim:AIModel) }}""")["rows"]
    deadline = select(PREFIXES + f"""SELECT ?d WHERE {{ <{iri}> aim:hasComplianceDeadline/aim:deadlineDate ?d }}""")["rows"]
    return render_template("model.html", iri=iri, m=m, cats=[c[0] for c in cats],
                           deadline=deadline[0][0] if deadline else None)


# ---------------------------------------------------------------- CRUD: update
@app.route("/model/edit", methods=["GET", "POST"])
def edit_model():
    iri = request.values.get("iri", "")
    if not iri_ok(iri):
        abort(400)
    if request.method == "POST":
        try:
            new_triples = triples_from_form(iri, request.form)
        except ValueError as e:
            flash(str(e))
            return render_template("model_form.html", model=form_values(request.form), iri=iri, editing=True,
                                   **form_options()), 400
        update(PREFIXES + f"""
DELETE {{ <{iri}> ?p ?o }} WHERE {{ <{iri}> ?p ?o . VALUES ?p {{ {ASSERTED_PROPS} rdf:type }} }} ;
INSERT DATA {{ {new_triples} }}""")
        apply_rules(iri)
        flash("Model updated and re-classified.")
        return redirect(url_for("view_model", iri=iri))
    m = model_details(iri)
    if m is None:
        abort(404)
    return render_template("model_form.html", model=m, iri=iri, editing=True, **form_options())


# ---------------------------------------------------------------- CRUD: delete
@app.route("/model/delete", methods=["POST"])
def delete_model():
    iri = request.form.get("iri", "")
    if not iri_ok(iri):
        abort(400)
    # Remove the model's own triples AND links pointing at it (e.g. fine-tunes that name it as parent)
    update(PREFIXES + f"DELETE WHERE {{ <{iri}> ?p ?o }} ; DELETE WHERE {{ ?s ?p <{iri}> }}")
    flash("Model deleted, including links from other models to it.")
    return redirect(url_for("models"))


# ---------------------------------------------------------------- federation
COUNTRIES_QUERY = PREFIXES + """
SELECT ?country ?gpaiModels ?wikidataItem ?wikidataLabel ?euMember WHERE {
  { SELECT ?country ?wikidataItem (COUNT(DISTINCT ?m) AS ?gpaiModels) WHERE {
      ?c a aim:Country ; rdfs:label ?country ; owl:sameAs ?wikidataItem .
      OPTIONAL { ?o aim:basedIn ?c . ?m aim:developedBy ?o . ?m a aim:GeneralPurposeAIModel }
    } GROUP BY ?country ?wikidataItem }
  SERVICE <WIKIDATA_RELAY> {
    ?wikidataItem rdfs:label ?wikidataLabel . FILTER (lang(?wikidataLabel) = "en")
    # current EU membership only: a membership statement with an end date (e.g. the UK, 2020) does not count
    OPTIONAL { ?wikidataItem p:P463 ?st . ?st ps:P463 wd:Q458 .
               FILTER NOT EXISTS { ?st pq:P582 ?end } BIND (true AS ?member) }
  }
  BIND (BOUND(?member) AS ?euMember)
}
ORDER BY DESC(?gpaiModels) ?country"""

# Wikidata answers HTTP 403 to Fuseki 4.10's default Java User-Agent (tested 7 Dec 2026: 403 with
# "Java-http-client/11.0.25", 200 with a descriptive agent). Fuseki has no setting for its User-Agent, so the
# SERVICE call goes to this relay, which forwards the query unchanged to Wikidata with a descriptive agent.
WIKIDATA = "https://query.wikidata.org/sparql"
WIKIDATA_UA = os.environ.get("WIKIDATA_UA", "CMM304-coursework-app/1.0 (student knowledge-modelling project; Flask relay)")
RELAY_URL = f"http://localhost:{os.environ.get('PORT', '5001')}/wikidata-sparql"
COUNTRIES_QUERY = COUNTRIES_QUERY.replace("WIKIDATA_RELAY", RELAY_URL)


# Answers kept in memory while the app runs, so reloading the page does not query Wikidata again
_wikidata_cache = {}


@app.route("/wikidata-sparql", methods=["GET", "POST"])
def wikidata_relay():
    """Pass a SPARQL query from Fuseki's SERVICE call to Wikidata and return Wikidata's answer as it is.
    Wikidata sometimes answers 429 or 5xx when queried in quick succession (seen 7 Dec 2026: 502 on the 24th of
    34 calls), so a failed call is retried up to 3 times, waiting 1, 2 and 4 seconds (or Wikidata's Retry-After)."""
    query = request.values.get("query")
    if not query:
        abort(400)
    accept = request.headers.get("Accept", "application/sparql-results+json")
    key = (query, accept)
    if key in _wikidata_cache:
        body, ctype = _wikidata_cache[key]
        return Response(body, status=200, content_type=ctype)
    req = urllib.request.Request(
        WIKIDATA, data=urllib.parse.urlencode({"query": query}).encode(), method="POST",
        headers={"User-Agent": WIKIDATA_UA, "Accept": accept, "Content-Type": "application/x-www-form-urlencoded"})
    status, body, ctype = 502, b"Wikidata did not answer", "text/plain"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body, ctype = r.read(), r.headers.get("Content-Type")
                _wikidata_cache[key] = (body, ctype)
                return Response(body, status=200, content_type=ctype)
        except urllib.error.HTTPError as e:
            status, body, ctype = e.code, e.read(), e.headers.get("Content-Type", "text/plain")
            if e.code != 429 and e.code < 500:
                break  # a real refusal (e.g. 400 bad query): retrying will not help
            wait = e.headers.get("Retry-After")
            delay = int(wait) if wait and wait.isdigit() else 2 ** attempt
        except urllib.error.URLError as e:  # network problem or timeout
            status, body, ctype, delay = 502, str(e).encode(), "text/plain", 2 ** attempt
        if attempt < 3:
            time.sleep(min(delay, 10))
    return Response(body, status=status, content_type=ctype)


@app.route("/countries")
def countries():
    try:
        result, error = select(COUNTRIES_QUERY), None
    except Exception as e:
        result, error = None, f"{e}. Fuseki could not complete the SERVICE call to Wikidata through {RELAY_URL}."
    return render_template("countries.html", result=result, error=error, query=COUNTRIES_QUERY)


if __name__ == "__main__":
    # Port 5001 by default: on macOS, port 5000 is taken by the AirPlay Receiver
    # threaded: the countries page waits on Fuseki while Fuseki calls back into /wikidata-sparql
    app.run(debug=True, threaded=True, port=int(os.environ.get("PORT", "5001")))
