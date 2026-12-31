
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.exceptions import (
    http_exception_handler,
    global_exception_handler,
)
from app.middleware import (
    RequestLoggingMiddleware,
    ALLOWED_ORIGINS,
)


app = FastAPI(
    title="Week5 Day4 - Errors and CORS",
    description="HTTP exception handling, CORS and JSON logging",
    version="1.0.0",
)


# Register exception handlers
app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    Exception,
    global_exception_handler,
)


# Register CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register request logging middleware
app.add_middleware(RequestLoggingMiddleware)


# Temporary in-memory session storage
sessions = {
    "session-1": {
        "session_id": "session-1",
        "messages": []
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
    response: str


@app.get("/")
async def root():
    return {
        "message": "Errors and CORS API is running"
    }


@app.get("/sessions/{session_id}")
async def get_session(session_id: str):

    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    return sessions[session_id]


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    # Check session
    if request.session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail="Session not found"
        )

    # Check message length
    if len(request.message) > 2000:
        raise HTTPException(
            status_code=413,
            detail="Message too long"
        )

    # Simulate an upstream LLM failure for testing
    if request.message == "trigger-upstream-error":
        raise HTTPException(
            status_code=502,
            detail="Upstream LLM failure"
        )

    # Simulated successful LLM response
    response_text = f"LLM response to: {request.message}"

    sessions[request.session_id]["messages"].append({
        "role": "user",
        "content": request.message
    })

    sessions[request.session_id]["messages"].append({
        "role": "assistant",
        "content": response_text
    })

    return ChatResponse(
        session_id=request.session_id,
        message=request.message,
        response=response_text
    )
