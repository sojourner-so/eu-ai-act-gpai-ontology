# Stage 1: Specification

## 1. Modelling and knowledge acquisition strategy

I followed the NeOn methodology (Suárez-Figueroa et al., 2012), whose scenarios suit a project built mainly from existing resources: specification (Scenario 1), re-engineering the Epoch AI dataset (Scenario 2), reusing ontologies such as DPV and PROV-O (Scenario 3) and applying design patterns (Scenario 7). The conceptual model was built middle-out (Fernández-López et al., 1997) because my two sources differ in abstraction. The AI Act provides abstract legal categories; the dataset provides concrete labels. I began with the concepts both share (AI model, organisation, release type), specialised them into the legal categories and generalised Epoch's accessibility labels into release types.

Sources were Articles 51 and 53, the Commission's July 2025 guidelines, the dataset and existing AI Act ontologies (AIRO, VAIR, DPV). I used an LLM as a research assistant and checked its claims against these sources. Auditing the data shaped the scope: keeping only open-weight models would have removed 15 of the 25 systemic-risk models, so I excluded only unreleased models and the four "Limited access" models.

## 2. Ontology Requirements Specification Document (ORSD)

### 2.1 Purpose

This ontology determines how the EU AI Act's rules for general-purpose AI models apply to individual models: which are presumed general-purpose, which are presumed to carry systemic risk, which qualify for the open-source exemption and, for fine-tuned models, whether the modifying organisation becomes a provider. It draws on publicly reported data about each model, its developer and its parent model.

### 2.2 Scope

**In scope:** text-generating models, including multimodal ones, from Epoch AI's *Data on AI Models*; these form the majority of models above the general-purpose threshold. Unreleased models are excluded because the Act applies only once a model is on the market, as are the four "Limited access" models, which have no training compute figure. The ontology covers each model's developer, release type, release date, training compute and its confidence rating, the parent of fine-tuned models, four Chapter V rules and the resulting compliance deadline.

**Out of scope:** the Act's rules on AI systems, prohibited practices and transparency, already modelled by AIRO and VAIR; legal determinations, since results are presumptions rather than legal advice; actual EU market placement; lineage beyond the direct parent; non-compute grounds for systemic risk; actual compliance; and licence terms beyond Epoch's release labels.

### 2.3 Target users

(1) Developers who fine-tune existing models, checking whether their changes make them providers and whether the open-source exemption applies; (2) compliance teams at AI developers, screening which models are presumed general-purpose or systemic-risk and which deadlines apply; (3) policy researchers and journalists comparing models' presumed status and how reliable the underlying figures are.

### 2.4 Non-functional requirements

The ontology uses OWL 2 DL so that the HermiT reasoner can classify models automatically. Labels and definitions are in English. It is licensed under CC BY 4.0, matching the Epoch data it credits, and aligns with DPV and PROV-O where suitable terms exist.

### 2.5 Competency questions

Question types follow Keet and Khan (2025) and templates follow CLaRO (Keet, Mahlaza and Antia, 2019). Users are numbered as in 2.3; rules as in 3.2.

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

The Source column becomes `rdfs:isDefinedBy` in the ontology. Direction shows the middle-out path: start, specialised down from the Act, or generalised up from the data.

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
| Industry | OrganisationType | A company or other commercial organisation. | Epoch AI |
| Academia | OrganisationType | A university or other academic institution. | Epoch AI |
| ResearchCollective | OrganisationType | An independent, often volunteer-led, research group that is neither a company nor a university. | Epoch AI |
| Government | OrganisationType | A government body or state-run research organisation. | Epoch AI |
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

**Column mapping (Epoch AI → ontology)**

| Epoch column | Ontology term | How the value is converted |
|---|---|---|
| Model | AIModel (individual) | One individual per row; the name becomes its label |
| Organization | developedBy → Organisation | One link per organisation; joint developments get several links |
| Organization categorization | hasOrganisationType | Matched to an OrganisationType value |
| Country (of organization) | basedIn → Country | Split, duplicates removed, each country linked to its Wikidata entry |
| Model accessibility | hasReleaseType | Matched to one of the five release types; "Unreleased" and "Limited access" rows are excluded |
| Domain, Task | generates | Keyword mapping: language tasks → Text; image generation → Image; speech or audio generation → Audio; video generation → Video |
| Training compute (FLOP) | trainingCompute | Stored as a number; left empty when Epoch gives no figure |
| Finetune compute (FLOP) | fineTuneCompute | Stored as a number; only for fine-tuned models |
| Base model | fineTunedFrom | Despite its name, this column holds the **parent** model, not a model trained from scratch. Where two parents are listed, both are linked |
| Publication date | releaseDate, complianceDeadline | Date stored; deadline derived from it (rule R6) |
| Confidence | hasComputeConfidence | Matched to Confident, Likely or Speculative; blank → Unknown |

**Constants**

| Constant | Value | Source |
|---|---|---|
| General-purpose threshold | 10²³ FLOP | Commission GPAI guidelines (2025) |
| Systemic-risk threshold | 10²⁵ FLOP | AI Act Art. 51(2) |
| Substantial modification ratio | 1/3 | Commission GPAI guidelines (2025) |
| Obligations start date | 2 August 2025 | AI Act Art. 113 |
| Deadline for earlier models | 2 August 2027 | AI Act Art. 111(3) |

**Rules**

