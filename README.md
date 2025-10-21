# Bilka PDF Downloader

A simple Python tool to automatically download weekly PDF flyers from Bilka's website and optionally convert them to Markdown format.

## ✨ Features

- 🔄 **Auto-detect current week** - Automatically downloads the latest flyer
- 📅 **Custom week/year** - Download any specific week
- 📝 **PDF to Markdown** - Convert PDFs to text format for analysis
- 🎯 **Batch downloads** - Download multiple weeks at once
- ⚡ **Smart retry** - Handles slow-loading pages (up to 10 seconds)
- 🐛 **Debug mode** - Screenshots on failure for troubleshooting

## 🚀 Quick Start

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install browser
playwright install chromium
```

### Usage

```bash
# Download current week
python download_bilka_pdf.py

# Download and convert to Markdown
python download_bilka_pdf.py --to-markdown

# Download specific week
python download_bilka_pdf.py --week 43 --year 2025
```

## 📖 Commands

### Download Script

```bash
# Basic usage
python download_bilka_pdf.py

# With options
python download_bilka_pdf.py --week 43 --year 2025 --to-markdown

# Custom directories
python download_bilka_pdf.py --output pdfs/ --markdown-dir md/
```

**Options:**
- `--week N` - Week number (1-53, default: current week)
- `--year YYYY` - Year (default: current year)
- `--output DIR` - PDF output directory (default: `downloads/`)
- `--to-markdown` - Convert PDF to markdown
- `--markdown-dir DIR` - Markdown output directory (default: `markdown/`)

### PDF to Markdown Converter

```bash
# Convert single PDF
python pdf_to_markdown.py file.pdf

# Convert all PDFs in directory
python pdf_to_markdown.py downloads/

# Custom output
python pdf_to_markdown.py file.pdf --output custom.md
```

## 📦 What's Included

- **`download_bilka_pdf.py`** - Main download script with auto-detection
- **`pdf_to_markdown.py`** - Standalone PDF to Markdown converter
- **`requirements.txt`** - Python dependencies
- **`.gitignore`** - Git ignore rules

## 📅 Week Availability

Bilka keeps approximately **18 weeks** (~4-5 months) of PDFs online.

- ✅ **Available:** Weeks 26-43 of 2025 (as of October 2025)
- ❌ **Unavailable:** Older weeks and previous years

The script handles missing weeks gracefully with clear error messages.

## 🔧 How It Works

1. Builds URL: `https://avis.bilka.dk/bilka/aviser/bilka-{YEAR}/uge-{WEEK}-food/`
2. Opens page with Playwright (headless browser)
3. Waits for JavaScript to load (up to 10 seconds)
4. Finds download button via `aria-label="Download PDF file"`
5. Downloads PDF from Cloudflare CDN
6. Optionally converts to Markdown using pdfplumber

## 📊 Output

### PDF Files
- **Location:** `downloads/bilka_uge_{WEEK}_{YEAR}.pdf`
- **Size:** 16-74 MB per file

### Markdown Files
- **Location:** `markdown/bilka_uge_{WEEK}_{YEAR}.md`
- **Size:** 40-95 KB per file
- **Format:** 
  - Page headers (`## Page N`)
  - Text content (layout preserved)
  - Tables (Markdown format)

## 💡 Examples

### Batch Download

```bash
# Download multiple weeks (Linux/Mac)
for week in 35 36 37 38 39 40; do
  python download_bilka_pdf.py --week $week --year 2025 --to-markdown
done

# Windows PowerShell
35..40 | ForEach-Object { python download_bilka_pdf.py --week $_ --year 2025 --to-markdown }
```

### Automation (Cron)

```bash
# Download every Monday at 9 AM
0 9 * * 1 cd /path/to/project && python download_bilka_pdf.py --to-markdown
```

## 🐛 Troubleshooting

### "Playwright not installed"
```bash
pip install playwright
playwright install chromium
```

### "Could not find download button"
1. Check if the week exists for that year
2. The script waits up to 10 seconds - be patient
3. Check debug screenshots in output directory
4. Try a different week number

### Download fails
- Week may not be available on website
- Check internet connection
- Bilka only keeps ~18 weeks online

### Markdown conversion is slow
- Normal for large PDFs (40-60 pages)
- Takes about 1-2 seconds per page

## 🔒 Requirements

- Python 3.9 or higher
- Internet connection
- ~200 MB disk space (Chromium browser)
- Storage for PDFs (up to 74 MB each)

## 📝 Dependencies

```
playwright>=1.40.0    # Browser automation
pdfplumber>=0.11.0    # PDF to text extraction
requests>=2.31.0      # HTTP requests
beautifulsoup4>=4.12.0 # HTML parsing
lxml>=4.9.0           # XML parser
```

## ⚠️ Notes

- **For personal use only** - Respect Bilka's terms of service
- **No aggressive scraping** - Built-in delays prevent server overload
- **Time-limited URLs** - Cloudflare URLs expire after some time
- **Week format** - Uses ISO 8601 (week 1 contains first Thursday)

## 🎯 Use Cases

- **Shopping planning** - Get weekly flyers automatically
- **Price tracking** - Compare prices over time
- **LLM processing** - Feed markdown to language models
- **Data analysis** - Extract product information
- **Recipe planning** - Search for specific products

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📧 Support

If you encounter issues:
1. Check if the week exists on Bilka's website
2. Look at debug screenshots in output directory
3. Verify your Python and package versions
4. Try with a different week number

## 🎉 Success Rate

- ✅ Tested with 16+ weeks
- ✅ 100% success rate for available weeks
- ✅ Handles JavaScript-heavy pages
- ✅ Works with Cloudflare signed URLs

---

**Made for easier grocery shopping planning** 🛒

*Last updated: October 2025*