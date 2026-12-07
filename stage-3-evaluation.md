# Stage 3: Evaluation

## 1. Competency question verification (SPARQL)

Each competency question has a SPARQL file (`stage-3/queries/`) with its expected answer. A Python recount agreed with every data-based answer, and all 15 queries returned them in Fuseki and in the web app (`stage-3/cq-results.md`).

| CQ | Expected | Result |
|---|---|---|
| SCQ1 | 4 categories | Same |
| SCQ2 | 5 release types | Same |
| SCQ3 | 15 models, GPT-4 (Mar 2023) to Grok 4 | Same |
| RCQ1 | Emu3.5: BAAI; China; Qwen3-32B, Whisper v2 | Same |
| RCQ2 | OpenAI 5, xAI 3, four others 2 | Same |
| RCQ3 | Emu3.5 yes; Code Llama-70B no | Same |
| RCQ4 | 24 models | Same |
| RCQ5 | Industry 299, Academia 35, Government 14, Research collective 10 | Same |
| VCQ1, VCQ2 | false, false | Same |
| FCQ1 | true | Same |
| FCQ2 | object property, asymmetric | Same |
| MpCQ1 | true; 12 models without a recorded developer | Same |
| MpCQ2 | true; 0 general-purpose models without an output | Same |

### Queries and results

#### SCQ1

```sparql
# SCQ1: What categories of AI model does the ontology distinguish under the AI Act GPAI rules?
# Uses the inferred class hierarchy exported by the reasoner (aim-inferred.ttl).
# Expected: general-purpose AI model, systemic-risk model, open-source exempt model, substantially modified model.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?category ?label WHERE {
  ?category rdfs:subClassOf* aim:GeneralPurposeAIModel ;
            rdfs:label ?label .
  FILTER (isIRI(?category))
}
ORDER BY ?label
```

| category | label |
|---|---|
| GeneralPurposeAIModel | general-purpose AI model |
| OpenSourceExemptModel | open-source exempt model |
| SubstantiallyModifiedModel | substantially modified model |
| SystemicRiskModel | systemic-risk model |

#### SCQ2

```sparql
# SCQ2: What types of release can an AI model have?
# Expected: 5 (API access, hosted access, open weights non-commercial / restricted / unrestricted).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?releaseType ?label WHERE {
  ?releaseType a aim:ReleaseType ; rdfs:label ?label .
}
ORDER BY ?label
```

| releaseType | label |
|---|---|
| APIAccess | API access |
| HostedAccess | hosted access |
| OpenNonCommercial | open weights, non-commercial |
| OpenRestricted | open weights, restricted |
| OpenUnrestricted | open weights, unrestricted |

#### SCQ3

```sparql
# SCQ3: Which models presumed to carry systemic risk were released before 2 August 2025 and must comply by 2 August 2027?
# Expected: 15 models, from GPT-4 (Mar 2023, 2023-03-15) to Grok 4 (2025-07-09), all with the 2 August 2027 deadline.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?model ?releaseDate ?deadline WHERE {
  ?m a aim:SystemicRiskModel ;
     rdfs:label ?model ;
     aim:releaseDate ?releaseDate .
  FILTER (?releaseDate < "2025-08-02T00:00:00Z"^^xsd:dateTime)
  OPTIONAL { ?m aim:hasComplianceDeadline/aim:deadlineDate ?deadline }
}
ORDER BY ?releaseDate
```

| model | releaseDate | deadline |
|---|---|---|
| GPT-4 (Mar 2023) | 2023-03-15T00:00:00Z | 2027-08-02T00:00:00Z |
| GPT-4 (Jun 2023) | 2023-06-13T00:00:00Z | 2027-08-02T00:00:00Z |
| Inflection-2 | 2023-11-22T00:00:00Z | 2027-08-02T00:00:00Z |
| Gemini 1.0 Ultra | 2023-12-06T00:00:00Z | 2027-08-02T00:00:00Z |
| Nemotron-4 340B | 2024-06-14T00:00:00Z | 2027-08-02T00:00:00Z |
| Claude 3.5 Sonnet | 2024-06-20T00:00:00Z | 2027-08-02T00:00:00Z |
| Llama 3.1-405B | 2024-07-23T00:00:00Z | 2027-08-02T00:00:00Z |
| Grok-2 | 2024-08-13T00:00:00Z | 2027-08-02T00:00:00Z |
| Doubao-pro | 2024-10-28T00:00:00Z | 2027-08-02T00:00:00Z |
| Grok 3 | 2025-02-17T00:00:00Z | 2027-08-02T00:00:00Z |
| Claude 3.7 Sonnet | 2025-02-24T00:00:00Z | 2027-08-02T00:00:00Z |
| GPT-4.5 | 2025-02-27T00:00:00Z | 2027-08-02T00:00:00Z |
| Llama Nemotron Ultra 253B | 2025-03-18T00:00:00Z | 2027-08-02T00:00:00Z |
| Pangu Ultra | 2025-04-10T00:00:00Z | 2027-08-02T00:00:00Z |
| Grok 4 | 2025-07-09T00:00:00Z | 2027-08-02T00:00:00Z |

