"""Tests for contact loading and validation."""

import csv
import os
import tempfile

import pytest

from email_toolkit.contacts import Contact, load_contacts_csv, preview_contacts


def _write_csv(rows, filepath):
    """Helper to write a CSV file from list of dicts."""
    if not rows:
        with open(filepath, "w", newline="") as f:
            f.write("")
        return
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


class TestContactDataclass:
    def test_derive_names_from_full_name(self):
        c = Contact(email="a@b.com", full_name="Alice Wang")
        assert c.first_name == "Alice"
        assert c.last_name == "Wang"

    def test_derive_full_name_from_parts(self):
        c = Contact(email="a@b.com", first_name="Bob", last_name="Chen")
        assert c.full_name == "Bob Chen"

    def test_to_dict(self):
        c = Contact(email="a@b.com", first_name="Test", company="Acme")
        d = c.to_dict()
        assert d["email"] == "a@b.com"
        assert d["first_name"] == "Test"
        assert d["company"] == "Acme"


class TestLoadContactsCSV:
    def test_valid_csv(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        _write_csv([
            {"email": "a@b.com", "first_name": "Alice", "last_name": "W", "company": "Acme", "role": "Eng", "custom_note": "hi"},
            {"email": "c@d.com", "first_name": "Bob", "last_name": "C", "company": "Tech", "role": "PM", "custom_note": "hey"},
        ], filepath)
        result = load_contacts_csv(filepath)
        assert result.valid
        assert len(result.contacts) == 2
        assert result.contacts[0].email == "a@b.com"
        assert result.contacts[0].first_name == "Alice"

    def test_chinese_headers(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            f.write("邮箱地址,姓名\n")
            f.write("alice@example.com,张三\n")
        result = load_contacts_csv(filepath)
        assert result.valid
        assert result.contacts[0].email == "alice@example.com"
        assert result.contacts[0].full_name == "张三"

    def test_missing_email(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        _write_csv([{"email": "", "first_name": "NoEmail"}], filepath)
        result = load_contacts_csv(filepath)
        assert not result.valid
        assert any("missing email" in e.lower() for e in result.errors)

    def test_invalid_email_format(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        _write_csv([{"email": "not-an-email", "first_name": "Bad"}], filepath)
        result = load_contacts_csv(filepath)
        assert any("invalid email" in e.lower() for e in result.errors)

    def test_duplicate_emails(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        _write_csv([
            {"email": "a@b.com", "first_name": "First"},
            {"email": "a@b.com", "first_name": "Duplicate"},
        ], filepath)
        result = load_contacts_csv(filepath)
        assert len(result.contacts) == 1
        assert len(result.duplicates) == 1

    def test_skip_empty_rows(self, tmp_path):
        filepath = str(tmp_path / "contacts.csv")
        _write_csv([
            {"email": "a@b.com", "first_name": "Alice"},
            {"email": "", "first_name": ""},
            {"email": "c@d.com", "first_name": "Bob"},
        ], filepath)
        result = load_contacts_csv(filepath)
        assert len(result.contacts) == 2

    def test_file_not_found(self):
        result = load_contacts_csv("/nonexistent/path.csv")
        assert not result.valid
        assert any("not found" in e.lower() for e in result.errors)

    def test_empty_file(self, tmp_path):
        filepath = str(tmp_path / "empty.csv")
        _write_csv([], filepath)
        result = load_contacts_csv(filepath)
        assert not result.valid


class TestPreviewContacts:
    def test_preview_with_contacts(self):
        contacts = [Contact(email="a@b.com", full_name="Alice")]
        preview = preview_contacts(contacts)
        assert "a@b.com" in preview
        assert "Alice" in preview

    def test_preview_empty(self):
        assert preview_contacts([]) == "(no contacts)"

    def test_preview_max_rows(self):
        contacts = [Contact(email=f"p{i}@x.com", full_name=f"P{i}") for i in range(10)]
        preview = preview_contacts(contacts, max_rows=3)
        assert "and 7 more" in preview
