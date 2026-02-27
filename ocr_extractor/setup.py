"""
OCR Extractor - A standalone OCR package for text extraction from scanned PDFs

This package provides a flexible, extensible OCR system with support for multiple
strategies including Tesseract and DeepSeek Vision.
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="ocr-extractor",
    version="1.0.0",
    author="Your Name",
    description="Standalone OCR package for text extraction from scanned PDFs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/ocr-extractor",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Office/Business :: Office Suites",
        "Topic :: Multimedia :: Graphics :: Capture :: Scanners",
    ],
    python_requires=">=3.11",
    install_requires=[
        "pytesseract>=0.3.10",
        "pymupdf>=1.24.0",
        "pillow>=12.1.0",
        "requests>=2.31.0",
        "rich>=14.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "ruff>=0.1.0",
            "mypy>=0.991",
        ],
    },
)
