# Stage 1: Specification

## 1. Modelling and knowledge acquisition strategy

I followed the NeOn methodology (Suárez-Figueroa et al., 2012) because its scenarios fit a project built from existing resources: specification (1), re-engineering the Epoch AI dataset (2), reusing ontologies such as DPV and PROV-O (3) and applying design patterns (7). I built the model middle-out (Fernández-López et al., 1997) because my sources differ in abstraction: the AI Act gives abstract legal categories, the dataset concrete labels. I started from the concepts both share (AI model, organisation, release type), specialised them into the legal categories and generalised Epoch's accessibility labels into release types.

Sources were Articles 51 and 53, the Commission's 2025 guidelines, the dataset and existing AI Act ontologies (AIRO, VAIR, DPV). Candidate terms came from spaCy (top 50 noun phrases, 20 verbs) and Gemini on the same texts, checked against them (3.1). Only nine overlapped; neither found compute confidence, country or sector, all from Epoch's columns. A data audit shaped the scope: restricting the scope to open-weight models would have dropped 17 of the 25 systemic-risk models.

## 2. Requirements specification (ORSD)

### 2.1 Purpose

This ontology determines how the EU AI Act's rules for general-purpose AI models apply to individual models: which are presumed general-purpose, which are presumed to carry systemic risk, which qualify for the open-source exemption and, for fine-tuned models, whether the modifying organisation becomes a provider. It uses public data on each model, its developer and its parent.

### 2.2 Scope

**In scope:** text-generating models, including multimodal ones, from Epoch AI's *Data on AI Models*, which form most models above the general-purpose threshold. Unreleased models are excluded because the Act applies only once a model is on the market, as are the four "Limited access" models, which lack a compute figure. The ontology covers each model's developer, release type, release date, training compute and its confidence rating, the parent of fine-tuned models, four Chapter V rules and the resulting compliance deadline.

**Out of scope:** the Act's rules on AI systems, prohibited practices and transparency, already modelled by AIRO and VAIR; legal advice, since results are presumptions; actual EU market placement; lineage beyond the direct parent; non-compute grounds for systemic risk; actual compliance; and licence terms beyond Epoch's release labels.

### 2.3 Target users

(1) Developers who fine-tune models, checking whether they become providers and whether the open-source exemption applies; (2) compliance teams screening which models are presumed general-purpose or systemic-risk and which deadlines apply; (3) policy researchers and journalists comparing models' presumed status, developers' sectors and how reliable the figures are.

### 2.4 Non-functional requirements

The ontology uses OWL 2 DL so that HermiT can classify models automatically. It has English labels and definitions, a CC BY 4.0 licence matching the Epoch data it credits, and alignments to DPV and PROV-O where suitable terms exist.

### 2.5 Competency questions

Question types follow Keet and Khan (2025), templates follow CLaRO (Keet, Mahlaza and Antia, 2019), and users and rules are numbered as in 2.3 and 3.2. High priority decides or checks a determination in 2.1; Medium supplies its inputs; Low serves analysis.

