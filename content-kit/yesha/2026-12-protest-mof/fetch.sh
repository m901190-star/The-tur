#!/bin/bash
# download all files listed in src/files.tsv (name, drive id, size) from the shared Drive folder
cd "$(dirname "$0")/src"
while IFS=$'\t' read -r name id size; do
  [ -f "$name" ] && [ "$(stat -c%s "$name")" = "$size" ] && continue
  for i in 1 2 3; do curl -sL -o "$name" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && [ "$(stat -c%s "$name")" = "$size" ] && break; sleep 3; done
  echo "$name $(stat -c%s "$name")"
done < <(sort -t$'\t' -k1,1 files.tsv | awk -F'\t' '$1~/HEIC/' ; awk -F'\t' '$1~/MOV/' files.tsv)
echo DONE
