"""Contact loading and validation from CSV or Excel files."""

import csv
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# CSV column aliases: map various header names to canonical field names
COLUMN_ALIASES: Dict[str, str] = {
    "email": "email",
    "e-mail": "email",
    "邮箱": "email",
    "邮箱地址": "email",
    "email_address": "email",
    "first_name": "first_name",
    "firstname": "first_name",
    "名": "first_name",
    "名字": "first_name",
    "last_name": "last_name",
    "lastname": "last_name",
    "姓": "last_name",
    "姓名": "full_name",
    "name": "full_name",
    "full_name": "full_name",
    "company": "company",
    "公司": "company",
    "role": "role",
    "职位": "role",
    "title": "role",
    "custom_note": "custom_note",
    "备注": "custom_note",
    "note": "custom_note",
}

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass
class Contact:
    """A single contact with all available fields."""
    email: str
    first_name: str = ""
    last_name: str = ""
    full_name: str = ""
    company: str = ""
    role: str = ""
    custom_note: str = ""

    def __post_init__(self):
        # Derive first_name/last_name from full_name if not provided
        if self.full_name and not self.first_name:
            parts = self.full_name.strip().split(None, 1)
            self.first_name = parts[0] if parts else ""
            self.last_name = parts[1] if len(parts) > 1 else ""
        # Derive full_name if not provided
        if not self.full_name and (self.first_name or self.last_name):
            self.full_name = f"{self.first_name} {self.last_name}".strip()

    def to_dict(self) -> Dict[str, str]:
        return {
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "company": self.company,
            "role": self.role,
            "custom_note": self.custom_note,
        }


@dataclass
class ValidationResult:
    """Result of contact validation."""
    contacts: List[Contact] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    duplicates: List[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return len(self.contacts) > 0 and len(self.errors) == 0


def _normalize_headers(headers: List[str]) -> List[str]:
    """Map raw CSV headers to canonical field names."""
    normalized = []
    for h in headers:
        key = h.strip().lower().replace(" ", "_")
        normalized.append(COLUMN_ALIASES.get(key, key))
    return normalized


def load_contacts_csv(filepath: str) -> ValidationResult:
    """Load and validate contacts from a CSV file.

    Returns a ValidationResult with parsed contacts, errors, and warnings.
    """
    result = ValidationResult()

    if not os.path.exists(filepath):
        result.errors.append(f"File not found: {filepath}")
        return result

    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            result.errors.append("CSV file is empty or has no headers")
            return result

        headers = _normalize_headers(list(reader.fieldnames))
        rows = list(reader)

    if not rows:
        result.errors.append("CSV file has headers but no data rows")
        return result

    # Re-map rows using normalized headers
    seen_emails: Dict[str, int] = {}
    for row_idx, row in enumerate(rows, start=2):  # row 2 = first data row
        raw_values = list(row.values())
        mapped = {}
        for i, val in enumerate(raw_values):
            if i < len(headers):
                mapped[headers[i]] = (val or "").strip()

        email = mapped.get("email", "")

        # Skip completely empty rows
        if not email and not mapped.get("full_name") and not mapped.get("first_name"):
            continue

        # Validate email
        if not email:
            result.errors.append(f"Row {row_idx}: missing email address")
            continue
        if not EMAIL_REGEX.match(email):
            result.errors.append(f"Row {row_idx}: invalid email format '{email}'")
            continue

        # Check duplicates
        email_lower = email.lower()
        if email_lower in seen_emails:
            result.duplicates.append(
                f"Row {row_idx}: duplicate email '{email}' (first seen at row {seen_emails[email_lower]})"
            )
            continue
        seen_emails[email_lower] = row_idx

        contact = Contact(
            email=email,
            first_name=mapped.get("first_name", ""),
            last_name=mapped.get("last_name", ""),
            full_name=mapped.get("full_name", ""),
            company=mapped.get("company", ""),
            role=mapped.get("role", ""),
            custom_note=mapped.get("custom_note", ""),
        )
        result.contacts.append(contact)

    if result.duplicates:
        result.warnings.append(f"{len(result.duplicates)} duplicate email(s) skipped")

    return result


def load_contacts_xlsx(filepath: str) -> ValidationResult:
    """Load and validate contacts from an Excel (.xlsx) file.

    Maps Chinese column names to canonical fields.
    """
    result = ValidationResult()

    if not os.path.exists(filepath):
        result.errors.append(f"File not found: {filepath}")
        return result

    try:
        import pandas as pd
    except ImportError:
        result.errors.append("pandas is required for Excel files. Install with: pip install pandas openpyxl")
        return result

    try:
        df = pd.read_excel(filepath)
    except Exception as e:
        result.errors.append(f"Failed to read Excel file: {e}")
        return result

    headers = _normalize_headers(list(df.columns))
    seen_emails: Dict[str, int] = {}

    for idx, row in df.iterrows():
        row_idx = idx + 2  # approximate row number
        mapped = {}
        for i, val in enumerate(row.values):
            if i < len(headers):
                mapped[headers[i]] = str(val).strip() if pd.notna(val) else ""

        email = mapped.get("email", "")

        if not email and not mapped.get("full_name") and not mapped.get("first_name"):
            continue

        if not email:
            result.errors.append(f"Row {row_idx}: missing email address")
            continue
        if not EMAIL_REGEX.match(email):
            result.errors.append(f"Row {row_idx}: invalid email format '{email}'")
            continue

        email_lower = email.lower()
        if email_lower in seen_emails:
            result.duplicates.append(
                f"Row {row_idx}: duplicate email '{email}' (first seen at row {seen_emails[email_lower]})"
            )
            continue
        seen_emails[email_lower] = row_idx

        contact = Contact(
            email=email,
            first_name=mapped.get("first_name", ""),
            last_name=mapped.get("last_name", ""),
            full_name=mapped.get("full_name", ""),
            company=mapped.get("company", ""),
            role=mapped.get("role", ""),
            custom_note=mapped.get("custom_note", ""),
        )
        result.contacts.append(contact)

    if result.duplicates:
        result.warnings.append(f"{len(result.duplicates)} duplicate email(s) skipped")

    return result


def load_contacts(filepath: str) -> ValidationResult:
    """Auto-detect file format and load contacts."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext in (".xlsx", ".xls"):
        return load_contacts_xlsx(filepath)
    return load_contacts_csv(filepath)


def preview_contacts(contacts: List[Contact], max_rows: int = 5) -> str:
    """Generate a text preview of parsed contacts."""
    if not contacts:
        return "(no contacts)"
    lines = [f"{'Email':<30} {'Name':<20} {'Company':<15} {'Role':<15}"]
    lines.append("-" * 80)
    for c in contacts[:max_rows]:
        lines.append(f"{c.email:<30} {c.full_name:<20} {c.company:<15} {c.role:<15}")
    if len(contacts) > max_rows:
        lines.append(f"... and {len(contacts) - max_rows} more")
    return "\n".join(lines)