| ID | Competency question | Template | User | Rule | Priority | Example answer (Epoch data, 22 Nov 2026) |
|---|---|---|---|---|---|---|
| SCQ1 | What categories of AI model does the ontology distinguish under the AI Act's general-purpose AI rules? | What are the types of [AIModel]? | 2, 3 | 1, 2, 3, 4 | High | GeneralPurposeAIModel, SystemicRiskModel, OpenSourceExemptModel, SubstantiallyModifiedModel |
| SCQ2 | What types of release can an AI model have? | What are the types of [ReleaseType]? | 1, 3 | 4 | Medium | The five release types, e.g. OpenUnrestricted, APIAccess |
| SCQ3 | Which models presumed to carry systemic risk were released before 2 August 2025 and must therefore comply by 2 August 2027? | Which [SystemicRiskModel] has property [releaseDate] before [Date]? | 2 | 2, 6 | Medium | 15 models, e.g. GPT-4 (Mar 2023), Llama 3.1-405B |
| RCQ1 | Which organisation developed a given model, in which country is it based, and which model was it fine-tuned from? | Which [Organisation] is [AIModel] [developedBy]? (also [basedIn], [fineTunedFrom]) | 1, 2 | 3 | Medium | Emu3.5: BAAI; China; Qwen3-32B and Whisper v2 |
| RCQ2 | How many models presumed to carry systemic risk has each organisation developed? | How many [SystemicRiskModel] has property [developedBy] with each [Organisation]? | 3 | 2 | Low | OpenAI 5, xAI 3, four others 2 each |
| RCQ3 | For a given fine-tuned model, does the organisation that modified it become a provider? | Is [AIModel] a [SubstantiallyModifiedModel]? | 1 | 3, 5 | High | Emu3.5: yes (BAAI); Code Llama-70B: no (same developer) |
| RCQ4 | Which presumed classifications come from records that Epoch rates as speculative? | Which [AIModel] has property [hasComputeConfidence] with [Speculative]? | 3 | 1, 2 | Medium | 24 models |
| RCQ5 | How many general-purpose AI models does each sector develop? | How many [GeneralPurposeAIModel] has property [developedBy] with each [OrganisationType]? (via [hasOrganisationType]) | 3 | 1 | Low | Industry 299, Academia 35, Government 14, Research collective 10 |
| VCQ1 | Can a model be both presumed to carry systemic risk and qualify for the open-source exemption? | Can [A] also be [B]? | 1, 2 | 2, 4 | High | No: the classes are disjoint |
| VCQ2 | Can a model be presumed to carry systemic risk without being a general-purpose AI model? | Is [A] a subclass of [B]? | 2 | 1, 2 | High | No: SystemicRiskModel is a subclass of GeneralPurposeAIModel |
| FCQ1 | Is an AI model an information artefact rather than a physical object? | Is [A] a subclass of [B]? | all | n/a | Low | Yes: an IAO information content entity |
| FCQ2 | Is fine-tuning represented as an event, or as a relationship between two models? | Is [A] a [B]? | 1 | 5 | Medium | A relationship (fineTunedFrom) |
| MpCQ1 | Is every AI model necessarily developed by at least one organisation? | Is it true that every [A] has at least 1 [B]? | 1, 2 | 3 | Medium | Yes: every AIModel is developedBy some Organisation |
| MpCQ2 | Is every general-purpose AI model necessarily one that generates text, speech, images or video? | Is it true that every [A] has property [R]? | 2 | 1 | High | Yes: rule R1 requires an output modality |

## 3. Conceptual model and knowledge acquisition

### 3.1 Glossary of terms

Sources become `rdfs:isDefinedBy` annotations. Direction traces the middle-out path: start, down from the Act, or up from the data. Group places each term in one of four clusters.

**Term extraction (✓ same term, ≈ related term, – not found; full lists in `stage-1/term-extraction/`)**

| Ontology term | spaCy | Gemini | Taken from |
|---|---|---|---|
| AIModel | ≈ model | ✓ | Art. 53; DPV |
| Organisation | ≈ actor | ≈ Actor | Epoch |
| ReleaseType | – | ≈ Licence | Epoch |
| GeneralPurposeAIModel | ✓ | ✓ | Guidelines 2.1 |
| SystemicRiskModel | ≈ systemic risk | ≈ GPAI Model with Systemic Risk | Art. 51 |
| OpenSourceExemptModel | ≈ exception | ≈ Free and Open-Source Licence | Art. 53(2) |
| FineTunedModel | ≈ modification | ≈ Modified GPAI Model | Guidelines 3.2; Epoch |
| SubstantiallyModifiedModel | ≈ downstream modifier | ≈ Downstream Modifier | Guidelines 3.2 |
| OrganisationType | – | – | Epoch |
| OutputModality | ≈ text, image | ≈ Modality | Guidelines 2.1 |
| ComputeConfidence | – | – | Epoch |
| Country | – | – | Epoch |
| developedBy | – | ✓ | Epoch |
| fineTunedFrom | ≈ modify | ≈ isModificationOf | Guidelines 3.2; Epoch |
| hasReleaseType | – | ≈ releasedUnderLicence | Epoch |
| generates | ✓ generate | ≈ generatesModality | Guidelines 2.1 |
| trainingCompute | ✓ training compute | ≈ trainingComputeFLOP | Guidelines; Epoch |
| fineTuneCompute | ≈ compute | ≈ modificationTrainingComputeFLOP | Guidelines 3.2; Epoch |
| releaseDate | ≈ place, market | ≈ placedOnMarketIn | Epoch |
| ComplianceDeadline, hasComplianceDeadline, deadlineDate | – | – | Art. 111(3), 113 |
| hasComputeConfidence, hasOrganisationType, basedIn, sourceLink, epochLastModified | – | – | Epoch |
| *Rejected:* Provider | ✓ | ✓ | Role fixed by R3 (4.1) |
| *Rejected:* AI system, downstream provider | ≈ AI system | ✓ | Out of scope (2.2) |
| *Rejected:* Commission decision, qualified alert | ≈ commission | ✓ | Non-compute grounds, out of scope |
| *Rejected:* licence rights and restrictions | – | ✓ | Licence terms out of scope |
| *Rejected:* parameters, tokens, hardware | ≈ billion parameter | ✓ | No CQ needs them |
| *Rejected:* article, section, paragraph | ✓ | – | Document structure |

