"""Email template loading and variable extraction."""

import os
import re
from dataclasses import dataclass, field
from typing import List, Optional, Set


# Match {{variable_name}} patterns
VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")


@dataclass
class EmailTemplate:
    """A parsed email template with subject and body."""
    subject: str
    body: str
    raw_content: str = ""
    variables: Set[str] = field(default_factory=set)

    def __post_init__(self):
        if not self.variables:
            self.variables = self.extract_variables(self.subject) | self.extract_variables(self.body)

    @staticmethod
    def extract_variables(text: str) -> Set[str]:
        """Extract all {{variable}} names from text."""
        return set(VARIABLE_PATTERN.findall(text))


def load_template(filepath: str) -> EmailTemplate:
    """Load an email template from a Markdown or text file.

    If the file starts with a 'Subject:' line, it is extracted as the email subject.
    The rest becomes the body.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Template file not found: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    return parse_template(content)


def parse_template(content: str) -> EmailTemplate:
    """Parse template content string into an EmailTemplate.

    Supports Subject: on the first line (case-insensitive).
    """
    content = content.strip()
    subject = ""
    body = content

    # Check for Subject: line at the start
    lines = content.split("\n", 1)
    first_line = lines[0].strip()
    if first_line.lower().startswith("subject:"):
        subject = first_line[len("subject:"):].strip()
        body = lines[1].strip() if len(lines) > 1 else ""

    return EmailTemplate(subject=subject, body=body, raw_content=content)


def validate_template_variables(
    template: EmailTemplate,
    available_fields: Set[str],
) -> List[str]:
    """Check which template variables are missing from available contact fields.

    Returns a list of missing variable names.
    """
    missing = []
    for var in sorted(template.variables):
        if var not in available_fields:
            missing.append(var)
    return missing
