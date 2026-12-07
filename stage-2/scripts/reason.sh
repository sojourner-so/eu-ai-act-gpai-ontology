#!/bin/sh
# Run HermiT headless on the schema + knowledge graph and check the counts.
# Usage (from the repo root, in Terminal):
#   sh stage-2/scripts/reason.sh "/path/to/Protégé.app"
# Needs Java 11 or newer (`java -version`). Uses the HermiT and OWL API jars inside Protégé.
set -e
APP="$1"
if [ -z "$APP" ]; then echo "Give the path to Protégé.app, e.g. sh stage-2/scripts/reason.sh \"/Applications/Protégé.app\""; exit 1; fi
C="$APP/Contents"
# The OWL API bundle keeps its own dependencies (e.g. Caffeine) as nested jars: unpack them once.
LIB="${TMPDIR:-/tmp}/aim-owlapi-lib"
mkdir -p "$LIB"
unzip -o -q "$C/bundles/owlapi-osgidistribution.jar" 'lib/*' -d "$LIB"
# HermiT keeps its libraries (automaton, axiom) at the top level of its plugin jar
unzip -o -q -j "$C"/plugins/org.semanticweb.hermit-*.jar '*.jar' -d "$LIB/lib"
CP="$C/bundles/*:$C/plugins/*:$LIB/lib/*"
# Start afresh when the data or schema changed since the last run (files are emptied, not deleted)
P=stage-2/data/reasoning-progress.txt; O=stage-2/data/aim-inferred.ttl
if [ ! -f "$P" ] || [ stage-2/data/aim-data.ttl -nt "$P" ] || [ stage-2/aim.ttl -nt "$P" ]; then : > "$P"; : > "$O"; fi
java -Xmx4g -Dorg.slf4j.simpleLogger.defaultLogLevel=warn -Dlogback.configurationFile=stage-2/scripts/logback-quiet.xml -cp "$CP" stage-2/scripts/Reason.java stage-2/aim.ttl stage-2/data/aim-data.ttl stage-2/data/aim-inferred.ttl 50 150 | tee stage-2/data/reasoning-output.txt
echo
echo "Expected (independent recount from aim-data.ttl, 30 Nov 2026):"
echo "GeneralPurposeAIModel: 330 | SystemicRiskModel: 25 | OpenSourceExemptModel: 150 | FineTunedModel: 442"
echo "hasComplianceDeadline Deadline2027: 256 | hasComplianceDeadline Deadline2025: 74"
