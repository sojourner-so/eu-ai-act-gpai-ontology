# Reflective Statement

## 1. Tools used and experience

I used Protégé with HermiT, Python scripts for converting and checking the data, Apache Jena Fuseki and Flask. The tools I found most useful were OOPS! and FOOPS!. Being able to build something, run it through a checker and get told what needs fixing, even if vaguely, made the evaluation concrete. OOPS! moved from "Important" to "Minor" pitfalls after I fixed the reused terms, and it also suggested an equivalence I decided against, which made me defend a modelling choice instead of just accepting the tool.

Protégé was the slowest part: classifying the full graph took about ten minutes, so I kept schema and data in separate files and used a script to run the same reasoner for Fuseki. Fuseki and Flask worked once set up, but the federated query only failed when I clicked through the finished app: Wikidata refused Fuseki's default User-Agent. I proved the cause with two test requests before fixing it.

## 2. Lessons for future projects

First, test the whole path early. The Countries page passed every check that did not involve the network, and the real problem only appeared at the end. Second, commit after each stage instead of in one large batch, so the history shows how the work developed. Third, keep writing down the expected answer before running a query or test. It turned surprises into findings, such as the duplicate Magistral records and the 15 large models that Epoch lists without a compute figure.

## 3. AI audit log

### 3.1 Key prompts and strategies

I used Claude and Gemini heavily for domain knowledge, as a domain expert I could question about the AI Act and ontology design, and Gemini for term extraction. I used Claude to troubleshoot errors and find quickly where something was wrong, and for execution: drafting and running the conversion, reasoning and test scripts and the app code, which I then reviewed stage by stage and tested myself in Protégé and the app. I did not accept a factual claim until it was checked against the lectures, the Epoch data or a primary source.

### 3.2 Instances where AI output was wrong, and how I fixed them

| AI output | How it was caught | Fix |
|---|---|---|
| Defined a validating competency question as one that "checks a known case" | I checked it against the module's lecture on question types (Keet and Khan, 2025), which defines it as testing constraints and disjointness | Definition corrected |
| Proposed a namespace because it passed FOOPS!'s persistent-URL check | I questioned using an address that does not work; the check only looks for a keyword in the address | Kept a standard namespace and reported the failure |
| Treated every language model as text-generating | I asked for the rule to be verified against the data, which showed 100 models that do not generate text | Mapping by task |
| Read 32 models from Epoch's published list of 33 | I compared the list with Epoch's page myself | Missing model added |
| Reported the Wikidata query as tested when it had never run end to end | I clicked through the app: Wikidata refused the request (HTTP 403) | Relay with a descriptive User-Agent, then a live test |
| The add-model form cleared everything after one wrong field | Using the form | Form keeps the entered values; date picker |

### 3.3 My design choices versus accepted AI suggestions

I accepted the deadline value set after the reasoner test, the decimal datatype for compute and the relay for Wikidata. I rejected the suggested namespace and a fallback plan for a slow reasoner. I chose to keep Epoch's duplicate records and report them rather than merge them, to compare the data with Epoch's own list of large models, and to keep Organisation as a subclass of PROV-O's Organization.

## References

- Keet, C.M. and Khan, Z.C. (2025) 'Characterising competency questions for ontologies', in *Proceedings of the Joint Ontology Workshops (JOWO 2025)*. CEUR Workshop Proceedings, 4176.
