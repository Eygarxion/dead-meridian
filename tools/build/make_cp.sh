#!/bin/bash
set -e
cd "$(dirname "$0")/../.."
LIBS="${LIBS:-/mnt/user-data/uploads/libraries}"
MODS="${MODS:-/mnt/user-data/uploads/Dead Meridian Geli_tirme Profili/mods}"
mkdir -p build
{
  find "$LIBS" -name 'neoforge-*-client.jar'
  find "$LIBS" -name '*.jar' ! -name 'neoforge-*-client.jar' | sort
  find "$MODS" -maxdepth 1 -name '*.jar' ! -name 'deadmeridian*' | sort
} | paste -sd: > build/cp.txt
tr ':' '\n' < build/cp.txt | wc -l