**Classes**

| Term | Definition | Source | Direction | Group |
|---|---|---|---|---|
| AIModel | A system trained on data to produce outputs, such as text or images, from the inputs it receives. The term refers to the trained model itself, not to applications or services built on it. | Adapted from W3C DPV AI extension (`ai:Model`) | Start (middle) | Model |
| Organisation | A company, university, research group or other body that develops AI models. | Own definition | Start (middle) | Developer |
| ReleaseType | How a model is made available to people outside the organisation that developed it, for example as downloadable weights or through an online service. | Adapted from Epoch AI, "Model accessibility" | Up from data | Model |
| GeneralPurposeAIModel | An AI model presumed to be general-purpose under the EU AI Act because it was trained with more than 10²³ FLOP and can generate text or speech, or images or video from text. This threshold is the European Commission's indicative test, not a fixed legal rule. | AI Act Art. 3(63); Commission GPAI guidelines (2025) | Down from AIModel | Legal |
| SystemicRiskModel | A general-purpose AI model trained with more than 10²⁵ FLOP. The AI Act presumes such models have high-impact capabilities, and therefore systemic risk, which brings additional obligations. The Commission can confirm or overturn this presumption. | AI Act Art. 51(2) | Down from GeneralPurposeAIModel | Legal |
| OpenSourceExemptModel | A general-purpose AI model without systemic risk whose weights are released under a free and open-source licence. It is exempt from the technical documentation duties in Article 53(1)(a) and (b), but must still publish a training-content summary and a copyright policy. | AI Act Art. 53(2) | Down from GeneralPurposeAIModel | Legal |
| FineTunedModel | An AI model created by further training an existing model, its parent. Models trained from scratch (base models) have no class of their own: they are found by query as models with no recorded parent, because a reasoner does not treat a missing link as proof that none exists. | Own definition | Down from AIModel | Model |
| SubstantiallyModifiedModel | A fine-tuned general-purpose AI model whose extra training used more than one third of its parent's training compute, carried out by an organisation other than the parent's developer. That organisation is treated as the provider of the new model. | Adapted from Commission GPAI guidelines (2025) | Down from FineTunedModel | Legal |
| OrganisationType | The sector an organisation belongs to, such as industry, academia or government. | Own definition; term from Epoch AI, "Organization categorization" | Up from data | Developer |
| OutputModality | A kind of content a model can produce: text, speech, image or video. | Adapted from Commission GPAI guidelines (2025) | Up from data | Model |
| ComputeConfidence | How reliable Epoch AI considers a model's recorded figures to be. | Adapted from Epoch AI, "Confidence" | Up from data | Data quality |
| Country | The country in which an organisation is based. Each country is linked to its Wikidata entry, so further facts, such as EU membership, can be retrieved. | Own definition; term from Epoch AI, "Country (of organization)" | Up from data | Developer |
| ComplianceDeadline | The date from which the AI Act's general-purpose AI obligations apply to a model: 2 August 2027 for models placed on the market before 2 August 2025, and 2 August 2025 for all later ones. | AI Act Art. 111(3), 113 | Down from the Act | Legal |

