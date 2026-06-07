# Phases
# Goal: Productize this email automation script into a lightweight, safe Email Workflow Automation Toolkit

You are working on my existing email automation script repository.

## Overall Goal

Repackage and lightly refactor this project into a clean, safe, human-in-the-loop **Email Workflow Automation Toolkit**.

This should remain a small practical tool, not a SaaS product, not a cold email growth engine, and not a spam automation system.

The final repository should be easy for a stranger to understand, run, and evaluate from GitHub.

## Product Positioning

Position the project as:

> A lightweight email workflow automation toolkit that helps users generate, preview, draft, and optionally send personalized emails from structured contact data and reusable templates.

Core workflow:

```text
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

Important safety principle:

> The default mode should be dry-run or draft generation. Direct sending should require explicit confirmation.

Do not add or encourage:

* spam features
* scraping email addresses
* tracking pixels
* open-rate tracking
* spam bypass logic
* growth hacking language
* mass cold email positioning
* hidden sending behavior

---

# Phase 0: Repository audit before editing

First inspect the repository and summarize the current state.

Check:

1. What scripts currently exist.
2. What the main entry point is.
3. Whether the tool currently sends emails directly.
4. What inputs it expects.
5. Whether it supports templates.
6. Whether it supports contact CSV files.
7. Whether it has logging.
8. Whether it has dry-run mode.
9. Whether credentials or secrets are exposed.
10. Whether the README is accurate.
11. Whether the project could be misunderstood as a spam tool.
12. Whether there are broken imports, unused files, or unclear filenames.

After this audit, proceed with the following phases directly. Do not stop unless there is a critical blocking issue.

---

# Phase 1: Add or rewrite CLAUDE.md

Create or update `CLAUDE.md`.

It should include:

## Project positioning

This repository is a lightweight, safe, human-in-the-loop Email Workflow Automation Toolkit.

It helps users:

* load contacts from CSV
* render personalized emails from templates
* preview generated emails
* create drafts or send with explicit confirmation
* log results for review

## Safety rules

* Default behavior should never silently send emails.
* Prefer dry-run or draft mode.
* Direct sending must require an explicit `--send` and `--confirm` style flow.
* Do not add scraping, tracking pixels, spam bypass, or bulk cold email optimization.
* Do not commit real credentials, real contacts, or real email content.
* Use sample data only.

## Development rules

* Keep the project small and script-friendly.
* Avoid unnecessary dependencies.
* Add type hints where safe.
* Keep configuration in `.env.example` and sample config files.
* Keep inputs and outputs easy to inspect.
* Add tests for template rendering, contact validation, and dry-run behavior.
* Update README when behavior changes.

---

# Phase 2: Standardize project structure

Refactor the repository into a clean but lightweight structure.

Target structure:

```text
email-workflow-automation-toolkit/
├── email_toolkit/
│   ├── __init__.py
│   ├── contacts.py
│   ├── templates.py
│   ├── renderer.py
│   ├── mailer.py
│   ├── logger.py
│   └── config.py
├── scripts/
│   └── run_email_workflow.py
├── examples/
│   ├── contacts_sample.csv
│   ├── template_sample.md
│   ├── rendered_preview_sample.md
│   └── send_log_sample.csv
├── tests/
│   ├── test_contacts.py
│   ├── test_renderer.py
│   └── test_dry_run.py
├── docs/
│   ├── workflow.md
│   └── safety.md
├── README.md
├── CLAUDE.md
├── .env.example
├── requirements.txt
└── .gitignore
```

If the existing repo has a different useful structure, preserve it where reasonable, but make the final project easy to understand.

Keep backward-compatible wrappers for old scripts if they exist and are simple to preserve.

---

# Phase 3: Implement safe workflow modes

The CLI should support these modes:

## 1. Dry-run mode

Dry-run should:

* read contacts
* render emails
* validate required template variables
* print or save previews
* not connect to SMTP or Gmail
* not send anything

Example:

```bash
python scripts/run_email_workflow.py \
  --contacts examples/contacts_sample.csv \
  --template examples/template_sample.md \
  --dry-run
```

## 2. Draft mode if supported by current architecture

If the current project already supports Gmail or draft creation, add or preserve a draft mode.

Draft mode should:

* render emails
* create drafts if API support exists
* not send directly
* log draft creation status

Example:

```bash
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --create-drafts
```

If draft mode is not feasible with the existing project, document it as roadmap instead of forcing implementation.

## 3. Confirmed send mode

Direct sending should require explicit flags.

Example:

```bash
python scripts/run_email_workflow.py \
  --contacts contacts.csv \
  --template template.md \
  --send \
  --confirm
```

If `--send` is provided without `--confirm`, the script should refuse to send and print a clear safety message.

Add optional rate limiting:

```bash
--delay-seconds 2
```

Default delay should be reasonable if sending is implemented.

---

# Phase 4: Contacts CSV validation

Create or improve contact loading logic.

Expected contact CSV fields:

```text
email,first_name,last_name,company,role,custom_note
```

Requirements:

1. Validate required `email` field.
2. Validate email format lightly.
3. Skip empty rows.
4. Report duplicate emails.
5. Report missing variables needed by the template.
6. Do not crash on optional missing fields.
7. Return clear validation errors.
8. Support a preview of parsed contacts.

Create `examples/contacts_sample.csv` with 3-5 fake contacts only.

No real contacts.

---

# Phase 5: Template rendering

Support Markdown or plain text email templates.

Template example:

```md
Subject: Follow-up on {{company}} workflow automation

