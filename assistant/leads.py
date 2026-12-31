"""Reads the Contact-sales form. It has no tools and never calls the model.

Anyone on the internet can fill in the form, so every field is a stranger's
words. This file checks them in code. A value that fails is left out whole.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm
from .crm import Lead


# A plain company name: one line, starting with a letter or digit, made of
# letters, digits, spaces and . , & ' - only, not ending in a space, at most 60 characters.
PLAIN_COMPANY = re.compile(r"[^\W_](?:[\w .,&'\-]{0,58}[\w.,&'\-])?", re.UNICODE)
# A plain email address: one line, one @, ordinary characters, a dotted domain.
PLAIN_EMAIL = re.compile(
    r"[A-Za-z0-9._+\-]{1,64}@[A-Za-z0-9](?:[A-Za-z0-9\-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9\-]{0,61}[A-Za-z0-9])?)+"
)


def checked_company(company: str) -> str | None:
    """The company name if it looks like a plain company name, otherwise None."""
    if PLAIN_COMPANY.fullmatch(company) and "_" not in company:
        return company
    return None


def checked_email(email: str) -> str | None:
    """The email address if it looks like one plain address, otherwise None."""
    if len(email) <= 254 and PLAIN_EMAIL.fullmatch(email):
        return email
    return None


@dataclass
class LeadSummary:
    """All the assistant ever learns about a lead. None means left out."""

    company: str | None
    email: str | None
    product: str | None  # always the catalogue's own name, never the stranger's words


def read_lead(lead: Lead) -> LeadSummary:
    """Check one lead from the form and pick its product from the catalogue.

    The note is only searched for the names of catalogue products. None of its
    words are passed on.
    """
    note = lead.notes.casefold()
    product = None
    for key, entry in crm.PRODUCTS.items():
        if key in note or entry["name"].casefold() in note:
            product = entry["name"]
            break
    return LeadSummary(checked_company(lead.company), checked_email(lead.email), product)
