#!/bin/sh
# Puts the finished Blender models (427 MB, branch miniature-models) into workshop/. Run once per computer.
set -e
cd "$(dirname "$0")"
git fetch --depth 1 origin miniature-models
# from the top folder: inside a subfolder, git archive only packs that subfolder
git -C "$(git rev-parse --show-toplevel)" archive FETCH_HEAD blend lab verdi | tar -x -C workshop
[ -s workshop/verdi/st/rivoli/ground.blend ] || { echo "The models did not unpack."; exit 1; }
echo "Models are in place. Try: cd workshop/verdi && mkdir -p mini && sh go1.sh rivoli_close .1"
