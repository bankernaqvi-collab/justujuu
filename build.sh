#!/bin/sh
# Rebuild the website into public/ from the data in source/, then run the quality gate (it stops on errors).
set -e
cd "$(dirname "$0")"
python3 -I source/scripts/build.py source/data/mcqs5.json source/data/notes5.json source/assets . source/data/past.json source/data/books.json source/data/english2.json source/data/gat.json source/data/scp.json source/data/lat.json source/data/hat2.json
python3 -I source/scripts/qa_check.py .
