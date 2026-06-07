"""Logging and audit trail for email workflow runs."""

import csv
import os
from datetime import datetime
from typing import Dict, List, Optional

# Log CSV columns
LOG_COLUMNS = [
    "timestamp",
    "email",
    "subject",
    "mode",
    "status",
    "error_message",
    "template_file",
]


def create_log_entry(
    email: str,
    subject: str,
    mode: str,
    status: str,
    error_message: str = "",
    template_file: str = "",
) -> Dict[str, str]:
    """Create a single log entry dict."""
    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "email": email,
        "subject": subject,
        "mode": mode,
        "status": status,
        "error_message": error_message,
        "template_file": template_file,
    }


class WorkflowLogger:
    """Append-friendly workflow logger that writes to send_log.csv."""

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = output_dir
        self.entries: List[Dict[str, str]] = []
        os.makedirs(output_dir, exist_ok=True)

    def log(self, entry: Dict[str, str]):
        """Add a log entry."""
        self.entries.append(entry)

    def log_rendered(self, email: str, subject: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "dry-run", "rendered", template_file=template_file))

    def log_draft_created(self, email: str, subject: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "draft", "draft_created", template_file=template_file))

    def log_draft_failed(self, email: str, subject: str, error: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "draft", "failed", error_message=error, template_file=template_file))

    def log_sent(self, email: str, subject: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "send", "sent", template_file=template_file))

    def log_send_failed(self, email: str, subject: str, error: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "send", "failed", error_message=error, template_file=template_file))

    def log_skipped(self, email: str, subject: str, reason: str, template_file: str = ""):
        self.log(create_log_entry(email, subject, "dry-run", "skipped", error_message=reason, template_file=template_file))

    def save(self, filename: str = "send_log.csv") -> str:
        """Save all log entries to CSV. Appends if file exists."""
        filepath = os.path.join(self.output_dir, filename)
        file_exists = os.path.exists(filepath) and os.path.getsize(filepath) > 0

        with open(filepath, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_COLUMNS)
            if not file_exists:
                writer.writeheader()
            writer.writerows(self.entries)

        return filepath

    def summary(self) -> Dict[str, int]:
        """Generate a summary of log entries."""
        counts: Dict[str, int] = {}
        for entry in self.entries:
            status = entry.get("status", "unknown")
            counts[status] = counts.get(status, 0) + 1
        return counts

    def print_summary(self, total_contacts: int):
        """Print a formatted summary to stdout."""
        counts = self.summary()
        print("\n" + "=" * 50)
        print("Workflow Summary")
        print("=" * 50)
        print(f"Total contacts:     {total_contacts}")
        print(f"Rendered:           {counts.get('rendered', 0)}")
        print(f"Drafts created:     {counts.get('draft_created', 0)}")
        print(f"Sent:               {counts.get('sent', 0)}")
        print(f"Skipped:            {counts.get('skipped', 0)}")
        print(f"Failed:             {counts.get('failed', 0)}")
        print("=" * 50)
