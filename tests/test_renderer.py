"""Tests for template rendering."""

import pytest

from email_toolkit.contacts import Contact
from email_toolkit.renderer import render_email, render_all, preview_rendered
from email_toolkit.templates import EmailTemplate, parse_template, validate_template_variables, load_template


class TestParseTemplate:
    def test_subject_extraction(self):
        content = "Subject: Hello {{first_name}}\n\nBody here."
        t = parse_template(content)
        assert t.subject == "Hello {{first_name}}"
        assert t.body == "Body here."
        assert "first_name" in t.variables

    def test_no_subject(self):
        content = "Just a body with {{company}}."
        t = parse_template(content)
        assert t.subject == ""
        assert "company" in t.variables

    def test_multiple_variables(self):
        content = "Subject: {{company}} update\n\nHi {{first_name}}, note: {{custom_note}}"
        t = parse_template(content)
        assert t.variables == {"company", "first_name", "custom_note"}

    def test_case_insensitive_subject(self):
        content = "subject: test\n\nbody"
        t = parse_template(content)
        assert t.subject == "test"


class TestValidateTemplateVariables:
    def test_all_present(self):
        t = parse_template("Subject: Hi {{first_name}}\n\n{{company}}")
        missing = validate_template_variables(t, {"first_name", "company", "email"})
        assert missing == []

    def test_some_missing(self):
        t = parse_template("Subject: Hi {{first_name}}\n\n{{missing_field}}")
        missing = validate_template_variables(t, {"first_name", "email"})
        assert "missing_field" in missing


class TestRenderEmail:
    def test_basic_render(self):
        template = parse_template("Subject: Hi {{first_name}}\n\nWelcome to {{company}}.")
        contact = Contact(email="a@b.com", first_name="Alice", company="Acme")
        rendered = render_email(template, contact)
        assert rendered.subject == "Hi Alice"
        assert "Welcome to Acme" in rendered.body
        assert rendered.to_email == "a@b.com"
        assert rendered.to_name == "Alice"

    def test_missing_fields_flagged(self):
        template = parse_template("Subject: {{first_name}}\n\n{{unknown_var}}")
        contact = Contact(email="a@b.com", first_name="Test")
        rendered = render_email(template, contact)
        assert "unknown_var" in rendered.missing_fields

    def test_body_preserves_unknown_vars(self):
        template = parse_template("Subject: Test\n\nValue: {{unknown_var}}")
        contact = Contact(email="a@b.com", first_name="Test")
        rendered = render_email(template, contact)
        assert "{{unknown_var}}" in rendered.body


class TestRenderAll:
    def test_render_multiple(self):
        template = parse_template("Subject: Hi {{first_name}}\n\nBody")
        contacts = [
            Contact(email="a@b.com", first_name="Alice"),
            Contact(email="c@d.com", first_name="Bob"),
        ]
        results = render_all(template, contacts)
        assert len(results) == 2
        assert results[0].subject == "Hi Alice"
        assert results[1].subject == "Hi Bob"


class TestPreviewRendered:
    def test_preview_format(self):
        from email_toolkit.renderer import RenderedEmail
        email = RenderedEmail(to_email="a@b.com", to_name="Alice", subject="Test", body="Hello")
        text = preview_rendered(email)
        assert "To:      a@b.com" in text
        assert "Subject: Test" in text
        assert "Hello" in text

    def test_preview_with_attachment(self):
        from email_toolkit.renderer import RenderedEmail
        email = RenderedEmail(to_email="a@b.com", to_name="A", subject="S", body="B", attachment_path="/tmp/file.pdf")
        text = preview_rendered(email)
        assert "Attachment" in text
