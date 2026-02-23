"""Extract text from test docs and write side-by-side .txt outputs.

Usage:
    .venv/bin/python scripts/extract_test_docs_text.py data/test_docs/lease/lease-scan.pdf --ocr
"""

from __future__ import annotations

import argparse
import asyncio
import os
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract text from documents into .txt files")
    parser.add_argument("paths", nargs="+", help="Files or directories to process")
    parser.add_argument(
        "--ocr",
        action="store_true",
        help="Enable OCR fallback (requires pytesseract + pdf2image + tesseract binary)",
    )
    return parser.parse_args()


def iter_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_file():
            files.append(path)
            continue
        if path.is_dir():
            files.extend(p for p in path.rglob("*") if p.is_file())
            continue
        raise FileNotFoundError(f"Path not found: {raw_path}")
    return files


async def extract_file(processor, file_path: Path) -> Path:
    output_path = file_path.with_suffix(file_path.suffix + ".txt")

    try:
        extracted_text = await processor.extract_text(str(file_path))
        output_path.write_text(extracted_text, encoding="utf-8")
        print(f"✅ Extracted: {file_path} -> {output_path}")
        return output_path
    except Exception as exc:
        output_path.write_text(
            "OCR/text extraction failed.\n"
            f"Source: {file_path}\n"
            f"Error: {exc}\n",
            encoding="utf-8",
        )
        print(f"⚠️  Failed extraction (wrote diagnostic): {output_path}")
        return output_path


async def main() -> None:
    args = parse_args()

    if args.ocr:
        os.environ["OCR_ENABLED"] = "true"

    from lease_sherpa.services.document_processor import DocumentProcessor

    processor = DocumentProcessor()
    files = iter_files(args.paths)

    supported = [p for p in files if p.suffix.lower() in processor.supported_extensions]
    if not supported:
        raise ValueError("No supported files found in provided paths")

    for file_path in supported:
        await extract_file(processor, file_path)


if __name__ == "__main__":
    asyncio.run(main())
