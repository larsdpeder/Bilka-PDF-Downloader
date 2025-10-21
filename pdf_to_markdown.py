#!/usr/bin/env python3
"""
PDF to Markdown Converter for Bilka Flyers
Converts downloaded PDF files to Markdown format using pdfplumber.
"""

import argparse
import sys
from pathlib import Path
import pdfplumber
import re


class PDFToMarkdown:
    """Converts PDF files to Markdown format."""

    def __init__(self, output_dir="markdown"):
        """
        Initialize the converter.

        Args:
            output_dir: Directory to save markdown files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def clean_text(self, text):
        """
        Clean and normalize text from PDF.

        Args:
            text: Raw text from PDF

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)

        # Remove weird characters
        text = text.replace("\x00", "")

        # Normalize line breaks
        text = text.strip()

        return text

    def extract_page_text(self, page):
        """
        Extract text from a PDF page with structure.

        Args:
            page: pdfplumber page object

        Returns:
            Formatted markdown text for the page
        """
        text_content = []

        # Try to extract text with layout
        text = page.extract_text(layout=True)
        if text:
            text_content.append(self.clean_text(text))

        # Try to extract tables
        tables = page.extract_tables()
        if tables:
            for table in tables:
                if table:
                    text_content.append("\n### Table\n")
                    text_content.append(self.format_table_as_markdown(table))

        return "\n\n".join(text_content)

    def format_table_as_markdown(self, table):
        """
        Convert a table to Markdown format.

        Args:
            table: List of lists representing table rows

        Returns:
            Markdown formatted table
        """
        if not table or not table[0]:
            return ""

        markdown_lines = []

        # Add header row
        header = table[0]
        header_cleaned = [str(cell or "").strip() for cell in header]
        markdown_lines.append("| " + " | ".join(header_cleaned) + " |")

        # Add separator
        markdown_lines.append("| " + " | ".join(["---"] * len(header)) + " |")

        # Add data rows
        for row in table[1:]:
            row_cleaned = [str(cell or "").strip() for cell in row]
            markdown_lines.append("| " + " | ".join(row_cleaned) + " |")

        return "\n".join(markdown_lines)

    def convert_pdf(self, pdf_path, output_path=None):
        """
        Convert a PDF file to Markdown.

        Args:
            pdf_path: Path to PDF file
            output_path: Optional custom output path

        Returns:
            Path to generated markdown file or None if failed
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            print(f"❌ PDF file not found: {pdf_path}")
            return None

        if not output_path:
            output_path = self.output_dir / f"{pdf_path.stem}.md"
        else:
            output_path = Path(output_path)

        print(f"📄 Converting: {pdf_path}")
        print(f"📝 Output: {output_path}")

        try:
            markdown_content = []

            # Add title
            markdown_content.append(f"# {pdf_path.stem}\n")
            markdown_content.append(f"*Converted from PDF: {pdf_path.name}*\n\n---\n\n")

            with pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                print(f"📖 Total pages: {total_pages}")

                for i, page in enumerate(pdf.pages, 1):
                    print(f"  Processing page {i}/{total_pages}...", end="\r")

                    # Add page header
                    markdown_content.append(f"## Page {i}\n")

                    # Extract and add page content
                    page_text = self.extract_page_text(page)
                    if page_text:
                        markdown_content.append(page_text)
                    else:
                        markdown_content.append("*No text content on this page*")

                    markdown_content.append("\n\n---\n\n")

                print(f"  Processed {total_pages} pages" + " " * 20)

            # Write to file
            full_markdown = "\n".join(markdown_content)

            with open(output_path, "w", encoding="utf-8") as f:
                f.write(full_markdown)

            file_size = output_path.stat().st_size / 1024  # KB
            print(f"✅ Markdown created: {output_path} ({file_size:.2f} KB)")

            return output_path

        except Exception as e:
            print(f"❌ Error converting PDF: {e}")
            import traceback

            traceback.print_exc()
            return None

    def convert_directory(self, input_dir, pattern="*.pdf"):
        """
        Convert all PDFs in a directory to Markdown.

        Args:
            input_dir: Directory containing PDF files
            pattern: Glob pattern for PDF files

        Returns:
            List of successfully converted files
        """
        input_dir = Path(input_dir)

        if not input_dir.exists():
            print(f"❌ Directory not found: {input_dir}")
            return []

        pdf_files = list(input_dir.glob(pattern))

        if not pdf_files:
            print(f"❌ No PDF files found in: {input_dir}")
            return []

        print(f"\n📚 Found {len(pdf_files)} PDF file(s)")
        print("=" * 60)

        converted = []
        for pdf_file in pdf_files:
            result = self.convert_pdf(pdf_file)
            if result:
                converted.append(result)
            print()

        print("=" * 60)
        print(f"✅ Successfully converted {len(converted)}/{len(pdf_files)} files")

        return converted


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Convert Bilka PDF flyers to Markdown",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert a single PDF
  python pdf_to_markdown.py downloads/bilka_uge_43_2025.pdf

  # Convert all PDFs in a directory
  python pdf_to_markdown.py downloads/

  # Specify custom output directory
  python pdf_to_markdown.py downloads/ --output my_markdown/

  # Convert specific PDF with custom output
  python pdf_to_markdown.py file.pdf --output custom.md
        """,
    )

    parser.add_argument(
        "input", help="PDF file or directory containing PDF files to convert"
    )

    parser.add_argument(
        "--output", "-o", help="Output file or directory for markdown files"
    )

    parser.add_argument(
        "--pattern",
        default="*.pdf",
        help="Glob pattern for PDF files when input is a directory (default: *.pdf)",
    )

    args = parser.parse_args()

    input_path = Path(args.input)

    if not input_path.exists():
        print(f"❌ Path not found: {input_path}")
        sys.exit(1)

    # Determine output directory
    if args.output:
        output_dir = Path(args.output)
        if input_path.is_file() and not args.output.endswith(".md"):
            # If output doesn't end with .md, treat it as directory
            output_dir = Path(args.output)
            converter = PDFToMarkdown(output_dir=output_dir)
        elif input_path.is_file():
            # Single file with specific output
            converter = PDFToMarkdown()
            converter.convert_pdf(input_path, args.output)
            sys.exit(0)
        else:
            converter = PDFToMarkdown(output_dir=args.output)
    else:
        converter = PDFToMarkdown()

    print(f"\n{'=' * 60}")
    print(f"PDF to Markdown Converter")
    print(f"{'=' * 60}\n")

    if input_path.is_file():
        # Convert single file
        result = converter.convert_pdf(input_path)
        sys.exit(0 if result else 1)
    else:
        # Convert directory
        results = converter.convert_directory(input_path, args.pattern)
        sys.exit(0 if results else 1)


if __name__ == "__main__":
    main()
