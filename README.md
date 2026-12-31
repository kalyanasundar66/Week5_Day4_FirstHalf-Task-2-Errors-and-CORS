# Week 5 Day 4 – Task 2: Errors and CORS

A FastAPI project demonstrating HTTP exception handling, global exception handlers, Cross-Origin Resource Sharing (CORS), and structured JSON request logging.

## Project Overview

This project implements centralized error handling and CORS security in a FastAPI application.

It demonstrates how to:

- Raise HTTP exceptions with appropriate status codes.
- Handle application errors using global exception handlers.
- Return consistent JSON error responses.
- Configure CORS with specific trusted origins.
- Test allowed and blocked origins using browser-based HTML pages.
- Generate unique request IDs.
- Record structured JSON logs for HTTP requests.
- Validate functionality using automated pytest tests.

## Learning Objectives

1. Understand FastAPI's `HTTPException`.
2. Implement global exception handlers.
3. Understand HTTP status codes 404, 413 and 502.
4. Configure `CORSMiddleware`.
5. Understand allowed and blocked browser origins.
6. Implement structured JSON logging.
7. Test API endpoints using HTTPX and pytest.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14.10 | Programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| Starlette | Middleware and HTTP handling |
| Pydantic | Request and response validation |
| HTTPX | API testing |
| Pytest | Automated testing |
| HTML and JavaScript | Browser-based CORS testing |
| Python Logging | Structured JSON logging |

## Project Structure

```text
Errors and CORS/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── exceptions.py
│   ├── middleware.py
│   └── logger.py
│
├── tests/
│   ├── __init__.py
│   └── test_errors.py
│
├── static/
│   ├── allowed.html
│   └── blocked.html
│
├── logs/
│
├── screenshots/
│   ├── 01_allowed_cors_3000.png
│   ├── 02_blocked_cors_8080.png
│   ├── 03_http_exceptions.png
│   ├── 04_pytest_results.png
│   ├── 05_json_logging.png
│   └── 06_cors_headers.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/kalyanasundar66/Week5_Day4_FirstHalf-Task-2-Errors-and-CORS.git
```

### 2. Navigate to the project directory

```bash
cd Week5_Day4_FirstHalf-Task-2-Errors-and-CORS
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Verify dependencies

```bash
python -m pip show fastapi uvicorn httpx pytest
```

## Running the Application

Start the FastAPI application:

```bash
python -m uvicorn app.main:app --reload
```

Application URL:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## HTTP Exception Handling

The application implements three required HTTP exceptions.

| Scenario | HTTP Status | Error Code | Detail |
|---|---:|---|---|
| Session not found | 404 | not_found | Session not found |
| Message too long | 413 | payload_too_large | Message too long |
| Upstream LLM failure | 502 | bad_gateway | Upstream LLM failure |

### 1. Session Not Found – 404

Endpoint:

```http
GET /sessions/unknown
```

Example response:

```json
{
  "error": "not_found",
  "detail": "Session not found",
  "request_id": "bec59ed2d092"
}
```

### 2. Message Too Long – 413

Endpoint:

```http
POST /chat
```

A message exceeding 2,000 characters triggers HTTP 413.

Example response:

```json
{
  "error": "payload_too_large",
  "detail": "Message too long",
  "request_id": "1641c3ae6daf"
}
```

### 3. Upstream LLM Failure – 502

Send the following test message:

```json
{
  "session_id": "session-1",
  "message": "trigger-upstream-error"
}
```

Example response:

```json
{
  "error": "bad_gateway",
  "detail": "Upstream LLM failure",
  "request_id": "6fef54dbb414"
}
```

**Note:** The upstream LLM failure is simulated for this exercise. No external LLM provider is called.

## Global Exception Handler

The application uses centralized exception handlers in:

```text
app/exceptions.py
```

Two handlers are implemented:

### HTTP Exception Handler

```python
http_exception_handler()
```

Handles expected HTTP errors and returns a consistent JSON structure.

### Global Exception Handler

```python
global_exception_handler()
```

Handles unexpected application exceptions and returns HTTP 500 with a consistent JSON response.

### Standard Error Response Structure

```json
{
  "error": "error_code",
  "detail": "Error description",
  "request_id": "unique-request-id"
}
```

Every error response includes:

- Error classification.
- Human-readable error details.
- Unique request ID.

## CORS Configuration

CORS is configured using FastAPI's `CORSMiddleware` in:

```text
app/main.py
```

### Allowed Origins

```python
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5500"
]
```

| Origin | Access |
|---|---|
| http://localhost:3000 | Allowed |
| http://localhost:5500 | Allowed |
| http://localhost:8080 | Blocked |

### CORS Middleware Configuration

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
```

### Why not use `allow_origins=["*"]` with credentials?

1. Wildcard origins cannot be used as the permitted origin for credentialed browser CORS responses.
2. Explicit origin allowlists provide controlled access to trusted frontend applications.

## Browser-Based CORS Testing

Two HTML pages are provided inside the `static` directory.

### Allowed Origin Testing

Start the frontend test server:

```bash
python -m http.server 3000 --directory static
```

Open:

```text
http://localhost:3000/allowed.html
```

