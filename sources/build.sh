#!/bin/sh
# Builds everything in one go:  sh sources/build.sh
# Needs the packages in requirements.txt on the PATH (see the README).
set -e
cd "$(dirname "$0")"
export SOURCE_DATE_EPOCH=1794009600  # pinned, so the same sources always give the same bytes

python3 generate.py          # glyphs/*.py -> Monostain-*.ufo, favicon.svg, documentation/chars.txt
rm -rf ../fonts
gftools builder config.yaml  # Monostain-*.ufo -> fonts/ttf, fonts/otf, fonts/webfonts
rm -f build.ninja .ninja_log
python3 bundle.py            # fonts + license -> out/Monostain.zip, for the release