#### RCQ1

```sparql
# RCQ1: Which organisation developed a given model, in which country is it based, and which model was it fine-tuned from?
# Example model: Emu3.5. Expected: Beijing Academy of Artificial Intelligence / BAAI; China; Qwen3-32B, Whisper v2.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?model
       (GROUP_CONCAT(DISTINCT ?orgName; separator="; ") AS ?developers)
       (GROUP_CONCAT(DISTINCT ?countryName; separator="; ") AS ?countries)
       (GROUP_CONCAT(DISTINCT ?parentName; separator="; ") AS ?parents)
WHERE {
  VALUES ?model { "Emu3.5"@en }
  ?m rdfs:label ?model ;
     aim:developedBy ?org .
  ?org rdfs:label ?orgName .
  OPTIONAL { ?org aim:basedIn/rdfs:label ?countryName }
  OPTIONAL { ?m aim:fineTunedFrom/rdfs:label ?parentName }
}
GROUP BY ?model
```

| model | developers | countries | parents |
|---|---|---|---|
| Emu3.5 | Beijing Academy of Artificial Intelligence / BAAI | China | Whisper v2; Qwen3-32B |

#### RCQ2

```sparql
# RCQ2: How many models presumed to carry systemic risk has each organisation developed?
# Expected: OpenAI 5, xAI 3, Anthropic 2, Cursor 2, Moonshot 2, Nvidia 2, then 1 each.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?organisation (COUNT(DISTINCT ?m) AS ?models) WHERE {
  ?m a aim:SystemicRiskModel ;
     aim:developedBy/rdfs:label ?organisation .
}
GROUP BY ?organisation
ORDER BY DESC(?models) ?organisation
```

| organisation | models |
|---|---|
| OpenAI | 5 |
| xAI | 3 |
| Anthropic | 2 |
| Cursor | 2 |
| Moonshot | 2 |
| Nvidia | 2 |
| Alibaba | 1 |
| ByteDance | 1 |
| Google DeepMind | 1 |
| Huawei | 1 |
| Inflection AI | 1 |
| Meituan Inc | 1 |
| Meta AI | 1 |
| Mistral AI | 1 |
| Thinking Machines | 1 |

#### RCQ3

```sparql
# RCQ3: For a given fine-tuned model, does the organisation that modified it become a provider?
# Run AFTER r3-substantial-modification.ru. Where substantiallyModified is true, the developer listed is the new provider.
# Expected: Emu3.5 yes (BAAI); Code Llama-70B no (same developer as its parent).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?model ?substantiallyModified
       (GROUP_CONCAT(DISTINCT ?devName; separator="; ") AS ?developer)
WHERE {
  VALUES ?model { "Emu3.5"@en "Code Llama-70B"@en }
  ?m rdfs:label ?model ;
     aim:developedBy/rdfs:label ?devName .
  BIND (EXISTS { ?m a aim:SubstantiallyModifiedModel } AS ?substantiallyModified)
}
GROUP BY ?model ?substantiallyModified
```

| model | substantiallyModified | developer |
|---|---|---|
| Code Llama-70B | false | Meta AI |
| Emu3.5 | true | Beijing Academy of Artificial Intelligence / BAAI |

#### RCQ4

```sparql
# RCQ4: Which presumed classifications come from records that Epoch rates as speculative?
# Expected: 24 general-purpose AI models.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?model ?trainingCompute WHERE {
  ?m a aim:GeneralPurposeAIModel ;
     aim:hasComputeConfidence aim:Speculative ;
     rdfs:label ?model ;
     aim:trainingCompute ?trainingCompute .
}
ORDER BY DESC(?trainingCompute)
```