Click the **Test FastAPI** button.

Expected result:

```text
SUCCESS: CORS request allowed
```

### Second Allowed Origin Testing

Start:

```bash
python -m http.server 5500 --directory static
```

Open:

```text
http://localhost:5500/allowed.html
```

Expected result:

```text
SUCCESS: CORS request allowed
```

### Blocked Origin Testing

Start:

```bash
python -m http.server 8080 --directory static
```

Open:

```text
http://localhost:8080/blocked.html
```

Click the **Test FastAPI** button.

Expected result:

```text
BLOCKED: Browser CORS error
Failed to fetch
```

The browser prevents JavaScript from reading the response because the requesting origin is not included in the CORS allowlist.

**Important:** CORS is enforced by the browser. A blocked cross-origin response does not necessarily mean that the server rejected the HTTP request.

## Structured JSON Logging

Structured JSON logging is implemented in:

```text
app/logger.py
```

The application records:

| Field | Description |
|---|---|
| timestamp | UTC timestamp |
| level | Log severity |
| logger | Logger name |
| message | Log message |
| request_id | Unique request identifier |
| method | HTTP method |
| path | Requested endpoint |
| status_code | HTTP response status |
| duration_ms | Request processing duration |

Example JSON log:

```json
{
  "timestamp": "2026-12-31T06:30:20.456750+00:00",
  "level": "INFO",
  "logger": "errors_and_cors",
  "message": "Application started",
  "request_id": "test-123",
  "method": "GET",
  "path": "/",
  "status_code": 200,
  "duration_ms": 2.5
}
```

Request logging middleware is implemented in:

```text
app/middleware.py
```

Each request receives a unique request ID, which is also returned through the `X-Request-ID` response header.

## API Testing

### Root Endpoint

```http
GET /
```

Expected status:

```text
200 OK
```

### Get Session

```http
GET /sessions/session-1
```

Expected status:

```text
200 OK
```

### Chat Endpoint

```http
POST /chat
```

Example request:

```json
{
  "session_id": "session-1",
  "message": "Hello FastAPI"
}
```

Example response:

```json
{
  "session_id": "session-1",
  "message": "Hello FastAPI",
  "response": "LLM response to: Hello FastAPI"
}
```

## Automated Testing

Run the complete test suite:

```bash
python -m pytest tests/test_errors.py -v
```

### Test Cases

| Test | Description | Expected Result |
|---|---|---|
| test_root_endpoint | Verify root endpoint | 200 |
| test_session_not_found | Verify missing session | 404 |
| test_message_too_long | Verify oversized message | 413 |
| test_upstream_llm_failure | Verify upstream failure | 502 |
| test_successful_chat | Verify successful chat | 200 |
| test_allowed_cors_origin | Verify permitted origin | Allowed |
| test_blocked_cors_origin | Verify unpermitted origin | Blocked |

### Test Results

**Execution Environment:**

```text
Python 3.14.10
pytest 8.3.5
Platform: Windows
```

**Verified Output:**

```text
tests/test_errors.py::test_root_endpoint PASSED
tests/test_errors.py::test_session_not_found PASSED
tests/test_errors.py::test_message_too_long PASSED
tests/test_errors.py::test_upstream_llm_failure PASSED
tests/test_errors.py::test_successful_chat PASSED
tests/test_errors.py::test_allowed_cors_origin PASSED
tests/test_errors.py::test_blocked_cors_origin PASSED

======================== 7 passed ========================
```

All seven automated tests passed.

## Evidence and Screenshots

The `screenshots` directory contains the following project evidence:

| Screenshot | Description |
|---|---|
| 01_allowed_cors_3000.png | Successful allowed-origin browser request |
| 02_blocked_cors_8080.png | Blocked-origin browser request |
| 03_http_exceptions.png | HTTP 404, 413 and 502 responses |
| 04_pytest_results.png | Seven successful pytest cases |
| 05_json_logging.png | Structured JSON logging output |
| 06_cors_headers.png | CORS headers for both permitted origins |

## Key Concepts Learned

1. HTTPException and custom HTTP status codes.
2. FastAPI global exception handlers.
3. Consistent JSON error responses.
4. Request IDs and request tracing.
5. CORS middleware configuration.
6. Browser same-origin policy.
7. Allowed and blocked cross-origin requests.
8. Structured JSON logging.
9. Automated API testing using pytest.
10. Middleware-based request monitoring.

## Future Improvements

- Integrate a real LLM provider and handle actual upstream failures.
- Add persistent session storage.
- Implement request-body size limits at middleware or server level.
- Add structured logging to rotating log files.
- Add authentication and authorization.
- Introduce more comprehensive integration and browser automation tests.

## Author

**Kalyana Sundar**

GitHub: [@kalyanasundar66](https://github.com/kalyanasundar66)

## Repository

[Week5 Day4 – First Half – Task 2: Errors and CORS](https://github.com/kalyanasundar66/Week5_Day4_FirstHalf-Task-2-Errors-and-CORS)

---

**Project Status:** Implementation and seven automated tests verified locally.

**Concepts:** HTTPException | Global Exception Handling | CORS | Structured JSON Logging | FastAPI | Pytest
