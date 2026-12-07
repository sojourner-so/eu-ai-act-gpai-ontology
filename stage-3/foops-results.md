# FOOPS! results (https://foops.linkeddata.es, version of August 2025), 30 Nov 2026

Input: `stage-2/aim.ttl` uploaded as a file (File mode: FOOPS! does not run Accessible tests in this mode).

| Run | Overall | Findable | Accessible | Interoperable | Reusable |
|---|---|---|---|---|---|
| 1 (before fixes) | 72% | 1.83/4 | not run | 3/3 | 5.92/8 |
| 2 (after fixes) | 86% | 3/4 | not run | 3/3 | 6.83/8 |

| Test | Run 1 | Run 2 | Action |
|---|---|---|---|
| PURL1 persistent URL | 0% | 0% | Not fixed: namespace is Protégé's standard form, not a registered persistent address (decision, 27 Nov) |
| VER1 version IRI | 0% | 100% | Added `owl:versionIRI .../aim/0.1.0` |
| OM1 minimum metadata | 83% | 100% | Version IRI added |
| FIND1 prefix | 100% | 100% | |
| RDF1 RDF syntax | 100% | 100% | |
| VOC1, VOC2 vocabulary reuse | 100% | 100% | |
| OM2 recommended metadata | 75% | 100% | Added `dcterms:bibliographicCitation` |
| OM3 detailed metadata | 17% | 33% | Added `dcterms:publisher`. Not added: DOI, logo, status, issued date (the ontology has not been formally published; adding them would be false) |
| VOC3 labels (27 terms) | 100% | 100% | |
| VOC4 definitions (27 terms) | 100% | 100% | |
| OM4_1, OM4_2 licence present and resolvable | 100% | 100% | |
| OM5_1 basic provenance | 100% | 100% | |
| OM5_2 detailed provenance | 0% | 50% | Publisher added; issued date not added (not published) |

## Run 3: URI mode, 7 Dec 2026

Input: `https://raw.githubusercontent.com/sojourner-so/eu-ai-act-gpai-ontology/main/stage-2/aim.ttl` (repository public). URI mode runs the Accessible tests and further tests on the ontology's own IRI.

| Area | Score |
|---|---|
| Overall | 60% |
| Findable | 3/9 |
| Accessible | 1.5/3 |
| Interoperable | 3/3 |
| Reusable | 6.83/9 |

| Test | Result | Reason |
|---|---|---|
| PURL1 persistent URL | 0% | Namespace is not a registered persistent address |
| URI1 ontology URI resolves | 0% | The semanticweb.org namespace is not published |
| VER2 version IRI resolves | 0% | As URI1 |
| URI2 consistent ontology IDs | 0% | Loaded from GitHub, while the ontology's own IRI is the semanticweb.org namespace |
| FIND2 prefix in prefix.cc or LOV | 0% | Not registered |
| FIND3 / FIND_3_BIS in a community registry | 0% | Not registered |
| CN1 content negotiation | 50% | RDF returned, no HTML |
| DOC1 HTML documentation | 0% | No HTML documentation at the ontology IRI |
| HTTP1 open protocol | 100% | |
| VER1, OM1, FIND1, OM2, VOC1 to VOC4, OM4_1, OM4_2, OM5_1, RDF1 | 100% | |
| OM3 detailed metadata | 33% | No DOI, logo, status or issue date (not published) |
| OM5_2 detailed provenance | 50% | No issue date (not published) |

Every test that depends on the file itself passed; the failures come from the ontology not being published under a resolvable, registered address.
