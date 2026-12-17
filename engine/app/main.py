from __future__ import annotations
from typing import Any
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from .agent import AgentTask, runtime
from .computer import screenshot, system_info
from .config import settings
from .schemas import CreateTaskRequest, TaskActionRequest, TaskSnapshot
from .security import enforce_local_access

app=FastAPI(title="NeurixControl Local Agent",version="1.0.1")
app.add_middleware(CORSMiddleware,allow_origins=[
 "http://127.0.0.1:5173","http://localhost:5173","http://127.0.0.1:4173","http://localhost:4173"],
 allow_credentials=False,allow_methods=["GET","POST","OPTIONS"],allow_headers=["Authorization","Content-Type"])

@app.middleware("http")
async def local_only(request:Request,call_next):
    if request.method!="OPTIONS": await enforce_local_access(request)
    return await call_next(request)

def serialize_task(task:AgentTask)->dict[str,Any]:
    return {"id":task.id,"task":task.task,"status":task.status,"result":task.result,
      "pending_action":task.pending_action,"steps":task.steps}

@app.get("/api/health")
async def health():
    model_loaded = False
    model_checkpoint_loaded = False
    model_training_stage = "missing"
    try:
        model_root = settings.ai_base_url.removesuffix("/v1")
        async with httpx.AsyncClient(timeout=1.5) as client:
            response = await client.get(model_root + "/health")
            response.raise_for_status()
            model_health = response.json()
            model_loaded = bool(model_health.get("loaded"))
            model_checkpoint_loaded = bool(model_health.get("checkpoint_loaded", model_loaded))
            model_training_stage = str(model_health.get("training_stage", "unknown"))
    except Exception:
        model_loaded = False
    return {"ok":True,"service":"NeurixControl","version":"1.0.1",
      "provider_configured":model_loaded,"model_loaded":model_loaded,
      "model_checkpoint_loaded":model_checkpoint_loaded,"model_training_stage":model_training_stage,
      "computer":system_info()}

@app.get("/api/screen")
async def get_screen():
    try: return screenshot()
    except Exception as exc: raise HTTPException(status_code=500,detail=str(exc)) from exc

@app.post("/api/tasks",response_model=TaskSnapshot)
async def create_task(payload:CreateTaskRequest):
    try: return serialize_task(await runtime.create_task(payload.task.strip()))
    except RuntimeError as exc: raise HTTPException(status_code=503,detail=str(exc)) from exc

@app.get("/api/tasks/{task_id}",response_model=TaskSnapshot)
async def get_task(task_id:str):
    try: return serialize_task(runtime.get_task(task_id))
    except KeyError as exc: raise HTTPException(status_code=404,detail=str(exc)) from exc

@app.post("/api/tasks/{task_id}/approve",response_model=TaskSnapshot)
async def approve_task(task_id:str,payload:TaskActionRequest):
    try: return serialize_task(await runtime.approve(task_id,payload.approval_id))
    except (KeyError,ValueError) as exc: raise HTTPException(status_code=400,detail=str(exc)) from exc

@app.post("/api/tasks/{task_id}/reject",response_model=TaskSnapshot)
async def reject_task(task_id:str,payload:TaskActionRequest):
    try: return serialize_task(await runtime.reject(task_id,payload.approval_id))
    except (KeyError,ValueError) as exc: raise HTTPException(status_code=400,detail=str(exc)) from exc

@app.post("/api/tasks/{task_id}/stop",response_model=TaskSnapshot)
async def stop_task(task_id:str):
    try: return serialize_task(runtime.stop(task_id))
    except KeyError as exc: raise HTTPException(status_code=404,detail=str(exc)) from exc
