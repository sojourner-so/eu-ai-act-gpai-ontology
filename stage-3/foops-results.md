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
