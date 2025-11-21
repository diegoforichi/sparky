from __future__ import annotations

import re


def extract_name(text: str) -> str | None:
    if not text:
        return None
    candidate = text.strip()
    patterns = [
        r"(?:me llamo|mi nombre es)\s+([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)",
        r"^soy\s+([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)",
    ]
    for pat in patterns:
        match = re.search(pat, candidate, flags=re.IGNORECASE)
        if match:
            name = match.group(1).strip().title()
            if 2 <= len(name) <= 20:
                return name
    parts = candidate.split()
    if len(parts) == 1 and parts[0].isalpha():
        name = parts[0].title()
        if 2 <= len(name) <= 20:
            return name
    return None


__all__ = ["extract_name"]
