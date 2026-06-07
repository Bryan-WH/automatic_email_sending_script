# Email Workflow Automation Toolkit

A lightweight, human-in-the-loop email automation tool for rendering, previewing, drafting, and safely sending personalized emails from contact data and templates.

## Why this project exists

Repetitive email workflows often involve copying contact data, manually editing templates, and losing track of what was sent. This toolkit automates the mechanical parts while keeping the human in control: you preview every email before it goes out, and sending requires explicit confirmation.

## What it does

- Load contacts from CSV or Excel
- Render personalized emails from Markdown templates
- Validate required template variables against contact fields
- Preview generated emails before any action
- Create drafts or send with explicit confirmation
- Generate send logs for review and audit

## Safety-first design

This tool is built around the principle that **no email should be sent without the user's explicit intent**:

| Feature | Behavior |
|---|---|
| Default mode | Dry-run: render and preview only, no network calls |
| Sending | Requires both `--send` AND `--confirm` flags |
| Without `--confirm` | Script refuses to send and exits with clear error |
| No scraping | Does not collect or scrape email addresses |
| No tracking | No tracking pixels, no open-rate tracking |
| No spam features | No bulk cold email, no spam bypass logic |

## Quick start

```bash
# Install dependencies
pip install -r requirements.txt
playwright install chromium

# Dry-run with sample data (no emails sent)
python scripts/run_email_workflow.py \
  --contacts examples/contacts_sample.csv \
  --template examples/template_sample.md \
  --dry-run

# Confirmed send (requires real contacts and browser session)
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --send --confirm
```

## Input format

### contacts.csv

```csv
email,first_name,last_name,company,role,custom_note
alice@example.com,Alice,Wang,Acme Corp,Engineering Manager,Looking forward to our sync.
```

Required: `email`. Optional: `first_name`, `last_name`, `company`, `role`, `custom_note`, `full_name`.
Chinese headers are also supported (`邮箱地址`, `姓名`, `公司`, etc.).

### Template (Markdown or text)

```markdown
Subject: Follow-up on {{company}} workflow automation

Hi {{first_name}},

I wanted to follow up on our discussion about {{company}}.

{{custom_note}}

Best regards,
Your Name
```

The `Subject:` line is extracted automatically. Variables use `{{variable_name}}` syntax matching CSV column names.

## Output

- **Rendered previews**: saved to `outputs/rendered_previews/` as text files
- **Send log**: `outputs/send_log.csv` with columns: timestamp, email, subject, mode, status, error_message, template_file

### Rendered email preview

Each contact gets a personalized email preview saved as a text file:

![Rendered email preview](docs/assets/rendered-preview.png)

### Send log (CSV)

Every workflow run appends to `send_log.csv` for audit and review:

![Send log](docs/assets/send-log.png)

![Send log detail](docs/assets/send-log-part1.png)

![Send log continued](docs/assets/send-log-part2.png)

## Project structure

```
Email-Workflow-Automation-Toolkit/
├── email_toolkit/
│   ├── __init__.py
│   ├── contacts.py          # Contact loading and validation (CSV + Excel)
│   ├── templates.py         # Template parsing and variable extraction
│   ├── renderer.py          # Email rendering engine
│   ├── mailer.py            # Sending backends (Playwright + SMTP)
│   ├── logger.py            # Workflow logging and audit trail
│   └── config.py            # Configuration loading
├── scripts/
│   └── run_email_workflow.py  # CLI entry point
├── examples/
│   ├── contacts_sample.csv    # Sample contacts (fake data)
│   └── template_sample.md     # Sample email template
├── tests/
│   ├── test_contacts.py       # Contact validation tests
│   ├── test_renderer.py       # Template rendering tests
│   └── test_dry_run.py        # Safety and logging tests
├── docs/
│   ├── workflow.md            # End-to-end workflow documentation
│   └── safety.md              # Safety design and responsible use
├── CLAUDE.md
├── .env.example
├── requirements.txt
└── .gitignore
```

## CLI reference

```bash
# Dry-run (default)
python scripts/run_email_workflow.py --contacts FILE --template FILE [--dry-run]

# Confirmed send via Playwright (Outlook Web)
python scripts/run_email_workflow.py --contacts FILE --template FILE --send --confirm

# Confirmed send via SMTP
python scripts/run_email_workflow.py --contacts FILE --template FILE --send --confirm --smtp

# Options
#   --output-dir DIR        Output directory (default: outputs)
#   --attachments-dir DIR   Attachments directory (default: attachments)
#   --delay-seconds N       Delay between emails (default: 2)
#   --headless              Run browser in headless mode
```

## Roadmap

- Richer template library with conditional blocks
- Gmail/Outlook draft integration via API
- Streamlit preview UI
- Scheduled follow-up reminders
- CRM contact export integration
- Validation dashboard for contact data quality

## Responsible use

This tool is designed for legitimate business communication with known contacts. It is **not** a cold email tool, a spam automation system, or a growth hacking platform. Review emails before sending. Comply with your organization's email policies and applicable anti-spam regulations.

## AI PM portfolio note

This project demonstrates workflow automation with human-in-the-loop design, operational logging, safety constraints, and lightweight internal tooling. It reflects practical product thinking: default to safety, make destructive actions explicit, and keep tools inspectable.

## License

MIT
