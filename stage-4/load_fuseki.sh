#!/bin/sh
# Load the ontology, knowledge graph and HermiT inferences into a running Fuseki dataset, then apply rule R3.
# Usage (repo root, Fuseki running with an updatable dataset called "aim"):  sh stage-4/load_fuseki.sh
set -e
DS="${FUSEKI_DATASET:-http://localhost:3030/aim}"
for f in stage-2/aim.ttl stage-2/data/aim-data.ttl stage-2/data/aim-inferred.ttl; do
  [ -f "$f" ] || { echo "Missing $f (run stage-2/scripts/reason.sh first for aim-inferred.ttl)"; exit 1; }
  curl -sf -X POST -H "Content-Type: text/turtle; charset=utf-8" --data-binary "@$f" "$DS/data?default" > /dev/null
  echo "Loaded $f"
done
curl -sf -X POST --data-urlencode "update@stage-2/queries/r3-substantial-modification.ru" "$DS/update" > /dev/null
echo "Applied rule R3"
curl -s -G "$DS/query" -H "Accept: text/csv" --data-urlencode 'query=PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
SELECT ?class (COUNT(?m) AS ?n) WHERE { VALUES ?class { aim:GeneralPurposeAIModel aim:SystemicRiskModel aim:OpenSourceExemptModel aim:FineTunedModel aim:SubstantiallyModifiedModel } ?m a ?class } GROUP BY ?class'
echo "Expected: GeneralPurposeAIModel 330, SystemicRiskModel 25, OpenSourceExemptModel 150, FineTunedModel 442, SubstantiallyModifiedModel 1"
