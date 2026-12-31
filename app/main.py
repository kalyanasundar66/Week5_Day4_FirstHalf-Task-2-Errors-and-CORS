from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.cors import CORSMiddleware

from app.exceptions import (
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler,
)
from app.middleware import RequestLoggingMiddleware, ALLOWED_ORIGINS


# FastAPI application
api = FastAPI(
    title="Errors and CORS API",
    description="Week 5 Day 4 - First Half - Task 2",
    version="1.0.0",
)


# Register exception handlers
api.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)

api.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

api.add_exception_handler(
    Exception,
    global_exception_handler,
)

# In-memory session storage
sessions = {
    "session-1": {
        "session_id": "session-1",
        "messages": [],
    }
}


# Request model
class ChatRequest(BaseModel):
    session_id: str = "session-1"
    message: str = Field(min_length=1)


# Response model
class ChatResponse(BaseModel):
    session_id: str
    message: str

# Root endpoint
@api.get("/")
async def root():
    return {
        "message": "Errors and CORS API is running"
    }


# Get session endpoint
@api.get("/sessions/{session_id}")
async def get_session(session_id: str):

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    return sessions[session_id]


# Chat endpoint
@api.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    if request.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{request.session_id}' not found",
        )

    if len(request.message) > 2000:
        raise HTTPException(
            status_code=413,
            detail="Message too long",
        )

    # Simulate an upstream LLM failure
    if request.message.lower() in {
    "simulate upstream error",
    "trigger-upstream-error",
}:
        raise HTTPException(
            status_code=502,
            detail="Upstream LLM failure",
        )


    sessions[request.session_id]["messages"].append({
        "role": "user",
        "content": request.message,
    })

    return ChatResponse(
    session_id=request.session_id,
    message=request.message,
)

# Wrap CORS with request logging.
# This ensures CORS preflight requests are also logged
# and responses receive the X-Request-ID header.
app = RequestLoggingMiddleware(
    CORSMiddleware(
        app=api,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )
)