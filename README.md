# SVG-Based PDF Web Viewer

A lightweight, static web viewer that renders PDF documents as high-fidelity SVG files. This project provides a performant, responsive interface for browsing PDF content in a web browser without relying on heavy client-side PDF rendering libraries (like pdf.js).

## Features

- **Static Generation**: Pre-renders PDF pages into independent SVG files during the build process.
- **High Fidelity**: Leverages SVG to maintain crisp text and vector graphics at any zoom level.
- **Deep Linking**: Supports linking to specific pages or named destinations via URL hashes (e.g., `#page.91`).
- **Responsive Navigation**: Includes a table of contents, next/previous pagination, and keyboard accessibility.
- **Minimalist UI**: Styled with Tailwind CSS for a clean, focus-oriented reading experience.
- **Size Optimized**: Automatically minifies SVGs (`svgo`) and uses a highly compact JSON format for link metadata to ensure fast loading even for large documents.

## How It Works

1. **Build Process** (`build.sh`):
   - Downloads the source PDF.
   - Extracts internal link destinations and page metadata using `pdfinfo` and `pdfcpu`.
   - Generates compact JSON metadata files:
     - `dests.json`: Maps destination names (anchors) to physical page numbers and coordinates.
     - `pages.json`: Maps physical page numbers to logical page labels.
     - `links.json`: Encodes document-wide interactive links using an optimized integer-coordinate format.
   - Converts every page of the PDF into a separate SVG file using `pdf2svg`.
   - Optimizes generated SVGs using `svgo` to significantly reduce file size.
   - Compiles everything into an `out/` directory.

2. **Frontend** (`index.html`):
   - A single-page application (Vanilla JS) that loads the generated JSON metadata.
   - Handles routing via URL hashes to fetch and display the correct SVG file.
   - Manages navigation state and error handling.

## Prerequisites

To build the project, you need the following tools installed on your system:

- **pdfcpu**: For processing PDF bookmarks.
- **poppler** (provides `pdfinfo`): For extracting PDF destination data.
- **pdf2svg**: For converting PDF pages to SVG.
- **svgo**: For optimizing SVG files.
- **jq**: For JSON processing.
- **curl**: For downloading the source file.

## Usage

1. **Clone the repository**:

   ```bash
   git clone <repository-url>
   cd pdfview
   ```

   ```bash
   # Create input directory and download your PDF
   mkdir input
   curl http://spiewnik.andrzej.odyniec.info/SpiewnikNeokatechumenalnyAlpha.pdf -o input/sp.pdf
   ```

2. **Run the build script**:

   ```bash
   ./build.sh input/sp.pdf
   ```

   This script will:
   - Create a dedicated output directory `out/sp/`.
   - Setup a local python virtual environment (`.venv`) and install dependencies.
   - Generate all SVG assets and JSON maps (`dests.json`, `pages.json`, `links.json`).
   - Copy `index.html` to the output folder.

3. **Serve the application**:
   Since the viewer uses `fetch` to load local JSON and SVG files, you must serve the `out/sp/` directory using a local web server.

   ```bash
   # Example using Python 3
   cd out/sp
   python3 -m http.server
   # Open http://localhost:8000 in your browser
   ```

## Customization

To use a different PDF:

1. Edit `build.sh`.
2. Update the `curl` command or the `INPUT` variable to point to your desired PDF file.
3. Run `./build.sh` again.

## License

[MIT](LICENSE)