**Individuals (fixed values)**

| Term | Type | Definition | Source |
|---|---|---|---|
| OpenUnrestricted | ReleaseType | The weights can be downloaded and used for any purpose, including commercial use. | Adapted from Epoch AI |
| OpenRestricted | ReleaseType | The weights can be downloaded, but the licence limits some uses, for example by number of users or type of application. | Adapted from Epoch AI |
| OpenNonCommercial | ReleaseType | The weights can be downloaded for research or other non-commercial use only. | Adapted from Epoch AI |
| APIAccess | ReleaseType | The model can be used through an API (an interface that lets other software send it requests). Its weights are not public. | Adapted from Epoch AI |
| HostedAccess | ReleaseType | The model can be used only through the developer's own product, such as a chat website. There is no API and the weights are not public. | Adapted from Epoch AI |
| Text, Speech, Image, Video | OutputModality | The model can generate written text, spoken language, images from text, or video from text, respectively. | Adapted from Commission GPAI guidelines (2025) |
| Industry | OrganisationType | A company or other commercial organisation. | Adapted from Epoch AI |
| Academia | OrganisationType | A university or other academic institution. | Adapted from Epoch AI |
| ResearchCollective | OrganisationType | A non-profit research institute or open research collaboration that is neither a company nor a university, such as the Allen Institute for AI or EleutherAI. | Own definition; term from Epoch AI |
| Government | OrganisationType | A government body or state-run research organisation. | Own definition; term from Epoch AI |
| Confident | ComputeConfidence | Based on reliable primary sources; Epoch expects the figures to be within a factor of 3. | Adapted from Epoch AI |
| Likely | ComputeConfidence | Same method as Confident but less reliable inputs; within a factor of 10. | Adapted from Epoch AI |
| Speculative | ComputeConfidence | Epoch's best guess; within a factor of 30. | Adapted from Epoch AI |
| Unknown | ComputeConfidence | Too little information for even a speculative estimate. | Adapted from Epoch AI |
| Deadline2025 | ComplianceDeadline | 2 August 2025, the deadline for models placed on the market on or after that date. | AI Act Art. 113(b) |
| Deadline2027 | ComplianceDeadline | 2 August 2027, the deadline for models placed on the market before 2 August 2025. | AI Act Art. 111(3) |

**Object properties (links between things)**

| Term | From → To | Definition | Source | Group |
|---|---|---|---|---|
| developedBy | AIModel → Organisation | Links a model to the organisation that developed it. | Own definition; values from Epoch "Organization" | Developer |
| fineTunedFrom | AIModel → AIModel | Links a fine-tuned model to the model it was trained from (its parent). | Own definition; values from Epoch "Base model" | Model |
| hasReleaseType | AIModel → ReleaseType | Links a model to the way it is made available. | Own definition; values from Epoch "Model accessibility" | Model |
| generates | AIModel → OutputModality | Links a model to a kind of content it can produce. | Own definition; values from Epoch "Domain", "Task" | Model |
| hasComputeConfidence | AIModel → ComputeConfidence | Links a model to Epoch's confidence in its figures. Epoch rates the most uncertain of training compute, parameters and dataset size, so the compute figure is at least this reliable. | Adapted from Epoch AI; values from Epoch "Confidence" | Data quality |
| hasOrganisationType | Organisation → OrganisationType | Links an organisation to its sector. | Own definition; values from Epoch "Organization categorization" | Developer |
| basedIn | Organisation → Country | Links an organisation to the country where it is based. | Own definition; values from Epoch "Country (of organization)" | Developer |
| hasComplianceDeadline | AIModel → ComplianceDeadline | Links a model to the date from which the AI Act's general-purpose AI obligations apply to it. The reasoner assigns it from the model's release date (rule R6). | AI Act Art. 111(3); inferred (R6) | Legal |

