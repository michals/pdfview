#!/bin/sh

curl http://spiewnik.andrzej.odyniec.info/SpiewnikNeokatechumenalnyAlpha.pdf -o SpiewnikNeokatechumenalnyAlpha.pdf

INPUT="SpiewnikNeokatechumenalnyAlpha.pdf"

rm -rf out
mkdir out
pdfcpu bookmarks export "$INPUT" out/bookmarks.json
pdfinfo -dests "$INPUT" \
  | sed -nE 's/^[[:space:]]*([0-9]+).*XYZ[[:space:]]+([0-9]+)[[:space:]]+([0-9]+).*"([^"]+)".*/\4\t\1\t\2\t\3/p' \
  | jq -R -s '
      split("\n")[:-1] 
      | map(split("\t")) 
      | map({ (.[0]) : { page:(.[1]|tonumber), x:(.[2]|tonumber), y:(.[3]|tonumber) } }) 
      | add
    ' > out/dests.json

jq '
  to_entries
  | map(
      select(.key | startswith("page."))
      | { (.value.page | tostring) : (.key | sub("page\\.";"")) }
    )
  | add
' out/dests.json > out/pages.json

jq -r 'values[]' out/pages.json | while read PAGE_NAME; do
  printf "$PAGE_NAME "
  pdf2svg "$INPUT" "out/${PAGE_NAME}.svg" "${PAGE_NAME}"
done
echo
cp index.html out/

# pdfcpu split SpiewnikNeokatechumenalnyAlpha.pdf out


