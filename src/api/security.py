# src/api/security.py
from fastapi import HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from src.config import SECRET_API_KEY

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    if not api_key or api_key != SECRET_API_KEY:
        raise HTTPException(
            status_code=403, 
            detail="Forbidden: Invalid or missing API Key"
        )
    return api_key