| model | trainingCompute |
|---|---|
| Grok 4 | 500000000000010000000000000 |
| GPT-5 | 66000000000000000000000000 |
| Gemini 1.0 Ultra | 50000000001000000000000000 |
| Claude 3.5 Sonnet | 27000000000000010000000000 |
| Kimi K3 | 20001000000000000000000000 |
| Kimi K3.1 Pro | 20001000000000000000000000 |
| Qwen3-Max | 15120000000000000000000000 |
| Grok-1.5 | 9260000000000000000000000 |
| Reka Core | 8400010000000001000000000 |
| Amazon Nova Pro | 6000010000000001000000000 |
| SenseChat | 3890000000000000000000000 |
| Claude 2 | 3866000000000000000000000 |
| QwQ-32B | 3510000000000000000000000 |
| Pangu Ultra MoE | 3088800000000000000000000 |
| ERNIE-4.5-300B-A47B | 2820000000000000000000000 |
| GPT-3.5 (davinci-002) | 2578000000000000000000000 |
| Mixtral 8x22B | 2340000000000000000000000 |
| Yi-Large | 1800000000000000000000000 |
| Wu Dao 2.0 | 1543500000000010000000000 |
| Inflection-1 | 1000100000000000000000000 |
| Mixtral 8x7B | 774000000000000000000000 |
| FunSearch | 387000000000000000000000 |
| HyperCLOVA 204B | 200000000010000000000000 |
| ERNIE-4.5-21B-A3B | 180000000000000000000000 |

#### RCQ5

```sparql
# RCQ5: How many general-purpose AI models does each sector develop?
# A jointly developed model counts once per sector. Expected: Industry 299, Academia 35, Government 14, Research collective 10.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?sector (COUNT(DISTINCT ?m) AS ?models) WHERE {
  ?m a aim:GeneralPurposeAIModel ;
     aim:developedBy/aim:hasOrganisationType ?type .
  ?type rdfs:label ?sector .
}
GROUP BY ?sector
ORDER BY DESC(?models)
```

| sector | models |
|---|---|
| industry | 299 |
| academia | 35 |
| government | 14 |
| research collective | 10 |

#### VCQ1

```sparql
# VCQ1: Can a model be both presumed to carry systemic risk and qualify for the open-source exemption?
# Expected: false (the classes are disjoint, and no model is in both).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

ASK {
  { ?m a aim:SystemicRiskModel , aim:OpenSourceExemptModel }
  UNION
  { FILTER NOT EXISTS { aim:SystemicRiskModel owl:disjointWith aim:OpenSourceExemptModel } }
}
```

| Result |
|---|
| false |

#### VCQ2

```sparql
# VCQ2: Can a model be presumed to carry systemic risk without being a general-purpose AI model?
# Expected: false (SystemicRiskModel is a subclass of GeneralPurposeAIModel; no counter-example in the data).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

ASK {
  { ?m a aim:SystemicRiskModel FILTER NOT EXISTS { ?m a aim:GeneralPurposeAIModel } }
  UNION
  { FILTER NOT EXISTS { aim:SystemicRiskModel rdfs:subClassOf aim:GeneralPurposeAIModel } }
}
```

| Result |
|---|
| false |

#### FCQ1

```sparql
# FCQ1: Is an AI model an information artefact rather than a physical object?
# Expected: true (AIModel is a subclass of IAO information content entity).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

ASK { aim:AIModel rdfs:subClassOf obo:IAO_0000030 }
```

| Result |
|---|
| true |

#### FCQ2

```sparql
# FCQ2: Is fine-tuning represented as an event, or as a relationship between two models?
# Expected: owl:ObjectProperty and owl:AsymmetricProperty (a relationship), and no fine-tuning event class.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT ?kindOfThing WHERE { aim:fineTunedFrom a ?kindOfThing }
```

| kindOfThing |
|---|
| ObjectProperty |
| AsymmetricProperty |

#### MpCQ1

```sparql
# MpCQ1: Is every AI model necessarily developed by at least one organisation?
# Expected: true (schema axiom). The data check is MpCQ1 part 2.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

ASK {
  aim:AIModel rdfs:subClassOf ?r .
  ?r owl:onProperty aim:developedBy ; owl:someValuesFrom aim:Organisation .
}
```

| Result |
|---|
| true |

