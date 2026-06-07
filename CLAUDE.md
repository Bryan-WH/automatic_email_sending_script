# Email Workflow Automation Toolkit

## Project positioning

A lightweight, safe, human-in-the-loop Email Workflow Automation Toolkit.

It helps users:
- Load contacts from CSV or Excel
- Render personalized emails from Markdown templates
- Preview generated emails (dry-run)
- Create drafts or send with explicit confirmation
- Log results for review

## Safety rules

- Default behavior: dry-run. Never silently send emails.
- Direct sending requires `--send` AND `--confirm` flags.
- Do not add scraping, tracking pixels, spam bypass, or bulk cold email optimization.
- Do not commit real credentials, real contacts, or real email content.
- Use sample data only.

## Architecture

- `email_toolkit/` — core Python package (contacts, templates, renderer, mailer, logger, config)
- `scripts/run_email_workflow.py` — CLI entry point with argparse
- `examples/` — sample contacts, templates, rendered previews, logs
- `tests/` — pytest tests
- `docs/` — workflow and safety documentation
- Legacy scripts at root are backward-compatible wrappers

## Sending mechanism

Uses Playwright browser automation to send via Outlook Web (not SMTP).
The mailer opens a authenticated browser session (state.json) and fills the Outlook Web compose form.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Dry-run (default, no emails sent)
python scripts/run_email_workflow.py --contacts examples/contacts_sample.csv --template examples/template_sample.md --dry-run

# Confirmed send
python scripts/run_email_workflow.py --contacts contacts.csv --template template.md --send --confirm

# Run tests
python -m pytest -v
```

## Rules

- Keep the project small and script-friendly.
- Avoid unnecessary dependencies.
- Add type hints where safe.
- Keep configuration in `.env.example` and sample config files.
- Keep inputs and outputs easy to inspect.
- Update README when behavior changes.
