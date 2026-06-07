# Safety Design

## What this tool is for

This tool automates repetitive email workflows for legitimate business communication:
- Sending personalized follow-ups to known contacts
- Distributing files or documents to a contact list
- Generating email previews for review before sending

## What this tool is NOT for

- Cold email campaigns
- Mass unsolicited emailing
- Spam or phishing
- Email address scraping
- Bypassing spam filters
- Tracking recipients (no tracking pixels, no open-rate tracking)
- Growth hacking or outreach automation

## Why dry-run is the default

The default mode is `--dry-run` because:
- It lets users verify rendered emails before any action is taken
- It prevents accidental sending from misconfigured scripts
- It builds confidence in the template and contact data
- It is the safest starting point for new users

## Why sending requires confirmation

Sending requires both `--send` AND `--confirm` flags because:
- A single `--send` flag could be added by mistake
- The double-flag pattern forces intentional action
- It prevents scripts from sending when copied from examples without modification
- It follows the principle: destructive actions require explicit confirmation

## Credential safety

- `.env` files are gitignored and must never be committed
- `.env.example` contains only placeholder values
- Browser sessions (`state.json`) are gitignored
- No credentials are stored in source code
- SMTP passwords should use app-specific passwords, not real account passwords

## Contact data privacy

- Sample contact files use fake/example email addresses only
- Real contact data should never be committed to version control
- Contact CSV/Excel files are gitignored by default
- Log files can be configured to exclude personal information (minimal mode)

## Rate limiting

- A configurable delay between emails prevents overwhelming mail servers
- Default delay: 2 seconds between emails
- Set via `--delay-seconds` flag
- No automated retry logic to prevent duplicate sends

## Responsible use

This tool is designed for internal workflow automation by teams that:
- Have legitimate relationships with their email recipients
- Use the tool for known contacts only
- Review emails before sending (dry-run first)
- Comply with their organization's email policies
- Respect anti-spam laws and regulations (CAN-SPAM, GDPR, etc.)

If you are looking for cold email, mass outreach, or spam automation tools, this is not the right project.
