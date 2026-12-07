# OOPS! results (https://oops.linkeddata.es), 7 Dec 2026

Input: schema only (`stage-2/aim.ttl`), converted to RDF/XML with Apache Jena riot (`riot --output=RDF/XML stage-2/aim.ttl`) and pasted into OOPS! (the ontology IRI does not resolve, so the URI option could not be used). An attempt on 30 Nov 2026 returned HTTP 503 three times.

| Pitfall | Severity | Run 1 (before) | Run 2 | Run 3 (final) | Action |
|---|---|---|---|---|---|
| P04 Unconnected elements | Minor | 3 (prov:Entity, prov:Organization, IAO) | 1 (IAO) | 1 (IAO) | Not an error: aim:AIModel is a subclass of the IAO class. Reported as a tool limitation |
| P08 Missing annotations | Minor | 5 (PROV and IAO placeholders) | 5 (comments only) | 0 | Labels, comments and rdfs:isDefinedBy added to the six external placeholders |
| P11 Missing domain or range | Important | 2 (prov:wasDerivedFrom, prov:wasAttributedTo) | 0 | 0 | PROV-O's own domains and ranges restated; prov:Agent placeholder added with prov:Organization under it |
| P13 No inverse properties | Minor | 10 | 10 | 10 | Kept: no CQ needs an inverse, SPARQL can follow links backwards, and 10 unused inverses would lower schema completeness |
| P22 Mixed naming conventions | Minor | yes | yes | yes | Kept: own terms use PascalCase classes and camelCase properties; most likely triggered by IAO_0000030 (OOPS! does not name the element) |
| P30 Equivalent classes not declared | Important | 1 (prov:Organization, aim:Organisation) | 0 | 0 | No change made for it: aim:Organisation is deliberately narrower (bodies that develop AI models), so subclass, not equivalence, is correct |
| Suggestion: symmetric or transitive | - | fineTunedFrom | + prov:wasDerivedFrom | same | Rejected: fineTunedFrom is asymmetric and one-step by design; PROV-O does not declare wasDerivedFrom transitive |
| Badge | | Important pitfalls | Minor pitfalls | Minor pitfalls | |

