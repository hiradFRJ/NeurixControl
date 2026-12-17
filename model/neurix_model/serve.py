import base64, io, json, os, re, uuid, ipaddress
from pathlib import Path
from typing import Any
import torch
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from PIL import Image
from .config import ModelConfig
from .network import NeurixModel
from .tokenizer import ByteTokenizer

ROOT = Path(__file__).resolve().parents[1]
CHECKPOINT = Path(os.getenv("NEURIX_MODEL_CHECKPOINT", str(ROOT / "checkpoints" / "neurixcontrol.pt")))
DEVICE = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
tokenizer = ByteTokenizer()
model: NeurixModel | None = None
training_stage = "missing"
ready_for_desktop_control = False
app = FastAPI(title="NeurixControl Native Model", version="0.1.0")

@app.on_event("startup")
async def startup():
    global model, training_stage, ready_for_desktop_control
    if CHECKPOINT.is_file():
        checkpoint = torch.load(CHECKPOINT, map_location=DEVICE, weights_only=False)
        loaded = NeurixModel(ModelConfig.from_dict(checkpoint["config"]))
        loaded.load_state_dict(checkpoint["model"])
        model = loaded.to(DEVICE).eval()
        metadata = checkpoint.get("metadata") or {}
        training_stage = str(metadata.get("training_stage", "legacy-unverified"))
        ready_for_desktop_control = bool(metadata.get("ready_for_desktop_control", False))

@app.middleware("http")
async def loopback_only(request: Request, call_next):
    host = request.client.host if request.client else ""
    try:
        local = ipaddress.ip_address(host).is_loopback
    except ValueError:
        local = False
    if not local:
        return JSONResponse(status_code=403, content={"detail": "Native model server is local-only"})
    return await call_next(request)

def messages_to_prompt(messages: list[dict[str, Any]], tools: list[dict[str, Any]]):
    lines, image_url = [], None
    if tools:
        definitions = []
        for tool in tools:
            fn = tool.get("function", {})
            definitions.append({"name": fn.get("name"), "description": fn.get("description"),
                                "parameters": fn.get("parameters")})
        lines.append("AVAILABLE TOOLS: " + json.dumps(definitions, ensure_ascii=False))
        lines.append('To call a tool output: <tool_call>{"name":"tool_name","arguments":{}}</tool_call>')
        lines.append("Use only listed tools. Otherwise answer in text.")
    for message in messages:
        role, content = str(message.get("role", "user")).upper(), message.get("content", "")
        if isinstance(content, str):
            lines.append(role + ": " + content)
        elif isinstance(content, list):
            parts = []
            for item in content:
                if item.get("type") == "text":
                    parts.append(str(item.get("text", "")))
                elif item.get("type") == "image_url":
                    image_url = item.get("image_url", {}).get("url")
            lines.append(role + ": " + " ".join(parts))
        elif content is not None:
            lines.append(role + ": " + json.dumps(content, ensure_ascii=False))
        if role == "ASSISTANT" and message.get("tool_calls"):
            for call in message["tool_calls"]:
                fn = call.get("function", {})
                lines.append("ASSISTANT PREVIOUS TOOL CALL: " + json.dumps(
                    {"name": fn.get("name"), "arguments": fn.get("arguments")}, ensure_ascii=False))
    return "\n".join(lines) + "\nASSISTANT:", image_url

def image_tensor(data_url: str | None, config: ModelConfig):
    try:
        if data_url and data_url.startswith("data:image/"):
            raw = base64.b64decode(data_url.split(",", 1)[1], validate=True)
            image = Image.open(io.BytesIO(raw)).convert("RGB")
        else:
            image = Image.new("RGB", (config.image_size, config.image_size), (0, 0, 0))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid image: {exc}") from exc
    image = image.resize((config.image_size, config.image_size))
    pixels = torch.tensor(list(image.getdata()), dtype=torch.float32)
    return (pixels.view(config.image_size, config.image_size, 3).permute(2, 0, 1) / 127.5 - 1).unsqueeze(0).to(DEVICE)

@app.get("/health")
async def health():
    return {"ok": True, "loaded": model is not None and ready_for_desktop_control,
            "checkpoint_loaded": model is not None, "ready": ready_for_desktop_control,
            "training_stage": training_stage, "model": "neurixcontrol-native", "device": DEVICE,
            "checkpoint": str(CHECKPOINT)}

@app.post("/v1/chat/completions")
async def chat_completions(payload: dict[str, Any]):
    if model is None:
        raise HTTPException(status_code=503, detail="No Neurix checkpoint is installed. Train the model first.")
    if not ready_for_desktop_control:
        raise HTTPException(status_code=503, detail=f"Checkpoint stage '{training_stage}' has not passed desktop-control evaluation; task inference is disabled.")
    messages = payload.get("messages")
    if not isinstance(messages, list):
        raise HTTPException(status_code=400, detail="messages must be a list")
    prompt, image_url = messages_to_prompt(messages, payload.get("tools") or [])
    ids_list = tokenizer.encode(prompt, add_bos=True)
    if len(ids_list) + 1 > model.config.max_text_length:
        raise HTTPException(status_code=400, detail="Prompt too long for current model context")
    ids = torch.tensor([ids_list], dtype=torch.long, device=DEVICE)
    with torch.inference_mode():
        generated = model.generate(image_tensor(image_url, model.config), ids,
                                   max_new_tokens=min(int(payload.get("max_tokens", 160)), 256))
    answer = tokenizer.decode(generated[0, len(ids_list):].tolist()).strip()
    match = re.search(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", answer, flags=re.DOTALL)
    if match:
        try:
            action = json.loads(match.group(1))
            name, arguments = action["name"], action.get("arguments", {})
            allowed = {t.get("function", {}).get("name") for t in payload.get("tools") or []}
            if name not in allowed or not isinstance(arguments, dict):
                raise ValueError("Tool action is not in the caller's allowlist")
            message = {"role": "assistant", "content": None, "tool_calls": [{
                "id": "call_" + uuid.uuid4().hex[:20], "type": "function",
                "function": {"name": name, "arguments": json.dumps(arguments, ensure_ascii=False)}}]}
            finish = "tool_calls"
        except (KeyError, ValueError, json.JSONDecodeError):
            message, finish = {"role": "assistant", "content": "I could not produce a valid permitted tool action."}, "stop"
    else:
        message, finish = {"role": "assistant", "content": answer or "No response generated."}, "stop"
    return {"id": "chatcmpl-" + uuid.uuid4().hex, "object": "chat.completion",
            "choices": [{"index": 0, "message": message, "finish_reason": finish}],
            "model": "neurixcontrol-native"}
