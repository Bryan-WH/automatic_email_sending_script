# Workflow Documentation

## End-to-End Workflow

```
contacts.csv + email_template.md
        ↓
variable validation
        ↓
email rendering
        ↓
dry-run preview
        ↓
draft creation or confirmed sending
        ↓
send_log.csv
```

## 1. Dry-Run Workflow (Default)

Dry-run is the safest way to use this tool. It renders emails and generates previews without sending anything.

```bash
python scripts/run_email_workflow.py \
  --contacts examples/contacts_sample.csv \
  --template examples/template_sample.md \
  --dry-run
```

What happens:
1. Contacts are loaded and validated (email format, missing fields, duplicates)
2. Template variables are extracted and checked against contact fields
3. Emails are rendered with personalized content
4. Previews are displayed in the terminal
5. Preview files are saved to `outputs/rendered_previews/`
6. A log entry with status `rendered` is written to `outputs/send_log.csv`
7. No network connection is made. No emails are sent.

## 2. Draft Workflow

Draft mode creates email drafts in the connected mail client without sending.

```bash
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --create-drafts
```

Status: **Not yet implemented.** This requires Gmail or Outlook API integration for draft creation. Currently documented as roadmap.

When implemented, it will:
1. Render emails as in dry-run
2. Create draft messages via API
3. Log status `draft_created` or `failed`
4. Not send any emails directly

## 3. Confirmed Send Workflow

Direct sending requires two explicit flags: `--send` and `--confirm`.

```bash
# Via Playwright (Outlook Web automation)
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --send --confirm

# Via SMTP
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --send --confirm --smtp
```

What happens:
1. If `--send` is provided without `--confirm`, the script refuses and prints a safety message
2. Contacts are loaded and validated
3. Emails are rendered
4. Each email is sent one by one with configurable delay
5. Results are logged with status `sent` or `failed`
6. A summary is printed at the end

## Input Format

### contacts.csv

```csv
email,first_name,last_name,company,role,custom_note
alice@example.com,Alice,Wang,Acme Corp,Engineering Manager,Looking forward to our sync.
```

Required field: `email`
Optional fields: `first_name`, `last_name`, `company`, `role`, `custom_note`, `full_name`

### Template (Markdown or text)

```markdown
Subject: Follow-up on {{company}} workflow

Hi {{first_name}},

Your custom note: {{custom_note}}

Best regards
```

The `Subject:` line is extracted automatically. Variables use `{{variable_name}}` syntax.

## Output

### Rendered Previews

Saved to `outputs/rendered_previews/` as individual text files.

### Send Log

Saved to `outputs/send_log.csv` with columns:
- `timestamp` - ISO format
- `email` - recipient
- `subject` - rendered subject
- `mode` - dry-run / draft / send
- `status` - rendered / draft_created / sent / skipped / failed
- `error_message` - error details if failed
- `template_file` - source template path

## Failure Handling

- **Invalid contacts**: Skipped with logged errors. Valid contacts continue processing.
- **Missing template variables**: Warning printed, email still rendered with empty values.
- **Send failure**: Logged as `failed`, next contact continues.
- **No browser session**: Error message instructs user to run login script first.
- **Missing --confirm**: Script refuses to send and exits with clear message.
