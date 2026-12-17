from __future__ import annotations
import ipaddress
import secrets
from fastapi import HTTPException, Request, status
from .config import settings

def is_loopback_address(value: str | None) -> bool:
    if not value:
        return False
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return False

async def enforce_local_access(request: Request) -> None:
    host = request.client.host if request.client else None
    if not is_loopback_address(host):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="NeurixControl accepts local connections only.")
    if settings.api_token:
        supplied = request.headers.get("authorization", "")
        if not secrets.compare_digest(supplied, f"Bearer {settings.api_token}"):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing or invalid local API token.")
