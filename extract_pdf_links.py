import fitz  # PyMuPDF
import json
import sys

if len(sys.argv) < 2:
    print("Usage: python extract_pdf_links.py input.pdf [output.json]")
    sys.exit(1)

pdf_path = sys.argv[1]
out_path = sys.argv[2] if len(sys.argv) > 2 else None

doc = fitz.open(pdf_path)
links = []

for page_num, page in enumerate(doc, start=1):
    for link in page.get_links():
        if link.get("uri"):
            continue  # skip external URLs

        rect = list(link.get("from", ()))
        dest_raw = link.get("dest")  # can be str or list
        dest_page = None
        dest_label = None
        dest_coords = None

        # Direct "GoTo" link with page index
        if "page" in link and link["page"] is not None:
            dest_page = link["page"] + 1  # convert 0-based -> 1-based
            dest_label = doc[link["page"]].get_label()

        # Handle dest field:
        if isinstance(dest_raw, list) and len(dest_raw) >= 4:
            # Format: [page_index, x, y, zoom]
            dest_page = dest_raw[0] + 1
            dest_coords = {"x": dest_raw[1], "y": dest_raw[2], "zoom": dest_raw[3]}
        elif isinstance(dest_raw, str):
            # Named destination
            dest_label = dest_raw

        links.append({
            "page": page_num,
            "page_width": page.rect.width,
            "page_height": page.rect.height,
            "rect": rect,
            "dest_index": dest_page,
            "dest_label": dest_label,
#            "dest_coords": dest_coords,
#            "dest_raw": dest_raw,
        })

# Write or print JSON
json_data = json.dumps(links, ensure_ascii=False, separators=(',', ':'))
if out_path:
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json_data)
else:
    print(json_data)


