from __future__ import annotations
import base64, io, platform, subprocess, webbrowser
from typing import Any
from urllib.parse import urlparse
import pyautogui
import pyperclip

ALLOWED_APPS: dict[str, list[str]] = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "file_explorer": ["explorer.exe"],
}
ALLOWED_HOTKEYS = {
    ("ctrl","l"),("ctrl","t"),("ctrl","w"),("ctrl","s"),("ctrl","c"),("ctrl","v"),
    ("ctrl","x"),("ctrl","a"),("ctrl","z"),("ctrl","y"),("alt","tab"),
    ("shift","tab"),("esc",),("enter",),("tab",),
}

def _require_windows() -> None:
    if platform.system() != "Windows":
        raise RuntimeError("Computer actions are currently supported on Windows only.")

def screenshot() -> dict[str, Any]:
    image = pyautogui.screenshot()
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    width, height = image.size
    return {"image_data_url":"data:image/png;base64,"+base64.b64encode(buffer.getvalue()).decode("ascii"),
            "width":width,"height":height}

def click(x:int,y:int,button:str="left",clicks:int=1) -> dict[str,Any]:
    _require_windows()
    width,height=pyautogui.size()
    if not (0<=x<width and 0<=y<height): raise ValueError(f"Coordinates must be within 0..{width-1}, 0..{height-1}.")
    if button not in {"left","right"} or clicks not in {1,2}: raise ValueError("Only left/right single or double clicks are supported.")
    pyautogui.click(x=x,y=y,button=button,clicks=clicks,interval=0.12)
    return {"ok":True,"action":"click","x":x,"y":y}

def type_text(text:str) -> dict[str,Any]:
    _require_windows()
    if not text or len(text)>1500: raise ValueError("Text must contain 1 to 1500 characters.")
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl","v")
    return {"ok":True,"action":"type_text","characters":len(text)}

def hotkey(keys:list[str]) -> dict[str,Any]:
    _require_windows()
    normalized=tuple(key.lower() for key in keys)
    if normalized not in ALLOWED_HOTKEYS: raise ValueError("Shortcut is not in the NeurixControl allowlist.")
    pyautogui.hotkey(*normalized)
    return {"ok":True,"action":"hotkey","keys":list(normalized)}

def scroll(amount:int) -> dict[str,Any]:
    _require_windows()
    if not -10<=amount<=10 or amount==0: raise ValueError("Scroll must be between -10 and 10, excluding zero.")
    pyautogui.scroll(amount)
    return {"ok":True,"action":"scroll","amount":amount}

def launch_app(app_id:str) -> dict[str,Any]:
    _require_windows()
    command=ALLOWED_APPS.get(app_id)
    if not command: raise ValueError("App is not in the launch allowlist.")
    subprocess.Popen(command,shell=False)
    return {"ok":True,"action":"launch_app","app_id":app_id}

def open_url(url:str) -> dict[str,Any]:
    if not isinstance(url,str) or not url or len(url)>2048:
        raise ValueError("URL must contain 1 to 2048 characters.")
    parsed=urlparse(url)
    try:
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("URL contains an invalid port.") from exc
    if (parsed.scheme.lower() not in {"http","https"} or not parsed.hostname
            or parsed.username is not None or parsed.password is not None):
        raise ValueError("Only fully-qualified http(s) URLs without embedded credentials can be opened.")
    webbrowser.open(url,new=2)
    return {"ok":True,"action":"open_url","host":parsed.hostname}

def system_info() -> dict[str,Any]:
    width,height=pyautogui.size()
    return {"platform":platform.platform(),"screen":{"width":width,"height":height}}
