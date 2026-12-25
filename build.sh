#!/bin/bash
# usage: build.sh test|live  -> site/index.html + site/version.json
set -e
cd "$(dirname "$0")"; mkdir -p site
V=$(date +%Y%m%d%H%M%S)
cp work.html site/index.html
sed -i "s|const BUILD=\"[0-9]*\"|const BUILD=\"$V\"|" site/index.html
if [ "$1" = live ]; then
  sed -i 's|^const SHOW_GRBRON=true;|const SHOW_GRBRON=false;|; s|^const SHOW_DEKOLONIE=true;|const SHOW_DEKOLONIE=false;|; s|^const SHOW_BORD=true;|const SHOW_BORD=false;|; s|^const SHOW_HINTS=true;|const SHOW_HINTS=false;|' site/index.html
fi
python3 exmeta.py
echo "{\"v\": \"$V\"}" > site/version.json
echo built $1 $V
