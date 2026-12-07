# Rule R3 (SPARQL Update, run in Fuseki AFTER loading aim.ttl, aim-data.ttl and aim-inferred.ttl).
# A fine-tuned general-purpose AI model becomes a SubstantiallyModifiedModel when its extra training
# used more than one third of a parent's training compute (3 x fineTuneCompute > parent compute)
# and it shares no developer with that parent. Models or parents with no recorded developer are skipped.
# Expected (computed independently from aim-data.ttl, 30 Nov 2026): 1 model, Emu3.5.
# Not inserted: Code Llama-70B (0.52, same developer as Llama 2-70B), MiniMax-M1-40k/80k (same developer).
PREFIX aim: <http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX obo: <http://purl.obolibrary.org/obo/>

INSERT { ?m a aim:SubstantiallyModifiedModel }
WHERE {
  ?m a aim:FineTunedModel , aim:GeneralPurposeAIModel ;
     aim:fineTunedFrom ?p ;
     aim:fineTuneCompute ?ft ;
     aim:developedBy ?anyMDev .
  ?p aim:trainingCompute ?pc ;
     aim:developedBy ?anyPDev .
  FILTER (3 * ?ft > ?pc)
  FILTER NOT EXISTS { ?m aim:developedBy ?shared . ?p aim:developedBy ?shared }
}