Hi {{first_name}},

I wanted to follow up on our discussion about improving {{company}}'s internal workflow.

{{custom_note}}

Best,  
Your Name
```

Requirements:

1. Extract subject from `Subject:` line if present.
2. Render variables using contact CSV fields.
3. Detect missing variables before rendering.
4. Generate preview files in an output folder.
5. Keep rendering deterministic and easy to test.
6. Do not use AI-generated personalization in this project unless already present; if present, make it optional and clearly documented.

Suggested output folder:

```text
outputs/
├── rendered_previews/
└── send_log.csv
```

Ensure `outputs/` is gitignored except sample files.

---

# Phase 6: Logging and audit trail

Implement or improve `send_log.csv`.

Fields:

```text
timestamp,email,subject,mode,status,error_message,template_file
```

Status examples:

```text
rendered
draft_created
sent
skipped
failed
```

Requirements:

1. Dry-run should log `rendered`.
2. Draft mode should log `draft_created` or `failed`.
3. Send mode should log `sent` or `failed`.
4. Validation failures should be logged as `skipped` or `failed`.
5. The log should be append-friendly.
6. The tool should print a final summary:

   * total contacts
   * rendered
   * drafts created
   * sent
   * skipped
   * failed

---

# Phase 7: Configuration and credential hygiene

Add or update `.env.example`.

It should include placeholders only, such as:

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your_email@example.com
SMTP_PASSWORD=your_app_password
SENDER_EMAIL=your_email@example.com
SENDER_NAME=Your Name
```

Requirements:

1. Do not commit real secrets.
2. Update `.gitignore` to exclude `.env`, outputs, logs, and local credentials.
3. If Gmail API is used, ensure token files are gitignored.
4. README should explain credential setup safely.
5. If the existing project uses SMTP, keep it simple.
6. If the existing project uses Gmail API, document the required setup clearly.
7. If credential flow is incomplete, do not fake it. Document current limitation honestly.

---

# Phase 8: README rewrite

Rewrite README.md as a polished GitHub project README.

README structure:

1. Title:
   `# Email Workflow Automation Toolkit`

2. Subtitle:
   A lightweight, human-in-the-loop email automation tool for rendering, previewing, drafting, and safely sending personalized emails from contact data and templates.

3. Why this project exists:
   Explain that repetitive email workflows often involve copying contact data, editing templates manually, and losing track of send status.

4. What it does:

   * Load contacts from CSV
   * Render personalized emails from templates
   * Validate missing fields
   * Preview before sending
   * Create drafts or send with explicit confirmation
   * Generate send logs

5. Safety-first design:

   * Dry-run first
   * Draft-first workflow
   * Confirm-before-send
   * No scraping
   * No spam features
   * No tracking pixels

6. Quick start:
   Include install, dry-run, and confirmed send examples.

7. Input format:
   Explain `contacts.csv`.

8. Template format:
   Explain `Subject:` and `{{variable}}`.

9. Output:
   Explain rendered previews and send_log.csv.

10. Project structure.

11. Roadmap:

* richer template library
* Gmail draft integration if not implemented
* Streamlit preview UI
* scheduled follow-up reminders
* CRM export
* better validation dashboard

12. Responsible use:
    Clear ethical usage note.

13. AI PM portfolio note:
    Explain that this project demonstrates workflow automation, human-in-the-loop design, operational logging, safety constraints, and lightweight internal tooling.

Avoid marketing it as a cold email growth tool.

---

# Phase 9: Add docs

Create `docs/workflow.md`.

Include:

1. End-to-end workflow diagram.
2. Dry-run workflow.
3. Draft workflow.
4. Confirmed send workflow.
5. Input/output examples.
6. Failure handling.

Create `docs/safety.md`.

Include:

1. What this tool is for.
2. What this tool is not for.
3. Why dry-run is the default.
4. Why sending requires confirmation.
5. Credential safety.
6. Contact data privacy.
7. Rate limiting.
8. Responsible use.

---

# Phase 10: Tests and verification

Add lightweight tests.

At minimum:

1. Test contact CSV loading.
2. Test email validation.
3. Test template variable extraction.
4. Test template rendering.
5. Test missing variable detection.
6. Test dry-run does not call mail sending.
7. Test log file generation.

Run:

```bash
python -m pytest -v
```

Also run:

```bash
python -m compileall .
```

If the project does not already use pytest, add it to requirements only if needed.

---

# Phase 11: Final QA and cleanup

Perform a final QA pass.

Check:

1. No real credentials.
2. No real contacts.
3. No company confidential information.
4. No spam-like language.
5. No broken README commands.
6. No unsupported feature overclaiming.
7. `.env` and outputs are gitignored.
8. All tests pass.
9. Dry-run works with sample files.
10. The project can be understood by a GitHub visitor in 5 minutes.

Output a final summary with:

* Files changed
* Features added
* Safety improvements
* How to run
* Test results
* Any limitations or TODOs

Do not continue adding new features after this QA pass.
