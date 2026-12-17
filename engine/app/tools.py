from __future__ import annotations
import asyncio
from typing import Any
from . import computer

TOOL_SCHEMAS = [
 {"type":"function","function":{"name":"computer_screenshot","description":"Take a screenshot of the current desktop to inspect visible UI.","parameters":{"type":"object","properties":{},"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_click","description":"Click a visible UI location. Requires user approval.","parameters":{"type":"object","properties":{"x":{"type":"integer"},"y":{"type":"integer"},"button":{"type":"string","enum":["left","right"]},"clicks":{"type":"integer","enum":[1,2]}},"required":["x","y"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_type_text","description":"Paste text into the focused app. Requires user approval.","parameters":{"type":"object","properties":{"text":{"type":"string","maxLength":1500}},"required":["text"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_hotkey","description":"Press an allowlisted keyboard shortcut. Requires user approval.","parameters":{"type":"object","properties":{"keys":{"type":"array","items":{"type":"string"},"minItems":1,"maxItems":2}},"required":["keys"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_scroll","description":"Scroll the current window. Requires user approval.","parameters":{"type":"object","properties":{"amount":{"type":"integer","minimum":-10,"maximum":10}},"required":["amount"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_launch_app","description":"Launch notepad, calculator, or file_explorer. Requires user approval.","parameters":{"type":"object","properties":{"app_id":{"type":"string","enum":["notepad","calculator","file_explorer"]}},"required":["app_id"],"additionalProperties":False}}},
 {"type":"function","function":{"name":"computer_open_url","description":"Open an http(s) URL in the default browser. Requires user approval.","parameters":{"type":"object","properties":{"url":{"type":"string","maxLength":2048}},"required":["url"],"additionalProperties":False}}}
]
TOOL_TO_FUNCTION = {
 "computer_screenshot":computer.screenshot,"computer_click":computer.click,"computer_type_text":computer.type_text,
 "computer_hotkey":computer.hotkey,"computer_scroll":computer.scroll,"computer_launch_app":computer.launch_app,
 "computer_open_url":computer.open_url,
}
APPROVAL_REQUIRED=set(TOOL_TO_FUNCTION)-{"computer_screenshot"}

def requires_approval(name:str)->bool:
    return name in APPROVAL_REQUIRED

async def execute_tool(name:str,arguments:dict[str,Any])->Any:
    function=TOOL_TO_FUNCTION.get(name)
    if function is None: raise ValueError(f"Unknown tool: {name}")
    return await asyncio.to_thread(function,**arguments)
