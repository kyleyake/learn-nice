#!/bin/sh
# Puts the finished Blender models (427 MB, branch miniature-models) into workshop/. Run once per computer.
set -e
cd "$(dirname "$0")"
git fetch --depth 1 origin miniature-models
git archive FETCH_HEAD | tar -x -C workshop
echo "Models are in place. Try: cd workshop/verdi && mkdir -p mini && sh go1.sh rivoli_close .1"
