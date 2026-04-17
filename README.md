# PST Email Archive Processor

A Python-based tool for extracting, analyzing, and exporting emails and attachments from Outlook PST (Personal Storage Table) files. This project provides utilities for batch processing email archives, diagnosing attachment metadata, and organizing exported emails by year.

## Overview

This tool helps you:
- **Extract emails** from PST files with full metadata preservation
- **Process attachments** with smart filename extraction and metadata analysis
- **Diagnose PST structure** to understand email and attachment organization
- **Export emails** organized by year for easy archival and retrieval
- **Validate attachment quality** including PDF integrity checks
- **Inspect PST records** and entries for debugging and forensic analysis

## Project Structure

```
.
├── scrypt.py                          # Main email export script with attachment handling
├── diagnose_attachments.py            # Diagnostic tool for attachment metadata analysis
├── inspect_attachment.py              # Single attachment inspector for debugging
├── inspect_entries.py                 # PST entries inspector
├── inspect_recordsets.py              # PST recordsets inspector
├── test_single_email_attachments.py   # Unit test for attachment extraction
├── test_filename_extraction.py        # Test suite for filename extraction logic
├── test_pdf_quality.py                # PDF validation and quality tests
├── debug_attachment_entries.py        # Debug script for attachment entry analysis
├── personal.pst                       # Outlook PST archive (excluded from repo)
├── output_emails/                     # Exported emails organized by year (excluded from repo)
└── README.md                          # This file
```

## Features

### Email Extraction
- Batch extracts all emails from PST files
- Preserves email metadata (subject, sender, date, etc.)
- Organizes emails into year-based directories for easy navigation

### Attachment Processing
- Extracts all attachments from emails
- Intelligent filename extraction with fallback methods
- MIME type detection and validation
- Metadata analysis from PST entry records

### Diagnostic Tools
- `inspect_attachment.py` - Inspect individual attachment properties
- `diagnose_attachments.py` - Scan emails for attachment statistics and issues
- `inspect_entries.py` - Debug PST entry records
- `inspect_recordsets.py` - Analyze PST recordsets structure

### Validation & Testing
- `test_pdf_quality.py` - Validate PDF file integrity
- `test_filename_extraction.py` - Test filename extraction logic
- `test_single_email_attachments.py` - Test attachment extraction process

## Installation

### Requirements
- Python 3.6+
- macOS/Linux/Windows

### Dependencies

This project uses the following Python packages:
- **pypff** - PST file parsing library (libpff wrapper)
- **reportlab** - PDF generation for email exports
- **beautifulsoup4** - HTML parsing for email body processing

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd shoba
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On macOS/Linux
   # or
   .venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install pypff reportlab beautifulsoup4
   ```

   > **Note:** If `pypff` installation fails, you may need to install libpff development headers:
   > - **macOS:** `brew install libpff`
   > - **Ubuntu/Debian:** `sudo apt-get install libpff-dev`
   > - **Fedora/RHEL:** `sudo dnf install libpff-devel`

## Usage

### Export All Emails and Attachments
Run the main export script:
```bash
python scrypt.py
```

This will:
- Read `personal.pst`
- Extract all emails and attachments
- Create folder structure in `output_emails/` organized by year
- Generate PDF versions of emails
- Save statistics in log files

### Diagnose Attachments in PST
Analyze the first 20 emails for attachment issues:
```bash
python diagnose_attachments.py
```

Output includes:
- Email count with attachments
- Attachment statistics
- Filename extraction details
- Error diagnostics

### Inspect a Single Attachment
Debug attachment properties:
```bash
python inspect_attachment.py
```

Shows:
- All attachment object properties
- Available filename methods
- MIME type information

### Inspect PST Entries
Analyze PST entry structure:
```bash
python inspect_entries.py
```

### Inspect Recordsets
Examine PST recordsets:
```bash
python inspect_recordsets.py
```

### Run Tests
Execute test suites:
```bash
# Test filename extraction
python test_filename_extraction.py

# Test email attachment extraction
python test_single_email_attachments.py

# Test PDF validation
python test_pdf_quality.py
```

## Excluded Files & Directories

The following files and directories are excluded from the repository (see `.gitignore`):

| Item | Reason |
|------|--------|
| `personal.pst` | Large Outlook archive file; sensitive personal email data |
| `output_emails/` | Generated export directory; can be recreated by running the script |
| `.venv/` | Python virtual environment; recreated with `pip install` |
| `*.log` | Debug and diagnostic log files |
| `*.tmp`, `*.bak`, `*.swp` | Temporary editor files |
| `__pycache__/`, `*.pyc` | Python bytecode cache |
| `.DS_Store`, `Thumbs.db` | OS-specific metadata files |

## Configuration

### Email Metadata Fields Extracted
- Subject
- Sender/From
- Recipients (To, Cc, Bcc)
- Date/Time
- Body (HTML and plain text)
- Attachments

### Attachment Filename Resolution
The script attempts filename extraction in this order:
1. `long_filename` attribute (modern PST format)
2. `filename` attribute
3. `name` attribute
4. Display name from entry records
5. Fallback: Generated filename with timestamp

### Year-Based Organization
Emails are organized by extraction year:
```
output_emails/
├── 2016/
├── 2017/
├── 2018/
├── 2019/
├── 2020/
├── 2021/
├── 2022/
├── 2023/
├── 2024/
├── 2025/
└── 2026/
```

## PST Entry Type Reference

Common entry type codes used in attachment metadata:
- **12289 (0x3001)** - Filename
- **14083 (0x36D3)** - File extension  
- **14087 (0x36D7)** - Display name / Long filename
- **14094 (0x36DE)** - MIME type

## Troubleshooting

### `ModuleNotFoundError: No module named 'pypff'`
Install libpff development headers (see Installation section above).

### Attachment Filename Issues
Run `inspect_attachment.py` or `diagnose_attachments.py` to debug filename extraction methods.

### Memory Issues with Large PST Files
The script processes emails sequentially to minimize memory usage. For very large files, modify `scrypt.py` to process in batches.

### PDF Generation Errors
Verify that email HTML content is valid before PDF conversion. Check `test_pdf_quality.py` results.

## Development

### Project Structure for Contributors
- **Main scripts** - End-user utilities (scrypt.py)
- **Diagnostic tools** - Debug and inspection utilities (inspect_*.py, diagnose_*.py)
- **Test files** - Unit tests and validation (test_*.py)

### Adding New Features
1. Create feature branch
2. Add changes to appropriate category (main script, diagnostic, or test)
3. Test with `test_*.py` scripts
4. Update this README with usage information

## License

This project is licensed under the **Personal Use License**.

### Terms

- **Personal Use**: You are free to use this project for personal, non-commercial purposes
- **Modification**: You may modify the code for your own use
- **Distribution**: You may not distribute or redistribute this code without explicit permission
- **No Warranty**: This software is provided "as-is" without warranty of any kind

For commercial use or other licensing arrangements, please contact the author.

## Author

Anshu Srinivas, Student at Global academy of Technology 

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Note:** This project contains tools for personal email archive management. Always ensure you have proper backups of your PST files before processing.
