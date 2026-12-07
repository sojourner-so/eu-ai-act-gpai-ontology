"""Build the aim ontology schema (TBox) as Turtle.

Reads the glossary tables in stage-1-specification.md so that every rdfs:comment
is the approved Stage 1 definition, word for word. Axioms follow the Stage 1 data
dictionary rules (R1, R2, R4, R5, R6) and the diagram.
Run from the repo root:  python3 stage-2/scripts/build_tbox.py
Output: stage-2/aim.ttl
"""
import re
import sys
from datetime import date

SPEC = "stage-1-specification.md"
OUT = "stage-2/aim.ttl"
NS = "http://www.semanticweb.org/solomonodubanjo/ontologies/2026/11/aim#"
ONT = NS.rstrip("#")

SRC_IRI = {
    "AI Act": "https://eur-lex.europa.eu/eli/reg/2024/1689/oj",
    "Commission GPAI guidelines": "https://ec.europa.eu/newsroom/dae/redirection/document/118340",
    "Epoch": "https://epoch.ai/data/ai-models",
    "DPV": "https://w3id.org/dpv/ai",
}

# Human-readable labels (Protégé shows these instead of the IRI names)
LABEL = {
    "AIModel": "AI model", "Organisation": "organisation", "ReleaseType": "release type",
    "GeneralPurposeAIModel": "general-purpose AI model", "SystemicRiskModel": "systemic-risk model",
    "OpenSourceExemptModel": "open-source exempt model", "FineTunedModel": "fine-tuned model",
    "SubstantiallyModifiedModel": "substantially modified model", "OrganisationType": "organisation type",
    "OutputModality": "output modality", "ComputeConfidence": "compute confidence", "Country": "country",
    "ComplianceDeadline": "compliance deadline",
    "OpenUnrestricted": "open weights, unrestricted", "OpenRestricted": "open weights, restricted",
    "OpenNonCommercial": "open weights, non-commercial", "APIAccess": "API access",
    "HostedAccess": "hosted access", "Text": "text", "Speech": "speech", "Image": "image", "Video": "video",
    "Industry": "industry", "Academia": "academia", "ResearchCollective": "research collective",
    "Government": "government", "Confident": "confident", "Likely": "likely",
    "Speculative": "speculative", "Unknown": "unknown",
    "Deadline2025": "2 August 2025 deadline", "Deadline2027": "2 August 2027 deadline",
    "developedBy": "developed by", "fineTunedFrom": "fine-tuned from", "hasReleaseType": "has release type",
    "generates": "generates", "hasComputeConfidence": "has compute confidence",
    "hasOrganisationType": "has organisation type", "basedIn": "based in",
    "hasComplianceDeadline": "has compliance deadline", "trainingCompute": "training compute (FLOP)",
    "fineTuneCompute": "fine-tune compute (FLOP)", "releaseDate": "release date",
    "sourceLink": "source link", "epochLastModified": "Epoch last modified", "deadlineDate": "deadline date",
}

# The glossary defines Text, Speech, Image, Video in one row ("respectively"); split it per value
SPLIT_DEF = {
    "Text": "The model can generate written text.",
    "Speech": "The model can generate spoken language.",
    "Image": "The model can generate images from text.",
    "Video": "The model can generate video from text.",
}

DATATYPE = {"number (FLOP)": "xsd:decimal", "date-time": "xsd:dateTime", "web address": "xsd:anyURI"}


