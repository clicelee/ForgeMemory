import re

# Maintenance notes can explicitly identify an asset, e.g. "(Machine ID: SP-200)".
_ID = re.compile(r"\b(?:machine|equipment|asset)\s+id\s*:\s*([\w]+(?:[./-][\w]+)*)", re.I)


def equipment_ids(text: str) -> set[str]:
    return {match.casefold() for match in _ID.findall(text)}


def is_equipment_lookup(question: str) -> bool:
    """Recognize an ID alone or an explicit incident lookup without a symptom description."""
    remaining = _ID.sub("", question).strip(" .,:;!?()[]\n\t").casefold()
    return remaining in {"", "similar past incidents", "find similar past incidents",
                         "similar recordings", "find similar recordings"}
