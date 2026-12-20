#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
VERSION=$(python3 -c "import tomllib; print(tomllib.load(open('res/META-INF/neoforge.mods.toml','rb'))['mods'][0]['version'])")
JAR="build/deadmeridian-$VERSION.jar"
rm -rf build/classes build/jar && mkdir -p build/classes build/jar
find src -name '*.java' > build/sources.txt
status=0
javac --release 21 -nowarn -proc:none -encoding UTF-8 -cp "$(cat build/cp.txt)" -d build/classes @build/sources.txt > build/javac.log 2>&1 || status=$?
grep -v "^Picked up\|^Note:" build/javac.log || true
[ "$status" -eq 0 ] || { echo BUILD FAILED; exit 1; }
cp -r build/classes/* build/jar/ && cp -r res/* build/jar/
printf 'Manifest-Version: 1.0\nImplementation-Title: deadmeridian\nImplementation-Version: %s\n' "$VERSION" > build/MANIFEST.MF
rm -f build/deadmeridian-*.jar
jar --create --file "$JAR" --manifest build/MANIFEST.MF -C build/jar . 2>&1 | { grep -v "^Picked up" || true; }
ls -l "$JAR"
