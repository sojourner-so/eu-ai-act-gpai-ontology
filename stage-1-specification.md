# Stage 1: Specification

## 1. Modelling and knowledge acquisition strategy

_To be written._

## 2. Ontology Requirements Specification Document (ORSD)

### 2.1 Purpose

The purpose of this ontology is to determine how the EU AI Act's rules for general-purpose AI models apply to individual AI models: which models are presumed to be general-purpose AI models, which are presumed to carry systemic risk, which qualify for the open-source exemption, and, where a model is fine-tuned from another, whether the organisation that modified it becomes a provider in its own right. It draws on publicly reported data about each model, its developer and the model it was derived from.

### 2.2 Scope

**In scope:** Text-generating AI models, including multimodal models, from Epoch AI's *Data on AI Models*, focusing on text generation because such models form the majority of models above the general-purpose threshold in the dataset. Models marked "Unreleased" are excluded, since the Act applies only once a model is placed on the market. For each model: its developer (type and country), release type and date, training compute with Epoch's confidence rating, and, for fine-tuned models, its parent model and additional training. Four Chapter V rules (general-purpose criterion, systemic-risk presumption, provider shift, open-source exemption) and the compliance deadline by release date.

**Out of scope:** other parts of the Act (high-risk systems, prohibited practices, transparency duties), already covered by AIRO and VAIR; legal determinations, since results are presumptions, not legal advice; whether a model is actually on the EU market; lineage beyond the direct parent; systemic-risk designation on non-compute grounds; actual compliance; licence terms beyond Epoch's release-type labels, which serve as a proxy for the open-source test.

### 2.3 Target users

(1) Developers who fine-tune existing models, assessing whether their modifications make them providers and whether the open-source exemption applies; (2) compliance and policy teams at AI developers, using it for early screening of which models are presumed general-purpose or systemic-risk and which deadlines apply; (3) policy researchers, analysts and journalists comparing models' presumed status and the reliability of the figures behind it.

### 2.4 Non-functional requirements

The ontology is written in OWL 2 DL so that a standard reasoner (HermiT) can perform the classifications automatically. Labels and definitions are in English only. It is released under CC BY 4.0, consistent with the licence of the Epoch AI source data, which must be credited. Where suitable terms exist, it aligns with established vocabularies, including the W3C Data Privacy Vocabulary's AI Act extension and PROV-O.

### 2.5 Competency questions

CQ types follow Keet and Khan (2025); templates follow CLaRO (Keet, Mahlaza and Antia, 2019). Users: (1) fine-tuning developers, (2) compliance teams, (3) researchers and journalists. Rules: (1) general-purpose criterion, (2) systemic-risk presumption, (3) provider shift, (4) open-source exemption.

| ID | Competency question | Template | User | Rule |
|---|---|---|---|---|
| SCQ1 | What categories of AI model does the ontology distinguish under the AI Act's general-purpose AI rules? | What are the types of [AIModel]? | 2, 3 | 1, 2, 4 |
| SCQ2 | What types of release can an AI model have? | What are the types of [ReleaseType]? | 1, 3 | 4 |
| SCQ3 | Which models presumed to carry systemic risk were released before 2 August 2025 and must therefore comply by 2 August 2027? | Which [AIModel] has property [releaseDate] before [Date]? | 2 | 2 |
| RCQ1 | Which organisation developed a given model, in which country is it based, and which model was it fine-tuned from? | Which [Organisation] has property [develops] with [AIModel]? | 1, 2 | 3 |
| RCQ2 | How many models presumed to carry systemic risk has each organisation developed? | How many [AIModel] has property [developedBy] with each [Organisation]? | 3 | 2 |
| RCQ3 | For a given fine-tuned model, does the organisation that modified it become a provider? | Which [Organisation] has property [isProviderOf] with [AIModel]? | 1 | 3 |
| RCQ4 | Which presumed classifications rest on training figures that Epoch rates as speculative? | Which [AIModel] has property [computeConfidence] with [Speculative]? | 3 | 1, 2 |
| VCQ1 | Can a model be both presumed to carry systemic risk and qualify for the open-source exemption? | Can [A] also be [B]? | 1, 2 | 2, 4 |
| VCQ2 | Can a model be presumed to carry systemic risk without being a general-purpose AI model? | Is [A] a subclass of [B]? | 2 | 1, 2 |
| FCQ1 | Is an AI model an information artefact rather than a physical object? | Is [A] a subclass of [B]? | all | n/a |
| FCQ2 | Is fine-tuning represented as an event, or as a relationship between two models? | Is [A] a [B]? | 1 | 3 |
| MpCQ1 | Is every AI model necessarily developed by at least one organisation? | Is it true that every [A] has at least 1 [B]? | 1, 2 | 3, 4 |
| MpCQ2 | Is every general-purpose AI model necessarily one that generates text, images, audio or video? | Is it true that every [A] has property [R]? | 2 | 1 |

## 3. Conceptual model and knowledge acquisition

### 3.1 Glossary of terms
### 3.2 Data dictionary
### 3.3 Conceptual model diagram

## 4. Design patterns and reuse

### 4.1 Ontology design patterns
### 4.2 Alignment with existing ontologies