**Data properties (values)**

| Term | Applies to | Value | Definition | Source | Group |
|---|---|---|---|---|---|
| trainingCompute | AIModel | number (FLOP) | Total computation used to train the model, counted in FLOP (individual floating-point calculations). For a fine-tuned model it includes its parent's training. | Own definition; values from Epoch "Training compute (FLOP)" | Model |
| fineTuneCompute | AIModel | number (FLOP) | Computation used only for a fine-tuned model's extra training, in FLOP. | Own definition; values from Epoch "Finetune compute (FLOP)" | Model |
| releaseDate | AIModel | date-time | The date the model was first published, stored at midnight UTC because OWL reasoners compare date-times but not plain dates. | Own definition; values from Epoch "Publication date" | Model |
| deadlineDate | ComplianceDeadline | date-time | The calendar date of a compliance deadline, stored at midnight UTC. | Own definition | Legal |
| sourceLink | AIModel | web address | The paper or announcement Epoch AI cites for the model, so its figures can be checked at source. | Own definition; values from Epoch "Link" | Data quality |
| epochLastModified | AIModel | date-time | When Epoch AI last updated the model's record; used to judge how current the data is. | Own definition; values from Epoch "Last modified" | Data quality |

### 3.2 Data dictionary

**Column mapping (Epoch AI → ontology)**

| Epoch column | Ontology term | How the value is converted |
|---|---|---|
| Model | AIModel (individual) | One individual per row; the name becomes its label (a repeated name gets its own individual) |
| Organization | developedBy → Organisation | One link per organisation, splitting at commas not followed by a space (so "Co., Ltd." stays whole); joint developments get several links |
| Organization categorization | hasOrganisationType | Matched to the organisations in listed order; where the lists differ in length, taken from the same organisation's other Epoch records; blank → no value |
| Country (of organization) | basedIn → Country | Matched to organisations as for categorization; each country linked to its Wikidata entry; "Multinational" → no value |
| Model accessibility | hasReleaseType | Matched to one of the five release types; blank → no value; "Unreleased" and "Limited access" rows are excluded |
| Domain, Task | generates | Text when a task produces text (36 tasks, listed in `stage-2/scripts/build_kg.py`); speech synthesis → Speech; text-to-image or image generation → Image; text-to-video or video generation → Video |
| Training compute (FLOP) | trainingCompute | Stored as a number; left empty when Epoch gives no figure |
| Finetune compute (FLOP) | fineTuneCompute | Stored as a number; only for fine-tuned models. The script reports any model whose total compute differs from its parent's plus this, without changing Epoch's figures |
| Base model | fineTunedFrom | Despite its name, this column holds the **parent** model, not a model trained from scratch. Where two parents are listed, both are linked |
| Publication date | releaseDate; hasComplianceDeadline | Stored as a date-time at midnight UTC; the deadline is inferred from it (rule R6) |
| Link | sourceLink | One value per web address; blank → no value |
| Last modified | epochLastModified | Stored as a date-time |
| Confidence | hasComputeConfidence | Matched to the value of the same name; blank → no value |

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
| R1 General-purpose | trainingCompute > 10²³ and generates Text, Speech, Image or Video | GeneralPurposeAIModel | OWL reasoner |
| R2 Systemic risk | GeneralPurposeAIModel and trainingCompute > 10²⁵ | SystemicRiskModel | OWL reasoner |
| R3 Provider shift | FineTunedModel and GeneralPurposeAIModel, fineTuneCompute > ⅓ of a parent's trainingCompute, developed by a different organisation from that parent | SubstantiallyModifiedModel | SPARQL rule (OWL cannot compare two models' numbers) |
| R4 Exemption | GeneralPurposeAIModel, hasReleaseType OpenUnrestricted, trainingCompute ≤ 10²⁵ | OpenSourceExemptModel | OWL reasoner |
| R5 Fine-tuned | has a fineTunedFrom link | FineTunedModel | OWL reasoner |
| R6 Deadline | GeneralPurposeAIModel and releaseDate before 2 Aug 2025 (or on/after it) | hasComplianceDeadline Deadline2027 (or Deadline2025) | OWL reasoner |


