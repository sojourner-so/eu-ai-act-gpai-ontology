# Stage 4: Web Application

## 1. Aim and functionality

The application lets compliance teams and researchers run every competency question, manage model records with the rules re-applied after each change, and check country facts against Wikidata.

| Page | Function |
|---|---|
| Competency questions | One button per CQ; runs its Stage 3 SPARQL file and shows the expected answer beside the result |
| Models | Search, view, edit, delete |
| Add model | Create, then rules R1 to R6 re-applied to that model |
| Countries (Wikidata) | Federated query to Wikidata |
| Setup and checks | root `README.md`: Fuseki 4.10.0, Flask 3.1.3, SPARQLWrapper 2.0.0; `stage-4/crud_test.py` checks create, edit and delete live |

![Competency questions page](stage-4/screenshots/01-competency-questions.png)

![RCQ5 result](stage-4/screenshots/02-rcq5-result.png)

## 2. CRUD operations

| Operation | SPARQL |
|---|---|
| Create | INSERT DATA, then rule updates for the new model |
| Read | SELECT with FILTER on the label |
| Update | DELETE/INSERT of asserted triples, then rule updates |
| Delete | DELETE WHERE on the model and on links pointing to it |

![Add model form](stage-4/screenshots/03-add-model-form.png)

## 3. Federated queries

| Query | Source | Purpose |
|---|---|---|
| Countries page | SERVICE to Wikidata (query.wikidata.org) | Wikidata label for each owl:sameAs link; current EU membership (P463 to Q458, ignoring ended memberships) |
| Problem found in testing | Wikidata answered HTTP 403 to Fuseki's default Java User-Agent | SERVICE now calls a relay in the app (`/wikidata-sparql`) that forwards the query unchanged with a descriptive User-Agent, retries busy responses and keeps answers in memory |

![Countries page](stage-4/screenshots/04-countries-wikidata.png)
