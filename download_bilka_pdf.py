#!/usr/bin/env python3
"""
Simple Bilka PDF Downloader
Downloads weekly PDF flyers from Bilka's website.
Automatically handles week numbers and years.
"""

import re
import sys
import os
from datetime import datetime
from pathlib import Path


def convert_pdf_to_markdown(pdf_path, output_dir="markdown"):
    """
    Convert PDF to Markdown using pdfplumber.

    Args:
        pdf_path: Path to PDF file
        output_dir: Directory to save markdown files

    Returns:
        Path to markdown file or None if failed
    """
    try:
        import pdfplumber
    except ImportError:
        print("⚠️  pdfplumber not installed. Install with: pip install pdfplumber")
        return None

    pdf_path = Path(pdf_path)
    output_path = Path(output_dir) / f"{pdf_path.stem}.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"\n📝 Converting PDF to Markdown...")
    print(f"   Input:  {pdf_path}")
    print(f"   Output: {output_path}")

    try:
        markdown_content = []
        markdown_content.append(f"# {pdf_path.stem}\n")
        markdown_content.append(f"*Converted from PDF: {pdf_path.name}*\n\n---\n\n")

        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            print(f"   Pages: {total_pages}")

            for i, page in enumerate(pdf.pages, 1):
                print(f"   Processing page {i}/{total_pages}...", end="\r")

                markdown_content.append(f"## Page {i}\n")

                # Extract text with layout
                text = page.extract_text(layout=True)
                if text:
                    # Clean text
                    text = re.sub(r"\s+", " ", text).strip()
                    markdown_content.append(text)
                else:
                    markdown_content.append("*No text content on this page*")

                # Extract tables
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        if table and table[0]:
                            markdown_content.append("\n\n### Table\n")
                            # Format as markdown table
                            header = [str(cell or "").strip() for cell in table[0]]
                            markdown_content.append("| " + " | ".join(header) + " |")
                            markdown_content.append(
                                "| " + " | ".join(["---"] * len(header)) + " |"
                            )
                            for row in table[1:]:
                                row_cleaned = [str(cell or "").strip() for cell in row]
                                markdown_content.append(
                                    "| " + " | ".join(row_cleaned) + " |"
                                )

                markdown_content.append("\n\n---\n\n")

            print(f"   Processed {total_pages} pages" + " " * 20)

        # Write to file
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(markdown_content))

        file_size = output_path.stat().st_size / 1024  # KB
        print(f"✅ Markdown created: {output_path} ({file_size:.2f} KB)")
        return output_path

    except Exception as e:
        print(f"❌ Error converting to markdown: {e}")
        return None


def get_current_week_year():
    """Get current ISO week number and year."""
    now = datetime.now()
    iso_calendar = now.isocalendar()
    return iso_calendar[1], iso_calendar[0]  # week, year


