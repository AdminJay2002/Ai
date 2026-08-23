from fastapi import FastAPI, Request, Header, HTTPException
import os
import httpx

app = FastAPI(title="AI Monetization Backend")

VLLM_API_BASE = os.getenv("VLLM_API_BASE", "http://vllm:8000/v1")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "changeme")

# Simple in-memory API key store for demo purposes (replace with DB in prod)
VALID_API_KEYS = {ADMIN_API_KEY: {"tier": "admin"}}

async def proxy_to_vllm(path: str, payload: dict, api_key: str):
    url = f"{VLLM_API_BASE.rstrip('/')}/{path.lstrip('/')}"
    async with httpx.AsyncClient(timeout=60.0) as client:
        headers = {"Content-Type": "application/json"}
        # Forward an API key header to the vLLM service if needed
        resp = await client.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/v1/chat/completions")
async def chat_completions(request: Request, authorization: str = Header(None)):
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    api_key = authorization.split(" ", 1)[1]
    if api_key not in VALID_API_KEYS:
        raise HTTPException(status_code=403, detail="Invalid API key")

    body = await request.json()

    # TODO: implement token counting, billing hooks, rate limiting, and tenant isolation

    try:
        result = await proxy_to_vllm("chat/completions", body, api_key)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Upstream error: {e.response.text}")

    return result
