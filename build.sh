#!/bin/sh
# Rebuild the website into public/ from the data in source/.
set -e
cd "$(dirname "$0")"
python3 -I source/scripts/build.py source/data/mcqs4.json source/data/notes4.json source/assets . source/data/past.json source/data/books.json source/data/english.json
