import json
from typing import Any


OPEN_TAG = "<tool_call>"
CLOSE_TAG = "</tool_call>"


def parse_tool_call(answer: str, tools: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Parse one JSON tool call and enforce the caller-provided name allowlist.

    Returns None for an ordinary text response. Raises ValueError for malformed,
    duplicated, or disallowed tool-call markup.
    """
    if not isinstance(answer, str):
        raise ValueError("Model output must be text")

    start = answer.find(OPEN_TAG)
    if start < 0:
        if CLOSE_TAG in answer:
            raise ValueError("Unexpected tool-call closing tag")
        return None
    if answer[:start].strip():
        raise ValueError("Unexpected text before tool-call markup")
    if answer.find(OPEN_TAG, start + len(OPEN_TAG)) >= 0:
        raise ValueError("Multiple tool calls are not supported")

    body_start = start + len(OPEN_TAG)
    body = answer[body_start:].lstrip()
    try:
        action, consumed = json.JSONDecoder().raw_decode(body)
    except json.JSONDecodeError as exc:
        raise ValueError("Tool call contains invalid JSON") from exc

    trailing = body[consumed:].lstrip()
    if not trailing.startswith(CLOSE_TAG):
        raise ValueError("Tool call is missing its closing tag")
    remainder = trailing[len(CLOSE_TAG):]
    if remainder.strip() or OPEN_TAG in remainder or CLOSE_TAG in remainder:
        raise ValueError("Unexpected content after tool-call markup")

    if not isinstance(action, dict):
        raise ValueError("Tool call must be a JSON object")
    name = action.get("name")
    arguments = action.get("arguments", {})
    if not isinstance(name, str) or not name:
        raise ValueError("Tool name must be a non-empty string")
    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a JSON object")

    allowed_names = {
        spec.get("function", {}).get("name")
        for spec in (tools if isinstance(tools, list) else [])
        if isinstance(spec, dict)
        and isinstance(spec.get("function"), dict)
        and isinstance(spec.get("function", {}).get("name"), str)
    }
    if name not in allowed_names:
        raise ValueError("Tool action is not in the caller's allowlist")
    return {"name": name, "arguments": arguments}
