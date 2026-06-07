#!/usr/bin/env python3
"""Email Workflow Automation - CLI entry point.

Usage:
    # Dry-run (default): render and preview, no emails sent
    python scripts/run_email_workflow.py --contacts examples/contacts_sample.csv --template examples/template_sample.md --dry-run

    # Confirmed send via Playwright (Outlook Web)
    python scripts/run_email_workflow.py --contacts contacts.csv --template template.md --send --confirm

    # Confirmed send via SMTP
    python scripts/run_email_workflow.py --contacts contacts.csv --template template.md --send --confirm --smtp
"""

import argparse
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from email_toolkit.contacts import load_contacts, preview_contacts
from email_toolkit.logger import WorkflowLogger
from email_toolkit.mailer import send_via_playwright, send_via_smtp
from email_toolkit.renderer import render_all, preview_rendered
from email_toolkit.templates import load_template, validate_template_variables


def parse_args():
    parser = argparse.ArgumentParser(
        description="Email Workflow Automation Toolkit - render, preview, draft, and send personalized emails."
    )
    parser.add_argument("--contacts", required=True, help="Path to contacts CSV or Excel file")
    parser.add_argument("--template", required=True, help="Path to email template (Markdown or text)")
    parser.add_argument("--output-dir", default="outputs", help="Output directory (default: outputs)")
    parser.add_argument("--attachments-dir", default="attachments", help="Attachments directory (default: attachments)")
    parser.add_argument("--delay-seconds", type=float, default=2.0, help="Delay between emails when sending (default: 2)")

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--dry-run", action="store_true", default=True, help="Dry-run mode: render and preview only (default)")
    mode_group.add_argument("--create-drafts", action="store_true", help="Create drafts (not yet implemented)")
    mode_group.add_argument("--send", action="store_true", help="Send emails (requires --confirm)")

    parser.add_argument("--confirm", action="store_true", help="Confirm sending (required with --send)")
    parser.add_argument("--smtp", action="store_true", help="Use SMTP instead of Playwright for sending")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode (Playwright)")
    return parser.parse_args()


def main():
    args = parse_args()

    # Safety check: --send requires --confirm
    if args.send and not args.confirm:
        print("ERROR: Sending requires explicit confirmation.")
        print("Add --confirm flag to proceed with sending.")
        print("Example: python scripts/run_email_workflow.py --contacts contacts.csv --template template.md --send --confirm")
        sys.exit(1)

    # Determine mode
    if args.send:
        mode = "send"
    elif args.create_drafts:
        mode = "draft"
    else:
        mode = "dry-run"

    print(f"Mode: {mode}")
    print(f"Contacts: {args.contacts}")
    print(f"Template: {args.template}")
    print()

    # Load contacts
    print("Loading contacts...")
    result = load_contacts(args.contacts)
    if result.errors:
        for err in result.errors:
            print(f"  ERROR: {err}")
        if not result.contacts:
            print("No valid contacts found. Aborting.")
            sys.exit(1)
    if result.warnings:
        for warn in result.warnings:
            print(f"  WARNING: {warn}")
    if result.duplicates:
        for dup in result.duplicates:
            print(f"  DUPLICATE: {dup}")

    print(f"Loaded {len(result.contacts)} valid contact(s)")
    print(preview_contacts(result.contacts))
    print()

    # Load template
    print("Loading template...")
    template = load_template(args.template)
    print(f"  Subject: {template.subject}")
    print(f"  Body preview: {template.body[:100]}...")
    print(f"  Variables: {sorted(template.variables)}")
    print()

    # Validate template variables against contact fields
    if result.contacts:
        sample_fields = set(result.contacts[0].to_dict().keys())
        missing = validate_template_variables(template, sample_fields)
        if missing:
            print(f"  WARNING: Template uses variables not in contact data: {missing}")
            print()

    # Render emails
    print("Rendering emails...")
    rendered = render_all(template, result.contacts, args.attachments_dir)
    print(f"Rendered {len(rendered)} email(s)")
    print()

    # Show preview for first few
    for i, email in enumerate(rendered[:3]):
        print(f"--- Preview {i + 1} ---")
        print(preview_rendered(email))
        print()
    if len(rendered) > 3:
        print(f"... and {len(rendered) - 3} more emails")
        print()

    # Initialize logger
    logger = WorkflowLogger(output_dir=args.output_dir)

    if mode == "dry-run":
        print("DRY-RUN: No emails will be sent.")
        for email in rendered:
            if email.missing_fields:
                logger.log_skipped(email.to_email, email.subject, f"missing fields: {email.missing_fields}", args.template)
            else:
                logger.log_rendered(email.to_email, email.subject, args.template)

    elif mode == "draft":
        print("Draft mode: not yet implemented for Playwright-based sending.")
        print("This will be added when Gmail/Outlook API draft support is available.")
        print("See docs/workflow.md for roadmap.")
        for email in rendered:
            logger.log_draft_failed(email.to_email, email.subject, "draft mode not yet implemented", args.template)

    elif mode == "send":
        print("SEND MODE: Emails will be sent!")
        print(f"Sending {len(rendered)} email(s) with {args.delay_seconds}s delay...")
        print()

        for i, email in enumerate(rendered):
            print(f"Sending {i + 1}/{len(rendered)}: {email.to_email}...")

            if args.smtp:
                from email_toolkit.config import get_config
                host = get_config("SMTP_HOST", "smtp.example.com")
                port = int(get_config("SMTP_PORT", "587"))
                username = get_config("SMTP_USERNAME", "")
                password = get_config("SMTP_PASSWORD", "")
                sender = get_config("SENDER_EMAIL", "")
                sender_name = get_config("SENDER_NAME", "")
                ok, msg = send_via_smtp(email, host, port, username, password, sender, sender_name)
            else:
                ok, msg = send_via_playwright(email, delay_seconds=args.delay_seconds, headless=args.headless)

            if ok:
                print(f"  OK: {msg}")
                logger.log_sent(email.to_email, email.subject, args.template)
            else:
                print(f"  FAILED: {msg}")
                logger.log_send_failed(email.to_email, email.subject, msg, args.template)

    # Save log and print summary
    log_path = logger.save()
    logger.print_summary(len(rendered))
    print(f"\nLog saved to: {log_path}")

    # Save rendered previews
    preview_dir = os.path.join(args.output_dir, "rendered_previews")
    os.makedirs(preview_dir, exist_ok=True)
    for i, email in enumerate(rendered):
        safe_name = email.to_email.replace("@", "_at_").replace(".", "_")
        preview_path = os.path.join(preview_dir, f"{safe_name}.txt")
        with open(preview_path, "w", encoding="utf-8") as f:
            f.write(preview_rendered(email))
    print(f"Rendered previews saved to: {preview_dir}/")


if __name__ == "__main__":
    main()
