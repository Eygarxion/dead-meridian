#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
: "${LIBS:?set LIBS to the libraries folder of a NeoForge installation}"
: "${MODS:?set MODS to a folder with the jars of the optional mods}"
mkdir -p build
{
  find "$LIBS" -name 'neoforge-*-client.jar'
  find "$LIBS" -name '*.jar' ! -name 'neoforge-*-client.jar' | sort
  find "$MODS" -maxdepth 1 -name '*.jar' ! -name 'deadmeridian*' | sort
} | paste -sd: > build/cp.txt
tr ':' '\n' < build/cp.txt | wc -l
