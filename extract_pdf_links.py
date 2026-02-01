import fitz  # PyMuPDF
import json
import sys

if len(sys.argv) < 2:
    print("Usage: python extract_pdf_links.py input.pdf [output.json]")
    sys.exit(1)

pdf_path = sys.argv[1]
out_path = sys.argv[2] if len(sys.argv) > 2 else None

doc = fitz.open(pdf_path)
links_map = {}
PRECISION = 10000

for page_num, page in enumerate(doc, start=1):
    page_links = []
    page_width = page.rect.width
    page_height = page.rect.height
    
    # Avoid div by zero if something weird happens
    if page_width == 0 or page_height == 0:
        continue

    for link in page.get_links():
        if link.get("uri"):
            continue  # skip external URLs

        rect = list(link.get("from", ()))
        dest_raw = link.get("dest")
        dest_val = None

        # Direct "GoTo" link with page index
        if "page" in link and link["page"] is not None:
             # 1-based page index for consistency with dest_index logic
            dest_val = link["page"] + 1 
        
        # Handle dest field:
        elif isinstance(dest_raw, list) and len(dest_raw) >= 4:
            # Format: [page_index, x, y, zoom]
            dest_val = dest_raw[0] + 1
        elif isinstance(dest_raw, str):
            # Named destination
            dest_val = dest_raw

        if dest_val is not None:
            # Skip self-links (pointing to the same page)
            if dest_val == page_num:
                continue
            if isinstance(dest_val, str) and dest_val == f"page.{page_num}":
                continue

            # Calculate relative coords
            x0, y0, x1, y1 = rect
            
            # Clamp coords to page bounds just in case
            x0 = max(0, min(x0, page_width))
            y0 = max(0, min(y0, page_height))
            x1 = max(0, min(x1, page_width))
            y1 = max(0, min(y1, page_height))

            # Multiply by PRECISION and cast to int to strip "0." and reduce size
            rel_x = int((x0 / page_width) * PRECISION)
            rel_y = int((y0 / page_height) * PRECISION)
            rel_w = int(((x1 - x0) / page_width) * PRECISION)
            rel_h = int(((y1 - y0) / page_height) * PRECISION)

            # [x, y, w, h, dest]
            page_links.append([rel_x, rel_y, rel_w, rel_h, dest_val])

    if page_links:
        links_map[page_num] = page_links

# Create wrapping object
output_data = {
    "precision": PRECISION,
    "links": links_map
}

# Write or print JSON
json_data = json.dumps(output_data, ensure_ascii=False, separators=(',', ':'))
if out_path:
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(json_data)
else:
    print(json_data)


