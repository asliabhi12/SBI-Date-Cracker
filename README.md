# PDF Date Password Recovery

A simple Python utility to recover the password of **your own password-protected PDF** when you know the password format but **are unsure of the exact birth date**.

The script generates passwords in the following format:

```
<PHONE_SUFFIX><DDMMYY>
```

Example:

```
89990010180
89990020180
8999311290
```

where:

* `89990` is the last digits of a phone number (or any known prefix).
* `DDMMYY` is every valid calendar date within a specified date range.

The script skips invalid dates automatically (such as `31/02/1985`).

---

## Features

* Tries only **valid calendar dates**
* Customizable phone number prefix
* Configurable date range
* Progress indicator
* Stops immediately when the correct password is found
* Uses `pikepdf` for PDF authentication

---

## Requirements

* Python 3.8+
* pikepdf

Install dependencies:

```bash
pip install pikepdf
```

---

## Usage

```bash
python pdf_date_crack.py protected.pdf
```

If no file is provided, the script uses:

```text
8743342736531052026.pdf
```

---

## Configuration

### Change the phone number prefix

```python
PREFIX = "89990"
```

For example, if the password begins with the last five digits of a phone number:

```
Phone: xxxxx89990
Password: 89990010180
```

---

### Change the date range

```python
START = date(1980, 1, 1)
END = date(1990, 1, 1)
```

Modify these values if you know the approximate birth year.

Example:

```python
START = date(1975, 1, 1)
END = date(1985, 12, 31)
```

A smaller search range significantly reduces recovery time.

---

## Password Format

The script generates passwords like:

```
PREFIX + DDMMYY
```

Example:

```
89990010180
89990210180
8999150784
```

Where:

```
DD = Day
MM = Month
YY = Last two digits of year
```

---

## Example Output

```text
File: protected.pdf
Format: 89990DDMMYY (1980-01-01 .. 1990-01-01)

Trying 3654 candidate passwords...

...250/3654 tried

[FOUND] Password: 8999150784
(date 1984-07-15)
```

---

## How It Works

1. Generates every valid date in the specified range.
2. Converts each date into `DDMMYY`.
3. Appends the configured prefix.
4. Attempts to open the PDF.
5. Stops when the correct password is found.

---

## Performance

The search speed depends on:

* CPU performance
* PDF encryption type
* Storage speed

Searching a few thousand candidate passwords typically completes within a reasonable amount of time on modern hardware.

---

## Limitations

This utility only works if the password follows the expected pattern:

```
<PREFIX><DDMMYY>
```

If the password format is different, the script will not find it.

---

## Legal Notice

This tool is intended **only for recovering passwords to PDF files that you own or are explicitly authorized to access**. Ensure you have permission before attempting to recover a password. Unauthorized attempts to access protected documents may violate applicable laws or organizational policies.

---

## License

MIT License
