#!/bin/bash
cd "$(dirname "$0")/src"
while IFS=$'\t' read -r n id; do [ -s "$n" ] || curl -sL -o "$n" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" & done < files.tsv; wait; echo DONE