#### MpCQ1 part 2

```sparql
# MpCQ1, part 2 (data): models whose developer Epoch does not record.
# Expected: 12 (11 in scope + 1 parent). Under the open world this is not a contradiction: the axiom says a developer exists, the data does not name it.
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

SELECT (COUNT(DISTINCT ?m) AS ?modelsWithoutRecordedDeveloper) WHERE {
  ?m a aim:AIModel .
  FILTER NOT EXISTS { ?m aim:developedBy ?org }
}
```

| modelsWithoutRecordedDeveloper |
|---|
| 12 |

#### MpCQ2

```sparql
# MpCQ2: Is every general-purpose AI model necessarily one that generates text, speech, images or video?
# Expected: true (rule R1 requires an output modality); a separate data check finds 0 general-purpose models without one.
# Data check: SELECT (COUNT(?m) AS ?n) WHERE { ?m a aim:GeneralPurposeAIModel FILTER NOT EXISTS { ?m aim:generates ?x } }  -> 0
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

ASK {
  aim:GeneralPurposeAIModel owl:equivalentClass/owl:intersectionOf/rdf:rest*/rdf:first ?r .
  ?r owl:onProperty aim:generates ; owl:someValuesFrom aim:OutputModality .
}
```

| Result |
|---|
| true |

## 2. Quality dimensions

A rerunnable script measures each dimension (`stage-3/scripts/quality_metrics.py`), following the Topic 9 lab recipe.

| Dimension | Measure | Result | Limit of the measure |
|---|---|---|---|
| Consistency | HermiT, full graph | Consistent | Stated axioms only |
| Validity | Functional and asymmetric violations; fine-tune compute above total | 0; 0; 3 models | Written constraints only |
| Accuracy (semantic) | Total compute vs parent + fine-tune, 1% tolerance | 29 of 78 pairs differ | Epoch figures are estimates |
| Schema completeness | Terms unused by the data | 1: SubstantiallyModifiedModel, filled only by R3 | Files, not Fuseki |
| Property completeness | Training compute, in-scope models | 41.7% (all general-purpose) | Missing compute blocks classification |
| Property completeness | Organisations with sector / country | 92.6% / 97.5% | Gaps filled from the same organisation's other records |
| Population completeness | Epoch's list of 33 models above 10²⁵ (June 2025) | 12 classified; 15 lack compute; 5 out of scope; 1 below | Compares Epoch with itself |
| Conciseness | Duplicate model names | Magistral Medium 1.1, Small 1.1 (Epoch duplicates) | Names only |
| Understandability | Terms with label, definition and source | 46/46 | Not tested with users |
| Linkability | Countries linked to Wikidata | 34/34, labels confirmed by federated query | Names, not borders |
| Timeliness | Epoch last-modified dates | 2025-11-28 to 2026-11-20 | Snapshot of 22 Nov 2026 |
| Representativeness | Developer country, general-purpose models | China 146, USA 127; EU members 17 of 330 | Epoch's coverage; joint models count per country |

## 3. Pitfall detection and refactoring

| Tool | Before | After | Changes |
|---|---|---|---|
| FOOPS! (file) | 72% | 86% | Version IRI, citation, publisher |
| FOOPS! (GitHub URL) | not run | 60% | Accessible now tested; failures trace to the unpublished namespace and no registry entry |
| OOPS! | Important pitfalls | Minor pitfalls | Labels, definitions and PROV-O domains and ranges on reused terms |

```turtle
# Before (OOPS! P08, P11): a bare placeholder for the reused PROV-O property
prov:wasAttributedTo a owl:ObjectProperty .

# After: label, definition pointer, PROV-O's own domain and range, source
prov:wasAttributedTo a owl:ObjectProperty ;
    rdfs:label "was attributed to (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:domain prov:Entity ;
    rdfs:range prov:Agent ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
```

OOPS! also suggested declaring Organisation equivalent to PROV-O's Organization; I kept a subclass, because mine covers only bodies that develop AI models. What remains is deliberate or a false alarm: FOOPS!'s persistent-URL test fails because of the namespace choice, no competency question needs inverse properties, and two minor flags trace to IAO's numeric identifier (`stage-3/oops-results.md`).

The main limitation is coverage: systemic risk is presumed only where Epoch records compute, so 15 of its own 33 large models are missed. Labels are English only, and release date stands in for market placement.
