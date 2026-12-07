# AI models under the EU AI Act GPAI rules: ontology, knowledge graph and web app

CMM304 Knowledge Modelling coursework (Solomon Odubanjo). An OWL ontology and knowledge graph that presume which AI models are general-purpose, carry systemic risk, qualify for the open-source exemption or have been substantially modified under the EU AI Act, built from Epoch AI's *Data on AI Models* (CC BY 4.0), with a Flask app over Apache Jena Fuseki. Results are presumptions, not legal advice. Branch for marking: `main`.

| Stage | Write-up | Code and artefacts |
|---|---|---|
| 1 Specification | `stage-1-specification.md` | `stage-1/` (conceptual model, term extraction) |
| 2 Implementation | `stage-2-implementation.md` | `stage-2/` (ontology `aim.ttl`, knowledge graph, scripts, R6 test) |
| 3 Evaluation | `stage-3-evaluation.md` | `stage-3/` (CQ queries and results, quality metrics, FOOPS! and OOPS! results) |
| 4 Web application | `stage-4-webapp.md` | `stage-4/` (Flask app, loader, CRUD test, screenshots) |
| Reflection | `reflective-statement.md` | |

## 1. Requirements

- Java 11 or newer. Check with `java -version`. Protégé 5.6.9 includes one, usable as `"/Applications/Protégé.app/Contents/jre/bin/java"` on macOS.
- Python 3.9 or newer.
- Apache Jena Fuseki 4.10.0 (tested; Fuseki 5 needs Java 17). Download `apache-jena-fuseki-4.10.0.zip` from https://archive.apache.org/dist/jena/binaries/ , check its SHA-512 against the `.sha512` file beside it, and unzip it next to this repository.
- Internet access for the Countries page (it queries Wikidata).

## 2. Launch the triplestore

From the Fuseki folder, create an empty folder for the database, then start Fuseki with a persistent, updatable dataset called `aim`:

```
cd apache-jena-fuseki-4.10.0
mkdir -p ../aim-fuseki-db
java -jar fuseki-server.jar --update --tdb2 --loc=../aim-fuseki-db /aim
```

Leave this terminal open. Fuseki's own page is at http://localhost:3030 .

## 3. Load the data

In a second terminal, from the repository root:

```
sh stage-4/load_fuseki.sh
```

This loads `stage-2/aim.ttl`, `stage-2/data/aim-data.ttl` and the saved reasoner output `stage-2/data/aim-inferred.ttl`, applies rule R3 with SPARQL Update and prints the class counts next to the expected values (GeneralPurposeAIModel 330, SystemicRiskModel 25, OpenSourceExemptModel 150, FineTunedModel 442, SubstantiallyModifiedModel 1). Load into an empty dataset only once.

## 4. Run the application

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r stage-4/app/requirements.txt
python3 stage-4/app/app.py
```

Open http://127.0.0.1:5001 (port 5001 because macOS uses 5000 for AirPlay; set `PORT` to change it, and `FUSEKI_DATASET` if Fuseki is not at http://localhost:3030/aim). Pages: competency questions (one button per query), models (search, view, edit, delete), add model, and Countries (federated query to Wikidata through the app's relay at `/wikidata-sparql`, because Wikidata refuses Fuseki's default Java User-Agent).

## 5. Test the queries

With Fuseki running and the virtual environment active:

```
python3 stage-3/scripts/run_cqs.py
python3 stage-4/crud_test.py
```

The first runs every competency-question query in `stage-3/queries/` and writes `stage-3/cq-results.md` with each expected answer beside the result. The second creates, edits and deletes a test model through the app's SPARQL and checks that the rules re-apply. Each query can also be pasted into Fuseki's query page.

## 6. Rebuild from the source data (optional)

The generated files are committed, so this is only needed after a change:

```
python3 stage-2/scripts/build_tbox.py
python3 stage-2/scripts/build_kg.py
sh stage-2/scripts/reason.sh "/Applications/Protégé.app"
python3 stage-3/scripts/quality_metrics.py
python3 stage-3/scripts/population_check.py
```

`build_tbox.py` writes the ontology from the Stage 1 glossary; `build_kg.py` converts `stage-2/data/source/all_ai_models.csv`; `reason.sh` runs the HermiT reasoner bundled in Protégé over the whole graph (run it again if it prints PAUSED). Then reload Fuseki into an empty dataset.