| Rule | If… | Then… | Applied by |
|---|---|---|---|
| R1 General-purpose | trainingCompute > 10²³ and generates Text, Image, Audio or Video | GeneralPurposeAIModel | OWL reasoner |
| R2 Systemic risk | GeneralPurposeAIModel and trainingCompute > 10²⁵ | SystemicRiskModel | OWL reasoner |
| R3 Provider shift | FineTunedModel and GeneralPurposeAIModel, fineTuneCompute ≥ ⅓ of a parent's trainingCompute, developed by a different organisation from that parent | SubstantiallyModifiedModel | Data script (OWL cannot compare two models' numbers) |
| R4 Exemption | GeneralPurposeAIModel, hasReleaseType OpenUnrestricted, trainingCompute ≤ 10²⁵ | OpenSourceExemptModel | OWL reasoner |
| R5 Fine-tuned | has a fineTunedFrom link | FineTunedModel | OWL reasoner |
| R6 Deadline | releaseDate before 2 Aug 2025 | complianceDeadline = 2 Aug 2027; otherwise 2 Aug 2025 | Data script |

**Data check:** for each fine-tuned model, the script compares Epoch's total compute with the parent's compute plus the extra training, and reports mismatches for Stage 3 without altering Epoch's figures.

### 3.3 Conceptual model diagram

The diagram uses the Chowlk notation (Chávez-Feria et al., 2022), a UML-based notation for OWL. The editable source is `stage-1/conceptual-model.drawio`.

![Conceptual model](stage-1/conceptual-model.png)


## 4. Design patterns and reuse

### 4.1 Ontology design patterns

Three patterns shaped the model. Release type, output modality, compute confidence and organisation type follow the value-set pattern (Rector, 2005): each class is a closed list of individuals, so a release type is a value a model has, not a kind of model. The legal categories follow Rector's (2003) normalisation approach: simple asserted hierarchies stay separate, and the regulatory classes are defined by necessary and sufficient conditions so the reasoner assigns models to them. I rejected the n-ary relation pattern, which would record each fine-tuning as an event holding its compute, because one derivation link with an extra-training value answers every competency question more simply.

### 4.2 Alignment with existing ontologies

Alignments use the weakest link that remains true. Subclass and subproperty links to PROV-O apply where every member of my term belongs to the external one. `skos:closeMatch` applies where meanings overlap but differ: GeneralPurposeAIModel is a compute-based presumption, not DPV's legal definition, so equivalence would be false. `owl:sameAs` links only individuals naming the same thing, such as countries and their Wikidata entries, which Stage 4 uses for federated queries. Nothing is imported, which keeps reasoning fast.

| My term | Link | External term | Why |
|---|---|---|---|
| AIModel | rdfs:subClassOf | prov:Entity (PROV-O) | A model is a thing whose origin is recorded |
| AIModel | rdfs:subClassOf | IAO information content entity (`obo:IAO_0000030`) | Answers FCQ1: a model is information, not a physical object. IAO's "aboutness" fits loosely; it was chosen because it is the recognised class that separates information from physical objects |
| AIModel | skos:closeMatch | DPV `ai:Model` | Definition adapted from it, not identical |
| GeneralPurposeAIModel | skos:closeMatch | DPV `eu-aiact:GPAIModel` | Ours is a compute-based presumption; theirs is the legal definition |
| Organisation | rdfs:subClassOf | prov:Organization | Every developer is an organisation in PROV's sense |
| fineTunedFrom | rdfs:subPropertyOf | prov:wasDerivedFrom | Fine-tuning is a kind of derivation |
| developedBy | rdfs:subPropertyOf | prov:wasAttributedTo | Developing a model is a kind of attribution |
| Country individuals | owl:sameAs | Wikidata (e.g. `wd:Q30`) | Same real country; enables federated queries |

## References

- Chávez-Feria, S., García-Castro, R. and Poveda-Villalón, M. (2022) 'Chowlk: from UML-based ontology conceptualizations to OWL', in *The Semantic Web: ESWC 2022*. Springer.
- Epoch AI (2026) *Data on AI Models*. Available at: https://epoch.ai/data/ai-models (Accessed: 22 November 2026). Licensed under CC BY 4.0.
- European Commission (2025) *Guidelines on the scope of obligations for providers of general-purpose AI models under the AI Act*. Brussels: European Commission.
- European Union (2024) Regulation (EU) 2024/1689 (Artificial Intelligence Act). *Official Journal of the European Union*.
- Fernández-López, M., Gómez-Pérez, A. and Juristo, N. (1997) 'METHONTOLOGY: from ontological art towards ontological engineering', in *Proceedings of the AAAI97 Spring Symposium*, Stanford, pp. 33-40.
- Information Artifact Ontology (IAO). Available at: https://github.com/information-artifact-ontology/IAO
- Keet, C.M. and Khan, Z.C. (2025) 'Characterising competency questions for ontologies', in *Proceedings of the Joint Ontology Workshops (JOWO 2025)*. CEUR Workshop Proceedings, 4176.
- Keet, C.M., Mahlaza, Z. and Antia, M.J. (2019) 'CLaRO: a controlled language for authoring competency questions', in *Metadata and Semantic Research (MTSR 2019)*. Springer, pp. 3-15.
- Rector, A.L. (2003) 'Modularisation of domain ontologies implemented in description logics and related formalisms including OWL', in *Proceedings of the 2nd International Conference on Knowledge Capture (K-CAP 2003)*. ACM, pp. 121-128.
- Rector, A. (ed.) (2005) *Representing Specified Values in OWL: "value partitions" and "value sets"*. W3C Working Group Note.
- Suárez-Figueroa, M.C., Gómez-Pérez, A. and Fernández-López, M. (2012) 'The NeOn methodology for ontology engineering', in Suárez-Figueroa, M.C. et al. (eds) *Ontology Engineering in a Networked World*. Springer, pp. 9-34.
- W3C (2013) *PROV-O: The PROV Ontology*. W3C Recommendation.
- W3C Data Privacy Vocabularies and Controls Community Group (2025) *DPV AI and EU AI Act extensions*. Available at: https://w3id.org/dpv/legal/eu/aiact