def table_after(lines, heading):
    """Rows of the first markdown table after a line starting with heading."""
    start = next(i for i, l in enumerate(lines) if l.startswith(heading))
    rows, seen = [], False
    for l in lines[start + 1:]:
        if l.startswith("|"):
            seen = True
            cells = [c.strip() for c in l.strip().strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            rows.append(cells)
        elif seen:
            break
    return rows[0], rows[1:]


def lit(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"@en'


def annotations(term, definition, source):
    out = [f"    rdfs:label {lit(LABEL[term])}", f"    rdfs:comment {lit(definition)}",
           f"    dcterms:source {lit(source)}"]
    if source.startswith("Own definition"):
        out.append(f"    rdfs:isDefinedBy <{ONT}>")
    else:
        for key, iri in SRC_IRI.items():
            if key in source:
                out.append(f"    rdfs:isDefinedBy <{iri}>")
    return out


def block(subject, triples):
    sep = "\n" if subject.startswith("[") else " ;\n"  # a blank-node subject takes no ";"
    return subject + sep + " ;\n".join(triples) + " .\n"


def facet(dtype, op, value):
    return (f"[ a rdfs:Datatype ; owl:onDatatype {dtype} ; "
            f"owl:withRestrictions ( [ xsd:{op} {value} ] ) ]")


def some_data(prop, dtype, op, value):
    return f"[ a owl:Restriction ; owl:onProperty aim:{prop} ; owl:someValuesFrom {facet(dtype, op, value)} ]"


def main():
    lines = open(SPEC, encoding="utf-8").read().split("\n")
    _, classes = table_after(lines, "**Classes**")
    _, individuals = table_after(lines, "**Individuals (fixed values)**")
    _, objprops = table_after(lines, "**Object properties")
    _, dataprops = table_after(lines, "**Data properties")

    E23 = '"100000000000000000000000"^^xsd:decimal'
    E25 = '"10000000000000000000000000"^^xsd:decimal'
    CUTOFF = '"2025-08-02T00:00:00Z"^^xsd:dateTime'

    class_axioms = {
        "AIModel": ["    rdfs:subClassOf prov:Entity , obo:IAO_0000030 , "
                    "[ a owl:Restriction ; owl:onProperty aim:developedBy ; owl:someValuesFrom aim:Organisation ]",
                    "    skos:closeMatch dpv-ai:Model"],
        "Organisation": ["    rdfs:subClassOf prov:Organization"],
        "GeneralPurposeAIModel": [
            "    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( aim:AIModel "
            + some_data("trainingCompute", "xsd:decimal", "minExclusive", E23)
            + " [ a owl:Restriction ; owl:onProperty aim:generates ; owl:someValuesFrom aim:OutputModality ] ) ]",
            "    skos:closeMatch eu-aiact:GPAIModel"],
        "SystemicRiskModel": [
            "    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( aim:GeneralPurposeAIModel "
            + some_data("trainingCompute", "xsd:decimal", "minExclusive", E25) + " ) ]",
            "    owl:disjointWith aim:OpenSourceExemptModel"],
        "OpenSourceExemptModel": [
            "    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( aim:GeneralPurposeAIModel "
            "[ a owl:Restriction ; owl:onProperty aim:hasReleaseType ; owl:hasValue aim:OpenUnrestricted ] "
            + some_data("trainingCompute", "xsd:decimal", "maxInclusive", E25) + " ) ]"],
        "FineTunedModel": [
            "    owl:equivalentClass [ a owl:Class ; owl:intersectionOf ( aim:AIModel "
            "[ a owl:Restriction ; owl:onProperty aim:fineTunedFrom ; owl:someValuesFrom aim:AIModel ] ) ]"],
        "SubstantiallyModifiedModel": ["    rdfs:subClassOf aim:FineTunedModel , aim:GeneralPurposeAIModel"],
    }
    value_sets = {}
    for term, typ, _, _ in individuals:
        for name in [t.strip() for t in term.split(",")]:
            value_sets.setdefault(typ, []).append(name)
    for typ, members in value_sets.items():
        class_axioms.setdefault(typ, []).append(
            "    owl:equivalentClass [ a owl:Class ; owl:oneOf ( "
            + " ".join("aim:" + m for m in members) + " ) ]")

    out = []
    out.append("""@prefix aim: <%s> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix vann: <http://purl.org/vocab/vann/> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix dpv-ai: <https://w3id.org/dpv/ai#> .
@prefix eu-aiact: <https://w3id.org/dpv/legal/eu/aiact#> .

# Generated by stage-2/scripts/build_tbox.py from stage-1-specification.md. Do not edit by hand.
""" % NS)

    out.append(block(f"<{ONT}> a owl:Ontology", [
        '    dcterms:title "AI models under the EU AI Act GPAI rules"@en',
        "    dcterms:description " + lit(
            "Determines how the EU AI Act's rules for general-purpose AI models apply to individual "
            "models: which are presumed general-purpose, which are presumed to carry systemic risk, which "
            "qualify for the open-source exemption and, for fine-tuned models, whether the modifying "
            "organisation becomes a provider. Results are presumptions, not legal advice."),
        '    dcterms:creator "Solomon Odubanjo"',
        '    dcterms:created "2026-11-15"^^xsd:date',
        '    owl:versionInfo "0.1.0"',
        f"    owl:versionIRI <{ONT}/0.1.0>",
        '    dcterms:publisher "Solomon Odubanjo"',
        "    dcterms:bibliographicCitation " + lit(
            "Odubanjo, S. (2026) AI models under the EU AI Act GPAI rules, version 0.1.0. OWL ontology, "
            "CMM304 Knowledge Modelling coursework, Robert Gordon University."),
        "    dcterms:license <https://creativecommons.org/licenses/by/4.0/>",
        "    dcterms:source <https://epoch.ai/data/ai-models>",
        "    rdfs:comment " + lit("Model data from Epoch AI, Data on AI Models (CC BY 4.0), downloaded "
                                  "22 November 2026."),
        '    vann:preferredNamespacePrefix "aim"',
        f'    vann:preferredNamespaceUri "{NS}"']))

    out.append("""# External terms used in alignments (referenced, not imported)
# Labels and PROV-O's own domains and ranges restated after the OOPS! scan of 7 Dec 2026 (P08, P11; comments added after run 2)
prov:Entity a owl:Class ;
    rdfs:label "Entity (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
prov:Agent a owl:Class ;
    rdfs:label "Agent (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
prov:Organization a owl:Class ;
    rdfs:label "Organization (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:subClassOf prov:Agent ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
obo:IAO_0000030 a owl:Class ;
    rdfs:label "information content entity (IAO)"@en ;
    rdfs:comment "Term reused from the Information Artifact Ontology (IAO), where it is defined. Referenced, not imported."@en ;
    rdfs:isDefinedBy <http://purl.obolibrary.org/obo/iao.owl> .
prov:wasDerivedFrom a owl:ObjectProperty ;
    rdfs:label "was derived from (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:domain prov:Entity ;
    rdfs:range prov:Entity ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
prov:wasAttributedTo a owl:ObjectProperty ;
    rdfs:label "was attributed to (PROV-O)"@en ;
    rdfs:comment "Term reused from PROV-O, where it is defined. Referenced, not imported."@en ;
    rdfs:domain prov:Entity ;
    rdfs:range prov:Agent ;
    rdfs:isDefinedBy <http://www.w3.org/ns/prov-o#> .
skos:closeMatch a owl:AnnotationProperty .
dcterms:source a owl:AnnotationProperty .
""")

    out.append("#################### Classes\n")
    for term, definition, source, _, _ in classes:
        out.append(block(f"aim:{term} a owl:Class", annotations(term, definition, source)
                         + class_axioms.get(term, [])))

    out.append("# R6: compliance deadline, assigned by the reasoner (general class axioms)\n")
    for op, deadline in (("maxExclusive", "Deadline2027"), ("minInclusive", "Deadline2025")):
        out.append(block("[ a owl:Class ; owl:intersectionOf ( aim:GeneralPurposeAIModel "
                         + some_data("releaseDate", "xsd:dateTime", op, CUTOFF) + " ) ]",
                         [f"    rdfs:subClassOf [ a owl:Restriction ; owl:onProperty aim:hasComplianceDeadline ; "
                          f"owl:hasValue aim:{deadline} ]"]))

    out.append("#################### Object properties\n")
    extra = {"developedBy": ["    rdfs:subPropertyOf prov:wasAttributedTo"],
             "fineTunedFrom": ["    a owl:AsymmetricProperty", "    rdfs:subPropertyOf prov:wasDerivedFrom"]}
    for term, fromto, definition, source, _ in objprops:
        dom, rng = [x.strip() for x in fromto.split("→")]
        out.append(block(f"aim:{term} a owl:ObjectProperty",
                         [f"    rdfs:domain aim:{dom}", f"    rdfs:range aim:{rng}"]
                         + extra.get(term, []) + annotations(term, definition, source)))

    out.append("#################### Data properties\n")
    for term, applies, value, definition, source, _ in dataprops:
        triples = [f"    rdfs:domain aim:{applies}", f"    rdfs:range {DATATYPE[value]}"]
        if term == "trainingCompute":
            triples.insert(0, "    a owl:FunctionalProperty")
        out.append(block(f"aim:{term} a owl:DatatypeProperty", triples + annotations(term, definition, source)))

    out.append("#################### Individuals (fixed values)\n")
    all_inds = []
    for term, typ, definition, source in individuals:
        names = [t.strip() for t in term.split(",")]
        for name in names:
            all_inds.append(name)
            if len(names) > 1:  # one glossary row defines several values "respectively"
                definition = SPLIT_DEF[name]
            triples = annotations(name, definition, source)
            if name == "Deadline2025":
                triples.append('    aim:deadlineDate "2025-08-02T00:00:00Z"^^xsd:dateTime')
            if name == "Deadline2027":
                triples.append('    aim:deadlineDate "2027-08-02T00:00:00Z"^^xsd:dateTime')
            out.append(block(f"aim:{name} a owl:NamedIndividual , aim:{typ}", triples))

    out.append("[ a owl:AllDifferent ; owl:distinctMembers ( "
               + " ".join("aim:" + n for n in all_inds) + " ) ] .\n")

    open(OUT, "w", encoding="utf-8").write("\n".join(out))
    print(f"Wrote {OUT}: {len(classes)} classes, {len(objprops)} object properties, "
          f"{len(dataprops)} data properties, {len(all_inds)} individuals")


if __name__ == "__main__":
    sys.exit(main())
