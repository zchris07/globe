#!/bin/sh
# rebuilds ../../d from the data here, using only photos that are downloaded and reviewed
set -e
cd "$(dirname "$0")"
[ -d st ] || tar xJf cache.tar.xz
rm -rf full
python3 finalize.py --have
python3 sprites.py
python3 pack.py
