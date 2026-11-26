# Stage 1: Specification

## 1. Modelling and knowledge acquisition strategy

I followed the NeOn methodology (Suárez-Figueroa et al., 2012), whose scenarios suit a project built largely from existing resources. Besides specification (Scenario 1), I re-engineered the Epoch AI dataset (Scenario 2), reused ontologies such as DPV and PROV-O (Scenario 3) and applied design patterns (Scenario 7). The conceptual model was built middle-out (Fernández-López et al., 1997) because my two sources differ in abstraction. The AI Act provides abstract legal categories; the dataset provides concrete labels. I began with the concepts both share (AI model, organisation, release type), specialised them into the legal categories, and generalised Epoch's accessibility labels into release types.

Sources were Articles 51 and 53, the Commission's July 2025 guidelines, the dataset itself and existing AI Act ontologies (AIRO, VAIR, DPV). I used an LLM as a research assistant and checked its claims against these sources. Auditing the data shaped the scope: I excluded only unreleased models, since keeping only open-weight models would have removed 15 of the 25 systemic-risk models.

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

Definitions reuse or adapt published sources where one fits; the Source column becomes `rdfs:isDefinedBy` in the ontology. Direction records the middle-out trace: concepts start in the middle and are specialised down from the AI Act or generalised up from the Epoch data.

**Classes**

| Term | Definition | Source | Direction |
|---|---|---|---|
| AIModel | A system trained on data to produce outputs, such as text or images, from the inputs it receives. The term refers to the trained model itself, not to applications or services built on it. | Adapted from W3C DPV AI extension (`ai:Model`) | Start (middle) |
| Organisation | A company, university, research group or other body that develops AI models. | Own definition | Start (middle) |
| ReleaseType | How a model is made available to people outside the organisation that developed it, for example as downloadable weights or through an online service. | Epoch AI, "Model accessibility" | Up from data |
| GeneralPurposeAIModel | An AI model presumed to be general-purpose under the EU AI Act because it was trained with more than 10²³ FLOP and can generate text, audio, images or video. This threshold is the European Commission's indicative test, not a fixed legal rule. | AI Act Art. 3(63); Commission GPAI guidelines (2025) | Down from AIModel |
| SystemicRiskModel | A general-purpose AI model trained with more than 10²⁵ FLOP. The AI Act presumes such models have high-impact capabilities, and therefore systemic risk, which brings additional obligations. The Commission can confirm or overturn this presumption. | AI Act Art. 51(2) | Down from GeneralPurposeAIModel |
| OpenSourceExemptModel | A general-purpose AI model without systemic risk whose weights are released under a free and open-source licence. It is exempt from the technical documentation duties in Article 53(1)(a) and (b), but must still publish a training-content summary and a copyright policy. | AI Act Art. 53(2) | Down from GeneralPurposeAIModel |
| FineTunedModel | An AI model created by further training an existing model, its parent. Models trained from scratch (base models) have no class of their own: they are found by query as models with no recorded parent, because a reasoner does not treat a missing link as proof that none exists. | Own definition | Down from AIModel |
| SubstantiallyModifiedModel | A fine-tuned general-purpose AI model whose extra training used at least one third of its parent's training compute, carried out by an organisation other than the parent's developer. That organisation is treated as the provider of the new model. | Commission GPAI guidelines (2025) | Down from FineTunedModel |
| OrganisationType | The sector an organisation belongs to, such as industry, academia or government. | Epoch AI, "Organization categorization" | Up from data |
| OutputModality | A kind of content a model can produce: text, image, audio or video. | Commission GPAI guidelines (2025) | Up from data |
| ComputeConfidence | How reliable Epoch AI considers a model's training compute figure to be. | Epoch AI, "Confidence" | Up from data |
| Country | The country in which an organisation is based. Each country is linked to its Wikidata entry, so further facts, such as EU membership, can be retrieved. | Wikidata (`owl:sameAs`) | Up from data |

**Individuals (fixed values)**

| Term | Type | Definition | Source |
|---|---|---|---|
| OpenUnrestricted | ReleaseType | The weights can be downloaded and used for any purpose, including commercial use. | Epoch AI |
| OpenRestricted | ReleaseType | The weights can be downloaded, but the licence limits some uses, for example by number of users or type of application. | Epoch AI |
| OpenNonCommercial | ReleaseType | The weights can be downloaded for research or other non-commercial use only. | Epoch AI |
| APIAccess | ReleaseType | The model can be used through an API (an interface that lets other software send it requests). Its weights are not public. | Epoch AI |
| HostedAccess | ReleaseType | The model can be used only through the developer's own product, such as a chat website. There is no API and the weights are not public. | Epoch AI |
| Text, Image, Audio, Video | OutputModality | The model can generate written text, images, speech or other audio, or video respectively. | Commission GPAI guidelines (2025) |
| Confident | ComputeConfidence | Epoch rates the training compute figure as reliable. | Epoch AI |
| Likely | ComputeConfidence | Epoch rates the figure as probably accurate, with some uncertainty. | Epoch AI |
| Speculative | ComputeConfidence | Epoch rates the figure as a rough estimate. | Epoch AI |
| Unknown | ComputeConfidence | Epoch has not rated the reliability of the figure. Recorded explicitly so that an unrated figure is not mistaken for missing data. | Epoch AI |

**Object properties (links between things)**

| Term | From → To | Definition | Source |
|---|---|---|---|
| developedBy | AIModel → Organisation | Links a model to the organisation that developed it. | Epoch "Organization" |
| fineTunedFrom | AIModel → AIModel | Links a fine-tuned model to the model it was trained from (its parent). | Epoch "Base model" |
| hasReleaseType | AIModel → ReleaseType | Links a model to the way it is made available. | Epoch "Model accessibility" |
| generates | AIModel → OutputModality | Links a model to a kind of content it can produce. | Epoch "Domain", "Task" |
| hasComputeConfidence | AIModel → ComputeConfidence | Links a model to Epoch's confidence in its training compute figure. | Epoch "Confidence" |
| hasOrganisationType | Organisation → OrganisationType | Links an organisation to its sector. | Epoch "Organization categorization" |
| basedIn | Organisation → Country | Links an organisation to the country where it is based. | Epoch "Country (of organization)" |

**Data properties (values)**

| Term | Applies to | Value | Definition | Source |
|---|---|---|---|---|
| trainingCompute | AIModel | number (FLOP) | Total computation used to train the model, counted in FLOP (individual floating-point calculations). For a fine-tuned model it includes its parent's training. | Epoch "Training compute (FLOP)" |
| fineTuneCompute | AIModel | number (FLOP) | Computation used only for a fine-tuned model's extra training, in FLOP. | Epoch "Finetune compute (FLOP)" |
| releaseDate | AIModel | date | The date the model was first published. | Epoch "Publication date" |
| complianceDeadline | AIModel | date | The date from which the AI Act's general-purpose AI obligations apply to the model: 2 August 2025 for models placed on the market on or after that date, and 2 August 2027 for models placed on the market before it. | AI Act Art. 111(3); derived |

### 3.2 Data dictionary
### 3.3 Conceptual model diagram

## 4. Design patterns and reuse

### 4.1 Ontology design patterns
### 4.2 Alignment with existing ontologies