def download_with_playwright(year, week, output_dir="downloads"):
    """Download PDF using Playwright (handles JavaScript)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ Playwright not installed. Install with:")
        print("   pip install playwright")
        print("   playwright install chromium")
        return False

    url = f"https://avis.bilka.dk/bilka/aviser/bilka-{year}/uge-{week}-food/?page=1"
    print(f"📄 Fetching: {url}")

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        )
        page = context.new_page()

        try:
            # Load the page
            page.goto(url, wait_until="networkidle", timeout=30000)

            # Wait longer for JavaScript to fully render (up to 10 seconds)
            print("⏳ Waiting for page to fully load...")
            download_btn = None
            for attempt in range(10):
                page.wait_for_timeout(1000)
                download_btn = page.query_selector('[aria-label="Download PDF file"]')
                if download_btn:
                    print(f"✅ Download button found after {attempt + 1} second(s)")
                    break

            if not download_btn:
                print("❌ Could not find download button (waited 10 seconds)")
                screenshot = output_path / f"debug_{week}_{year}.png"
                page.screenshot(path=str(screenshot))
                print(f"📸 Debug screenshot saved: {screenshot}")
                browser.close()
                return False

            print("✅ Found download button")

            # Set up download handler and click the button
            filename = f"bilka_uge_{week}_{year}.pdf"
            filepath = output_path / filename

            with page.expect_download() as download_info:
                download_btn.click()

            download = download_info.value
            print(f"📥 Downloading: {download.suggested_filename}")

            # Save the file
            download.save_as(str(filepath))

            # Verify it's a PDF
            if filepath.exists():
                size_mb = filepath.stat().st_size / (1024 * 1024)

                # Check PDF signature
                with open(filepath, "rb") as f:
                    first_bytes = f.read(4)
                    if first_bytes != b"%PDF":
                        print("⚠️  Warning: File may not be a valid PDF")

                print(f"✅ Downloaded: {filepath} ({size_mb:.2f} MB)")
                browser.close()
                return str(filepath)
            else:
                print("❌ Download failed: File not saved")
                browser.close()
                return False

        except Exception as e:
            print(f"❌ Error: {e}")
            try:
                screenshot = output_path / f"error_{week}_{year}.png"
                page.screenshot(path=str(screenshot))
                print(f"📸 Error screenshot: {screenshot}")
            except:
                pass
            browser.close()
            return False


def download_with_requests(year, week, output_dir="downloads"):
    """Download PDF using requests (basic, no JavaScript)."""
    try:
        import requests
        from bs4 import BeautifulSoup
    except ImportError:
        print("❌ Required libraries not installed. Install with:")
        print("   pip install requests beautifulsoup4")
        return False

    url = f"https://avis.bilka.dk/bilka/aviser/bilka-{year}/uge-{week}-food/?page=1"
    print(f"📄 Fetching: {url}")

    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        }
    )

    try:
        # Fetch page
        response = session.get(url, timeout=15)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Look for PDF links
        pdf_url = None

        # Check direct links
        for link in soup.find_all("a", href=True):
            href = link["href"]
            if ".pdf" in href.lower():
                pdf_url = (
                    href if href.startswith("http") else f"https://avis.bilka.dk{href}"
                )
                break

        # Check data attributes
        if not pdf_url:
            for attr in ["data-url", "data-pdf-url", "data-download-url"]:
                elements = soup.find_all(attrs={attr: True})
                for elem in elements:
                    url_val = elem.get(attr)
                    if url_val and ".pdf" in url_val.lower():
                        pdf_url = (
                            url_val
                            if url_val.startswith("http")
                            else f"https://avis.bilka.dk{url_val}"
                        )
                        break
                if pdf_url:
                    break

        # Search in scripts
        if not pdf_url:
            for script in soup.find_all("script"):
                if script.string:
                    matches = re.findall(
                        r'https://[^"\']*\.pdf[^"\']*', script.string, re.I
                    )
                    if matches:
                        pdf_url = matches[0]
                        break

        if not pdf_url:
            print("❌ Could not find PDF link (page may require JavaScript)")
            print("💡 Try installing Playwright for better results:")
            print("   pip install playwright")
            print("   playwright install chromium")
            return False

        print(f"✅ Found PDF: {pdf_url}")

        # Download PDF
        pdf_response = session.get(pdf_url, stream=True, timeout=30)
        pdf_response.raise_for_status()

        # Save file
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        filename = f"bilka_uge_{week}_{year}.pdf"
        filepath = output_path / filename

        with open(filepath, "wb") as f:
            for chunk in pdf_response.iter_content(chunk_size=8192):
                f.write(chunk)

        size_mb = filepath.stat().st_size / (1024 * 1024)
        print(f"✅ Downloaded: {filepath} ({size_mb:.2f} MB)")
        return str(filepath)

    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Download Bilka weekly PDF flyers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download current week
  python download_bilka_pdf.py

  # Download specific week
  python download_bilka_pdf.py --week 43 --year 2025

  # Use basic method (no JavaScript)
  python download_bilka_pdf.py --basic

  # Custom output directory
  python download_bilka_pdf.py --output my_pdfs/
        """,
    )

    parser.add_argument(
        "--week", type=int, help="Week number (1-53, default: current week)"
    )
    parser.add_argument("--year", type=int, help="Year (default: current year)")
    parser.add_argument(
        "--output", default="downloads", help="Output directory (default: downloads)"
    )
    parser.add_argument(
        "--basic",
        action="store_true",
        help="Use basic method without JavaScript support",
    )

    parser.add_argument(
        "--to-markdown",
        action="store_true",
        help="Convert downloaded PDF to Markdown format",
    )

    parser.add_argument(
        "--markdown-dir",
        default="markdown",
        help="Output directory for markdown files (default: markdown)",
    )

    args = parser.parse_args()

    # Get week and year
    week = args.week
    year = args.year

    if not week or not year:
        current_week, current_year = get_current_week_year()
        week = week or current_week
        year = year or current_year

    print(f"\n{'=' * 60}")
    print(f"📅 Bilka PDF Downloader - Week {week}, Year {year}")
    print(f"{'=' * 60}\n")

    # Try to download
    pdf_path = None
    if args.basic:
        pdf_path = download_with_requests(year, week, args.output)
    else:
        # Try Playwright first (best option)
        try:
            from playwright.sync_api import sync_playwright

            pdf_path = download_with_playwright(year, week, args.output)
        except ImportError:
            print("ℹ️  Playwright not available, trying basic method...")
            pdf_path = download_with_requests(year, week, args.output)

    print(f"\n{'=' * 60}")
    if pdf_path:
        print("✅ Download completed successfully!")

        # Convert to markdown if requested
        if args.to_markdown:
            markdown_path = convert_pdf_to_markdown(pdf_path, args.markdown_dir)
            if markdown_path:
                print(f"✅ PDF converted to Markdown!")
            else:
                print(f"⚠️  PDF download succeeded but markdown conversion failed")
    else:
        print("❌ Download failed")
        print("\n💡 Tips:")
        print("   - Check if the week number exists for that year")
        print("   - Install Playwright for better JavaScript support:")
        print("     pip install playwright && playwright install chromium")
        print("   - Check debug screenshots in output directory")
    print(f"{'=' * 60}\n")

    sys.exit(0 if pdf_path else 1)


if __name__ == "__main__":
    main()
