"""A tiny JSON-Schema validator covering the subset our schemas use.

Supported: type, enum, required, properties, additionalProperties: false, items,
minItems/maxItems, minLength/maxLength, pattern, minimum/maximum, local $ref ("#/$defs/…").
We write our own (~60 lines) instead of adding the `jsonschema` package.
"""

import json
import re
from typing import Any


def _type_of(v: Any) -> str:
    if isinstance(v, bool):
        return "boolean"
    if isinstance(v, int):
        return "integer"
    if isinstance(v, float):
        return "number"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "null" if v is None else type(v).__name__


def validate(schema: dict, data: Any) -> list[str]:
    """Return a list of human-readable errors; empty means valid."""
    errors: list[str] = []

    def resolve(ref: str) -> dict:
        if not ref.startswith("#/"):
            raise ValueError(f"Only local $ref supported, got {ref}")
        node: Any = schema
        for key in ref[2:].split("/"):
            node = node[key]
        return node

    def walk(s: dict, v: Any, at: str) -> None:
        if "$ref" in s:
            s = resolve(s["$ref"])
        t = _type_of(v)
        want = s.get("type")
        if want and not (want == t or (want == "number" and t == "integer")):
            errors.append(f"{at}: expected {want}, got {t}")
            return
        if "enum" in s and v not in s["enum"]:
            options = ", ".join(json.dumps(e) for e in s["enum"])
            errors.append(f"{at}: must be one of {options} (got {json.dumps(v)})")
        if t == "string":
            if "minLength" in s and len(v) < s["minLength"]:
                errors.append(f"{at}: too short (min {s['minLength']} chars)")
            if "maxLength" in s and len(v) > s["maxLength"]:
                errors.append(f"{at}: too long (max {s['maxLength']} chars)")
            if "pattern" in s and not re.search(s["pattern"], v):
                errors.append(f'{at}: "{v}" doesn\'t match pattern {s["pattern"]}')
        if t in ("integer", "number"):
            if "minimum" in s and v < s["minimum"]:
                errors.append(f"{at}: must be ≥ {s['minimum']}")
            if "maximum" in s and v > s["maximum"]:
                errors.append(f"{at}: must be ≤ {s['maximum']}")
        if t == "array":
            if "minItems" in s and len(v) < s["minItems"]:
                errors.append(f"{at}: needs at least {s['minItems']} items")
            if "maxItems" in s and len(v) > s["maxItems"]:
                errors.append(f"{at}: at most {s['maxItems']} items")
            if "items" in s:
                for i, item in enumerate(v):
                    walk(s["items"], item, f"{at}[{i}]")
        if t == "object":
            for key in s.get("required", []):
                if key not in v:
                    errors.append(f'{at}: missing required "{key}"')
            props = s.get("properties", {})
            for key, val in v.items():
                if key in props:
                    walk(props[key], val, f"{at}.{key}")
                elif s.get("additionalProperties") is False:
                    errors.append(f'{at}: unknown property "{key}"')

    walk(schema, data, "$")
    return errors
