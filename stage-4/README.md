# Stage 4: web application

Flask app over Apache Jena Fuseki: competency-question buttons, CRUD for AI models, and a federated Wikidata query.

## Setup (once)

1. Java 11 or newer: `java -version`.
2. Apache Jena Fuseki 4.10.0 (tested; Fuseki 5 needs Java 17): download `apache-jena-fuseki-4.10.0.zip` from https://archive.apache.org/dist/jena/binaries/ , check its SHA-512 against the `.sha512` file next to it, and unzip.
3. Start Fuseki with a persistent, updatable dataset called `aim` (from the Fuseki folder):
   `java -jar fuseki-server.jar --update --tdb2 --loc=../aim-fuseki-db /aim`
4. In the repo root, create the reasoner output (HermiT from Protégé; run again if it prints PAUSED):
   `sh stage-2/scripts/reason.sh "/path/to/Protégé.app"`
5. Load everything and apply rule R3: `sh stage-4/load_fuseki.sh` (prints class counts next to the expected values).
6. Python environment for the app:
   `python3 -m venv .venv && . .venv/bin/activate && pip install -r stage-4/app/requirements.txt`

## Run

`python3 stage-4/app/app.py`, then open http://127.0.0.1:5000 (set `FUSEKI_DATASET` if Fuseki is not at http://localhost:3030/aim).

## Checks

- `python3 stage-3/scripts/run_cqs.py`: runs every CQ query and writes `stage-3/cq-results.md`.
- `python3 stage-4/crud_test.py`: creates, edits and deletes a test model through the app's SPARQL and checks the rules.

## Pages

| Page | What it does | Requirement |
|---|---|---|
| Competency questions | Runs each Stage 3 SPARQL file; shows the expected answer next to the result | Queries mapped to CQs |
| Models | Search by name; view, edit, delete | Read, update, delete |
| Add model | SPARQL INSERT, then rules R1 to R6 re-applied to that model | Create |
| Countries (Wikidata) | Federated query (SERVICE to Wikidata): label check of each owl:sameAs link and current EU membership | Federation |
