#!/bin/bash
set -e
cd "$(dirname "$0")"
rm -rf build/classes build/jar && mkdir -p build/classes build/jar
javac --release 21 -nowarn -proc:none -encoding UTF-8 -cp "$(cat build/cp.txt)" -d build/classes $(find src -name '*.java') > build/javac.log 2>&1 || true
grep -v "^Picked up\|^Note:" build/javac.log || true
grep -q "error" build/javac.log && { echo BUILD FAILED; exit 1; }
cp -r build/classes/* build/jar/ && cp -r res/* build/jar/
printf 'Manifest-Version: 1.0\nImplementation-Title: deadmeridian\nImplementation-Version: 1.0.1\n' > build/MANIFEST.MF
rm -f build/deadmeridian-1.0.1.jar
jar --create --file build/deadmeridian-1.0.1.jar --manifest build/MANIFEST.MF -C build/jar . 2>&1 | grep -v "^Picked up" || true
ls -l build/deadmeridian-1.0.1.jar
