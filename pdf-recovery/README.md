# Secure Document Recovery

A modular Python CLI that attempts to recover access to a **password-protected
PDF you own or are authorized to access**, by trying candidate passwords built
from a fixed prefix and a calendar date.

This is **Phase 1**: a single, clean recovery pattern with a structure designed
to be extended in later phases.

## Password Pattern

Phase 1 supports one pattern:

```
PREFIX + DDMMYY
```

For each valid calendar date in the requested year range, the tool builds a
candidate by concatenating the prefix with the date encoded as `DDMMYY`
(day, month, two-digit year). Only real calendar dates are tried — impossible
dates such as 30 February are skipped automatically.

## Installation

Requires **Python 3.11+**.

```bash
cd pdf-recovery
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py <pdf> --prefix <PREFIX> [--start-year YYYY] [--end-year YYYY]
```

| Argument        | Required | Default | Description                                  |
| --------------- | -------- | ------- | -------------------------------------------- |
| `pdf`           | yes      | —       | Path to the password-protected PDF.          |
| `--prefix`      | yes      | —       | Static string prepended to each `DDMMYY`.    |
| `--start-year`  | no       | 1980    | First year of the search range (inclusive).  |
| `--end-year`    | no       | 1990    | Last year of the search range (inclusive).   |

The tool exits immediately when a password works.

### Exit Codes

| Code | Meaning                          |
| ---- | -------------------------------- |
| 0    | Password found                   |
| 1    | No candidate matched             |
| 2    | File not found / invalid PDF     |
| 3    | Invalid command-line arguments   |
| 130  | Interrupted (Ctrl+C)             |

## Examples

Recover using a phone-digit prefix across 1980–1990:

```bash
python main.py sample.pdf --prefix 89990 --start-year 1980 --end-year 1990
```

Use the default year range:

```bash
python main.py sample.pdf --prefix 89990
```

## Project Structure

```text
pdf-recovery/
├── main.py                 # Entry point; wiring and exception handling
├── config.py               # Defaults and logging configuration
├── password_generator.py   # Lazy (password, date) candidate generator
├── recovery.py             # PDFRecoveryEngine: attempts + progress
├── cli.py                  # argparse parsing and input validation
├── utils.py                # Date/elapsed formatting, Timer
├── requirements.txt
├── README.md
└── tests/                  # Unit tests
```

## Running Tests

```bash
pip install pytest
pytest
```

## Limitations

- Supports only the `PREFIX + DDMMYY` pattern in this phase.
- Tries candidates sequentially in a single process (no parallelism).
- Speed is bound by `pikepdf`'s decryption attempt per candidate; large year
  ranges can take time.
- Only PDF documents are supported.

## Legal Notice

This tool is intended **solely** for recovering passwords for documents that you
own or are explicitly authorized to access. Using it against files you do not
own or lack authorization to access may be illegal. You are responsible for
ensuring your use complies with all applicable laws and agreements. The authors
accept no liability for misuse.
