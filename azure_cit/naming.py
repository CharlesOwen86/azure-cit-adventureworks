from __future__ import annotations

import re


def to_snake(name: str) -> str:
    """PascalCase / camelCase column names -> snake_case for layer2 curated tables."""
    cleaned = name.replace(" ", "_").replace("-", "_")
    stepped = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", cleaned)
    stepped = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", stepped)
    stepped = re.sub(r"__+", "_", stepped)
    return stepped.strip("_").lower()
