"""Startup check: config values that could reach a customer must agree with the KB.

Config decides behaviour (fields, validation, routing); the KB is the only source of facts
customers are told. When they disagree, the KB wins and the conflict is reported, not repeated.
"""

from __future__ import annotations

import re

from .config import TenantConfig
from .kb import KnowledgeBase


def config_kb_conflicts(tenant: TenantConfig, kb: KnowledgeBase) -> list[str]:
    text = "\n".join(d.text for d in kb.docs)
    digits = re.sub(r"\D", "", text)
    out = []
    if tenant.escalation.email not in text:
        out.append(f"escalation.email {tenant.escalation.email!r} is not stated in the KB")
    for n in tenant.business_contact_numbers:
        if re.sub(r"\D", "", n) not in digits:
            out.append(f"business_contact_number {n!r} is not stated in the KB")
    if tenant.escalation.hours not in text:
        out.append(
            f"escalation.hours {tenant.escalation.hours!r} is not stated in the KB "
            "(KB 25-contact.md gives landline hours 'Monday to Friday, 09:00 to 18:00'); "
            "hours are therefore never shown to customers"
        )
    for b in tenant.branches:
        if b not in text:
            out.append(f"branch {b!r} does not appear in the KB")
    return out