### 3.3 Diagram

The diagram uses Chowlk (Chávez-Feria et al., 2022), a UML-based notation for OWL; its editable source is `stage-1/conceptual-model.drawio`.

<!-- Diagram image removed 6 Dec: re-export from stage-1/conceptual-model.drawio when the diagram is final -->


## 4. Design patterns and reuse

### 4.1 Ontology design patterns

Release type, output modality, compute confidence, organisation type and compliance deadline follow the value-set pattern (Rector, 2005): each class is a closed list of individuals, so a release type is a value a model has, not a kind of model. The legal categories follow Rector's (2003) normalisation: simple asserted hierarchies stay separate, and the regulatory classes are defined by necessary and sufficient conditions so the reasoner assigns models to them. I rejected two patterns. The n-ary relation pattern would record each fine-tuning as an event holding its compute, but one derivation link with an extra-training value answers every CQ more simply. MODL's AgentRole pattern (Shimizu, Hirt and Hitzler, 2019) fits provider, a role an organisation holds for a specific model, but rule R3 fully determines that role, so a role class would answer no further CQ.

### 4.2 Alignment

Alignments use the weakest link that remains true. Subclass and subproperty links to PROV-O apply where every member of my term belongs to the external one. `skos:closeMatch` applies where meanings overlap but differ: GeneralPurposeAIModel is a compute-based presumption, not DPV's legal definition, so equivalence would be false. `owl:sameAs` links only individuals naming the same thing, such as countries and their Wikidata entries, used for federated queries in Stage 4. Nothing is imported, which keeps reasoning fast.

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
- European Commission (2025) *Commission Guidelines on the scope of the obligations for providers of general-purpose AI models established by Regulation (EU) 2024/1689 (AI Act)*, C(2025) 7719 final, 19 November 2025. Brussels: European Commission.
- European Union (2024) Regulation (EU) 2024/1689 (Artificial Intelligence Act), as amended by Regulation (EU) 2026/1744. *Official Journal of the European Union*.
- Fernández-López, M., Gómez-Pérez, A. and Juristo, N. (1997) 'METHONTOLOGY: from ontological art towards ontological engineering', in *Proceedings of the AAAI97 Spring Symposium*, Stanford, pp. 33-40.
- Information Artifact Ontology (IAO). Available at: https://github.com/information-artifact-ontology/IAO
- Keet, C.M. and Khan, Z.C. (2025) 'Characterising competency questions for ontologies', in *Proceedings of the Joint Ontology Workshops (JOWO 2025)*. CEUR Workshop Proceedings, 4176.
- Keet, C.M., Mahlaza, Z. and Antia, M.J. (2019) 'CLaRO: a controlled language for authoring competency questions', in *Metadata and Semantic Research (MTSR 2019)*. Springer, pp. 3-15.
- Rector, A.L. (2003) 'Modularisation of domain ontologies implemented in description logics and related formalisms including OWL', in *Proceedings of the 2nd International Conference on Knowledge Capture (K-CAP 2003)*. ACM, pp. 121-128.
- Rector, A. (ed.) (2005) *Representing Specified Values in OWL: "value partitions" and "value sets"*. W3C Working Group Note.
- Shimizu, C., Hirt, Q. and Hitzler, P. (2019) 'MODL: a modular ontology design library', in *Proceedings of the 10th Workshop on Ontology Design and Patterns (WOP 2019)*. CEUR Workshop Proceedings 2459, pp. 47-58.
- Suárez-Figueroa, M.C., Gómez-Pérez, A. and Fernández-López, M. (2012) 'The NeOn methodology for ontology engineering', in Suárez-Figueroa, M.C. et al. (eds) *Ontology Engineering in a Networked World*. Springer, pp. 9-34.
- W3C (2013) *PROV-O: The PROV Ontology*. W3C Recommendation.
- W3C Data Privacy Vocabularies and Controls Community Group (2025) *DPV AI and EU AI Act extensions*. Available at: https://w3id.org/dpv/legal/eu/aiact
