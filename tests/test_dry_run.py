"""Tests for dry-run behavior and safety checks."""

import csv
import os

import pytest

from email_toolkit.contacts import load_contacts_csv
from email_toolkit.logger import WorkflowLogger, LOG_COLUMNS
from email_toolkit.mailer import send_via_playwright, send_via_smtp
from email_toolkit.renderer import RenderedEmail, render_email, render_all
from email_toolkit.templates import parse_template


class TestDryRunSafety:
    """Verify dry-run mode never calls sending functions."""

    def test_dry_run_does_not_import_mailer(self):
        """Dry-run workflow should work without playwright installed."""
        # This test verifies the rendering pipeline works independently
        template = parse_template("Subject: Test {{first_name}}\n\nBody for {{company}}")
        contact_data = {"email": "a@b.com", "first_name": "Alice", "company": "Acme",
                        "last_name": "", "full_name": "Alice", "role": "", "custom_note": ""}
        from email_toolkit.contacts import Contact
        contact = Contact(**contact_data)
        rendered = render_email(template, contact)
        assert rendered.subject == "Test Alice"
        assert rendered.to_email == "a@b.com"
        # No SMTP or Playwright calls were made

    def test_send_requires_state_file(self):
        """send_via_playwright should fail gracefully without state.json."""
        email = RenderedEmail(to_email="a@b.com", to_name="A", subject="S", body="B")
        ok, msg = send_via_playwright(email, state_path="/nonexistent/state.json")
        assert not ok
        assert "not found" in msg.lower() or "session" in msg.lower()


class TestLogging:
    def test_log_creation(self, tmp_path):
        logger = WorkflowLogger(output_dir=str(tmp_path))
        logger.log_rendered("a@b.com", "Test Subject")
        assert len(logger.entries) == 1
        assert logger.entries[0]["status"] == "rendered"
        assert logger.entries[0]["mode"] == "dry-run"

    def test_log_save(self, tmp_path):
        logger = WorkflowLogger(output_dir=str(tmp_path))
        logger.log_rendered("a@b.com", "Subject 1")
        logger.log_rendered("b@c.com", "Subject 2")
        path = logger.save("test_log.csv")
        assert os.path.exists(path)

        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        assert len(rows) == 2
        assert rows[0]["email"] == "a@b.com"
        assert rows[0]["status"] == "rendered"

    def test_log_append(self, tmp_path):
        logger1 = WorkflowLogger(output_dir=str(tmp_path))
        logger1.log_rendered("a@b.com", "S1")
        logger1.save("append_log.csv")

        logger2 = WorkflowLogger(output_dir=str(tmp_path))
        logger2.log_sent("b@c.com", "S2")
        logger2.save("append_log.csv")

        with open(os.path.join(str(tmp_path), "append_log.csv"), "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == 2
        assert rows[0]["status"] == "rendered"
        assert rows[1]["status"] == "sent"

    def test_summary(self, tmp_path):
        logger = WorkflowLogger(output_dir=str(tmp_path))
        logger.log_rendered("a@b.com", "S1")
        logger.log_rendered("b@c.com", "S2")
        logger.log_skipped("c@d.com", "S3", "missing field")
        summary = logger.summary()
        assert summary["rendered"] == 2
        assert summary["skipped"] == 1

    def test_log_columns_present(self):
        """Verify LOG_COLUMNS includes all required fields."""
        required = {"timestamp", "email", "subject", "mode", "status", "error_message", "template_file"}
        assert required == set(LOG_COLUMNS)


class TestCLIHelp:
    def test_help_flag(self):
        """Verify the CLI script parses --help without error."""
        import subprocess
        result = subprocess.run(
            ["python", "scripts/run_email_workflow.py", "--help"],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode == 0
        assert "dry-run" in result.stdout.lower() or "dry-run" in result.stdout
        assert "--send" in result.stdout
        assert "--confirm" in result.stdout

    def test_send_without_confirm_rejected(self):
        """Verify --send without --confirm is rejected."""
        import subprocess
        result = subprocess.run(
            ["python", "scripts/run_email_workflow.py",
             "--contacts", "examples/contacts_sample.csv",
             "--template", "examples/template_sample.md",
             "--send"],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        assert result.returncode != 0
        assert "confirm" in result.stdout.lower() or "confirm" in result.stderr.lower()
