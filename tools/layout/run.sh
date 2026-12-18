#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
mkdir -p tools/layout/out/classes
GSON=$(tr ':' '\n' < build/cp.txt | grep gson)
javac --release 21 -nowarn -encoding UTF-8 -cp "build/classes:$GSON" -d tools/layout/out/classes tools/layout/Analyze.java
java -Djava.awt.headless=true -cp "tools/layout/out/classes:build/classes:$GSON" -Droot=. Analyze "$@"
