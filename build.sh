#!/bin/sh

if [ -z "$1" ]; then
  echo "Usage: ./build.sh <input-pdf>"
  echo "Example:"
  echo "  curl http://spiewnik.andrzej.odyniec.info/SpiewnikNeokatechumenalnyAlpha.pdf -o input/sp.pdf"
  echo "  ./build.sh input/sp.pdf"
  echo "  python3 -m http.server -d ./out/sp/"
  exit 1
fi

INPUT="$1"
FILENAME=$(basename -- "$INPUT")
BASENAME="${FILENAME%.*}"
OUT_DIR="out/$BASENAME"

# Ensure we have absolute or correct relative path to artifacts from script location if needed.
# Assuming run from project root.

echo "Processing $INPUT..."
echo "Output directory: $OUT_DIR"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

echo "Generating bookmarks..."
pdfcpu bookmarks export "$INPUT" "$OUT_DIR/bookmarks.json"

echo "Extracting destinations..."
pdfinfo -dests "$INPUT" \
  | sed -nE 's/^[[:space:]]*([0-9]+).*XYZ[[:space:]]+([0-9]+)[[:space:]]+([0-9]+).*"([^"]+)".*/\4\t\1\t\2\t\3/p' \
  | jq -R -s -c '
      split("\n")[:-1] 
      | map(split("\t")) 
      | map({ (.[0]) : { page:(.[1]|tonumber), x:(.[2]|tonumber), y:(.[3]|tonumber) } }) 
      | add
    ' > "$OUT_DIR/dests.json"

echo "Generating page map..."
jq -c '
  to_entries
  | map(
      select(.key | startswith("page."))
      | { (.value.page | tostring) : (.key | sub("page\\.";"")) }
    )
  | add
' "$OUT_DIR/dests.json" > "$OUT_DIR/pages.json"

echo "Checking python environment..."
if [ ! -d ".venv" ]; then
    echo "Creating .venv..."
    python3 -m venv .venv
fi

echo "Installing requirements..."
.venv/bin/pip install -r requirements.txt > /dev/null

echo "Extracting links..."
.venv/bin/python extract_pdf_links.py "$INPUT" "$OUT_DIR/links.json"

echo "Converting pages to SVG..."
jq -r 'values[]' "$OUT_DIR/pages.json" | while read PAGE_NAME; do
  printf "$PAGE_NAME "
  pdf2svg "$INPUT" "$OUT_DIR/${PAGE_NAME}.svg" "${PAGE_NAME}"
done
echo

echo "Optimizing SVG files..."
svgo -f "$OUT_DIR"

echo "Copying viewer..."
cp index.html "$OUT_DIR/"

echo "Done. To test:"
echo "python3 -m http.server -d $OUT_DIR"
