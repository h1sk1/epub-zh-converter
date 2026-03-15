# EPUB Chinese Script Converter

A small Python CLI that converts Chinese text inside an EPUB between Traditional and Simplified while keeping the result as a valid EPUB.

It is designed as a clean, reusable Python project:

- uses `OpenCC` for text conversion
- uses Python's standard `zipfile` module for EPUB handling
- preserves EPUB structure and keeps `mimetype` as the first uncompressed entry
- updates EPUB language metadata for both directions

## Features

- Converts text content in `.xhtml`, `.html`, `.xml`, `.opf`, `.ncx`, `.txt`, and `.css`
- Preserves non-text assets such as images and other binary files
- Outputs a new `.epub` file instead of modifying the original
- Supports both directions: Traditional → Simplified and Simplified → Traditional
- Exposes both `python -m` and console-script entrypoints

## Requirements

- Python 3.10+
- `opencc-python-reimplemented`

## Quick Start

Install dependencies:

```bash
.venv/bin/pip install -r requirements.txt
```

Or install the project itself in editable mode:

```bash
.venv/bin/pip install -e .
```

In offline or restricted-network environments, use:

```bash
.venv/bin/pip install --no-build-isolation -e .
```

Convert Traditional Chinese EPUB to Simplified Chinese:

```bash
.venv/bin/python -m epub_zh_converter books/your-book.epub
```

This creates:

```text
books/your-book.simplified.epub
```

Convert Simplified Chinese EPUB back to Traditional Chinese:

```bash
.venv/bin/python -m epub_zh_converter books/your-book.simplified.epub --direction s2t
```

## Usage

```bash
.venv/bin/python -m epub_zh_converter INPUT.epub [-o OUTPUT.epub] [--direction {t2s,s2t}] [--config OPENCC_CONFIG]
```

If installed with `pip install -e .`, you can also run:

```bash
epub-zh-convert INPUT.epub --direction t2s
```

Arguments:

- `INPUT.epub`: source EPUB file
- `-o, --output`: optional output EPUB path
- `--direction`: `t2s` for Traditional → Simplified, `s2t` for Simplified → Traditional
- `--config`: optional OpenCC config override, such as `t2s`, `s2t`, `s2tw`, or `s2hk`

Default output filenames:

- `t2s` → `book.simplified.epub`
- `s2t` → `book.traditional.epub`

## Example

This repo was used to convert:

- `books/月下小景.epub` → `books/月下小景.simplified.epub`
- `books/月下小景.simplified.epub` → `books/月下小景.simplified.traditional.epub`

## Project Structure

```text
.
├── epub_zh_converter/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py         # command-line interface
│   └── converter.py   # EPUB conversion logic
├── main.py            # lightweight convenience entrypoint
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Notes

- This tool focuses on textual conversion, not typography or full regional phrasing refinement.
- Some books may contain rare characters or embedded scanned pages that cannot be converted automatically.
- If an EPUB contains non-UTF-8 text files, those files are left unchanged.
- `s2t` converts to generic Traditional Chinese; use `--config s2tw` or `--config s2hk` if you want a more specific target.

## GitHub Suggestions

Suggested repo name:

- `epub-zh-converter`

Suggested description:

- `Convert Chinese EPUB files between Traditional and Simplified with OpenCC.`
