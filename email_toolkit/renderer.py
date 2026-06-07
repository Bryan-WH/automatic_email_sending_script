"""Render personalized emails from templates and contact data."""

import os
from dataclasses import dataclass
from typing import Dict, List, Optional

from .contacts import Contact
from .templates import EmailTemplate, validate_template_variables


@dataclass
class RenderedEmail:
    """A fully rendered email ready for preview or sending."""
    to_email: str
    to_name: str
    subject: str
    body: str
    attachment_path: Optional[str] = None
    missing_fields: List[str] = None

    def __post_init__(self):
        if self.missing_fields is None:
            self.missing_fields = []


def render_email(
    template: EmailTemplate,
    contact: Contact,
    attachments_dir: str = "attachments",
) -> RenderedEmail:
    """Render a single email for one contact using the template."""
    variables = contact.to_dict()

    # Check for missing fields
    missing = validate_template_variables(template, set(variables.keys()))

    # Render subject and body using safe substitution
    subject = _safe_render(template.subject, variables)
    body = _safe_render(template.body, variables)

    # Look for attachment
    attachment_path = None
    for ext in (".pdf",):
        candidate = os.path.join(attachments_dir, f"{contact.full_name}{ext}")
        if os.path.exists(candidate):
            attachment_path = os.path.abspath(candidate)
            break
    # Also try first_name only
    if attachment_path is None and contact.first_name:
        for ext in (".pdf",):
            candidate = os.path.join(attachments_dir, f"{contact.first_name}{ext}")
            if os.path.exists(candidate):
                attachment_path = os.path.abspath(candidate)
                break

    return RenderedEmail(
        to_email=contact.email,
        to_name=contact.full_name or contact.first_name,
        subject=subject,
        body=body,
        attachment_path=attachment_path,
        missing_fields=missing,
    )


def render_all(
    template: EmailTemplate,
    contacts: List[Contact],
    attachments_dir: str = "attachments",
) -> List[RenderedEmail]:
    """Render emails for all contacts."""
    return [render_email(template, c, attachments_dir) for c in contacts]


def _safe_render(template_str: str, variables: Dict[str, str]) -> str:
    """Render a template string, leaving unknown placeholders intact."""
    result = template_str
    for key, value in variables.items():
        result = result.replace("{{" + key + "}}", value)
    return result


def preview_rendered(email: RenderedEmail) -> str:
    """Generate a text preview of a rendered email."""
    lines = [
        f"To:      {email.to_email}",
        f"Subject: {email.subject}",
        "",
        email.body,
    ]
    if email.attachment_path:
        lines.append(f"\n[Attachment: {email.attachment_path}]")
    if email.missing_fields:
        lines.append(f"\n[Warning: missing fields: {', '.join(email.missing_fields)}]")
    return "\n".join(lines)
