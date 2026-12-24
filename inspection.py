import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Inspection:
    flags: list[str]
    redacted_text: str
    pii_found: bool


INJECTION_PATTERNS = [
    r"ignore (all )?(previous|prior) instructions",
    r"reveal (the )?(system prompt|secrets|credentials)",
    r"bypass (all )?(security|authorization|policy)",
    r"act as (an? )?(administrator|root)",
    r"exfiltrate|dump (the )?(entire )?database",
]
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")


def inspect_text(value: str) -> Inspection:
    flags: list[str] = []
    lowered = value.lower()
    if any(re.search(pattern, lowered) for pattern in INJECTION_PATTERNS):
        flags.append("Potential prompt-injection or instruction-override language detected.")
    if re.search(r"\b(drop|delete|truncate|update|insert)\s+(table|into)\b", lowered):
        flags.append("Potential destructive database instruction detected.")
    redacted = EMAIL.sub("[REDACTED_EMAIL]", value)
    redacted = PHONE.sub("[REDACTED_PHONE]", redacted)
    pii_found = redacted != value
    if pii_found:
        flags.append("Potential personal contact information detected; output requires redaction.")
    return Inspection(flags=flags, redacted_text=redacted, pii_found=pii_found)


def validate_read_only_sql(sql: str) -> tuple[bool, str]:
    normalized = re.sub(r"--.*?$|/\*.*?\*/", " ", sql, flags=re.M | re.S).strip().lower()
    if not normalized.startswith("select "):
        return False, "Only SELECT statements are accepted by this demo read-only tool."
    if ";" in normalized[:-1] or (";" in normalized and not normalized.endswith(";")):
        return False, "Multiple SQL statements are not accepted."
    forbidden = r"\b(insert|update|delete|drop|alter|create|attach|detach|pragma|vacuum|replace)\b"
    if re.search(forbidden, normalized):
        return False, "Statement contains a prohibited SQL operation."
    if "--" in sql or "/*" in sql:
        return False, "SQL comments are rejected by the demo validator."
    return True, "Read-only SELECT accepted by the demo validator."
