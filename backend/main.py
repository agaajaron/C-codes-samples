import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator
from search import tavily_search
from llm import stream_answer
from model_registry import DEFAULT_MODEL, list_models

app = FastAPI(title="LumenIQ API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SearchRequest(BaseModel):
    query: str
    search_depth: str = "basic"
    model: str = DEFAULT_MODEL

    @field_validator("query")
    @classmethod
    def query_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Query cannot be empty")
        return v

    @field_validator("search_depth")
    @classmethod
    def valid_depth(cls, v: str) -> str:
        if v not in ("basic", "advanced"):
            raise ValueError("search_depth must be 'basic' or 'advanced'")
        return v


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/models")
async def models():
    return {"models": list_models(), "default": DEFAULT_MODEL}


@app.post("/api/search")
async def search(request: SearchRequest):
    async def generate():
        try:
            results = await tavily_search(request.query, search_depth=request.search_depth)
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)})}\n\n"
            return

        yield f"event: sources\ndata: {json.dumps(results)}\n\n"

        try:
            async for event_type, data in stream_answer(request.query, results, model_id=request.model):
                yield f"event: {event_type}\ndata: {json.dumps(data)}\n\n"
        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'message': str(e)})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
