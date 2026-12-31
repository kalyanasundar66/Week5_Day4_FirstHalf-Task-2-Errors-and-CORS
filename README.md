# Week 5 Day 4 – First Half – Task 2: Errors and CORS

A FastAPI project demonstrating HTTP exception handling, global exception handlers, Cross-Origin Resource Sharing (CORS), request tracing, and structured JSON logging.

## Project Overview

This project implements centralized error handling and CORS security in a FastAPI application.

It demonstrates how to:

- Raise HTTP exceptions with appropriate status codes.
- Handle HTTP errors using a centralized exception handler.
- Handle request validation errors and unexpected application errors.
- Return consistent JSON error responses.
- Configure CORS with explicitly trusted origins.
- Test allowed and blocked origins using browser-based HTML pages.
- Generate unique request IDs.
- Log HTTP requests, including CORS preflight requests.
- Record structured JSON logs.
- Validate application behaviour using automated pytest tests.

## Learning Objectives

1. Understand FastAPI's `HTTPException`.
2. Implement global exception handlers.
3. Handle HTTP status codes 404, 413 and 502.
4. Handle HTTP 405, validation 422 and unexpected 500 errors.
5. Configure `CORSMiddleware`.
6. Understand allowed and blocked browser origins.
7. Implement structured JSON logging.
8. Understand middleware execution order.
9. Test API endpoints using HTTPX and pytest.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11.9 | Programming language |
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

## Installation and Setup

### 1. Clone the repository

```powershell
git clone https://github.com/kalyanasundar66/Week5_Day4_FirstHalf-Task-2-Errors-and-CORS.git
```

### 2. Navigate to the project directory

```powershell
cd Week5_Day4_FirstHalf-Task-2-Errors-and-CORS
```

### 3. Create a virtual environment

```powershell
py -3.11 -m venv .venv
```

### 4. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 6. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 7. Verify installed packages

```powershell
python -m pip list
```

## Running the Application

Start the FastAPI application:

```powershell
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
  "request_id": "unique-request-id"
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
  "request_id": "unique-request-id"
}
```

### 3. Upstream LLM Failure – 502

Send the following request:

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
  "request_id": "unique-request-id"
}
```

**Note:** The upstream LLM failure is simulated for this exercise. No external LLM provider is called.

## Global Exception Handling

Centralized exception handlers are implemented in:

```text
app/exceptions.py
```

The application implements three handlers.

### 1. HTTP Exception Handler

```python
http_exception_handler()
```

Handles HTTP exceptions, including:

- 404 – Not Found
- 405 – Method Not Allowed
- 413 – Payload Too Large
- 502 – Bad Gateway

It returns a consistent JSON response containing the error code, detail and request ID.

### 2. Request Validation Exception Handler

```python
validation_exception_handler()
```

Handles FastAPI request validation errors.

For example, an empty message triggers HTTP 422.

The response uses the same standard error structure.

### 3. Global Exception Handler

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
- Error details.
- Unique request ID.

## CORS Configuration

CORS is configured using Starlette's `CORSMiddleware` in:

```text
app/main.py
```

### Allowed Origins

The application permits only these two frontend origins:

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

### CORS and Request Logging Middleware Configuration

The complete FastAPI application is wrapped with CORS middleware, and the request logging middleware wraps the CORS middleware.

```python
app = RequestLoggingMiddleware(
    CORSMiddleware(
        app=api,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Authorization"],
    )
)
```

### Middleware Execution Order

The middleware execution order is:

```text
Incoming HTTP Request
        |
        v
RequestLoggingMiddleware
        |
        v
CORSMiddleware
        |
        v
FastAPI Application
        |
        v
Routes and Exception Handlers
        |
        v
Outgoing HTTP Response
```

**Why this order matters:**

1. `RequestLoggingMiddleware` wraps `CORSMiddleware`, allowing the request logger to observe CORS preflight requests.
2. The outer logging middleware adds the `X-Request-ID` response header, including on unexpected 500 responses.

This arrangement ensures that CORS preflight requests are logged rather than being answered before the logging middleware receives them.

### Why not use `allow_origins=["*"]` with credentials?

1. With credentials, Starlette's "*" can echo back any caller's origin, so the browser accepts it.
2. A malicious site could then send a logged-in user's cookies (where cookie rules permit) and read the responses.

Explicit origin allowlists provide better control over which frontend applications can access the API.

## Browser-Based CORS Testing

Two HTML pages are provided inside the `static` directory.

### 1. Allowed Origin Testing – Port 3000

Start the frontend test server in a separate terminal:

```powershell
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

### 2. Second Allowed Origin Testing – Port 5500

Start:

```powershell
python -m http.server 5500 --directory static
```

Open:

```text
http://localhost:5500/allowed.html
```

Click the **Test FastAPI** button.

Expected result:

```text
SUCCESS: CORS request allowed
```

### 3. Blocked Origin Testing – Port 8080

Start:

```powershell
python -m http.server 8080 --directory static
```

Open:

```text
http://localhost:8080/blocked.html
```

Click the **Test FastAPI** button.

Expected browser output:

```text
BLOCKED: Browser CORS error
Failed to fetch
```

Open Chrome Developer Tools using `F12` and select the Console tab.

The browser displays an error similar to:

```text
Access to fetch at 'http://127.0.0.1:8000/'
from origin 'http://localhost:8080'
has been blocked by CORS policy:
No 'Access-Control-Allow-Origin' header is present
on the requested resource.
```

The browser prevents JavaScript from reading the cross-origin response because `http://localhost:8080` is not included in the allowed-origin list.

**Important:** CORS is enforced by the browser. A blocked cross-origin response does not necessarily mean that the server rejected the HTTP request.

## Structured JSON Logging

Structured JSON logging is implemented in:

```text
app/logger.py
```

Request logging middleware is implemented in:

```text
app/middleware.py
```

The application records structured information about HTTP requests.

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
  "timestamp": "2026-12-31T07:41:26.799142+00:00",
  "level": "INFO",
  "logger": "errors_and_cors",
  "message": "HTTP request completed",
  "request_id": "1378770aed25",
  "method": "GET",
  "path": "/sessions/unknown",
  "status_code": 404,
  "duration_ms": 2.99
}
```

### Request ID

Each request receives a unique request ID.

The request ID is also returned through the:

```http
X-Request-ID
```

response header.

### CORS Preflight Logging

CORS preflight requests use the HTTP `OPTIONS` method.

Because `RequestLoggingMiddleware` wraps `CORSMiddleware`, preflight requests pass through the logging middleware before CORS processes them.

This allows the application to log preflight requests and attach request IDs to their responses.

## API Testing

### 1. Root Endpoint

```http
GET /
```

Expected status:

```text
200 OK
```

### 2. Get Session

```http
GET /sessions/session-1
```

Expected status:

```text
200 OK
```

### 3. Chat Endpoint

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
  "message": "Hello FastAPI"
}
```

## Automated Testing

Run the complete test suite:

```powershell
python -m pytest -v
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

### Previously Verified Test Results

**Execution Environment:**

```text
Platform: Windows
Python: 3.11.9
Pytest: 9.2.0
FastAPI: 0.170.8
HTTPX: 0.29.0
```

The seven tests passed before the latest middleware-order adjustment.

**Important:** Rerun the test suite after the middleware-order change to verify the final implementation.

## Evidence and Screenshots

The `screenshots` directory contains the following project evidence:

| Screenshot | Description |
|---|---|
| 01_allowed_cors_3000.png | Successful allowed-origin browser request |
| 02_blocked_cors_8080.png | Actual Chrome Console CORS policy error for blocked origin |
| 03_http_exceptions.png | HTTP 404, 413 and 502 responses |
| 04_pytest_results.png | Seven successful pytest cases |
| 05_json_logging.png | Structured JSON logging output |
| 06_cors_headers.png | CORS headers for permitted origins |

## Key Concepts Learned

1. HTTPException and custom HTTP status codes.
2. FastAPI global exception handlers.
3. Consistent JSON error responses.
4. Request validation error handling.
5. Unexpected server error handling.
6. Request IDs and request tracing.
7. CORS middleware configuration.
8. Middleware execution order.
9. CORS preflight request handling.
10. Browser same-origin policy.
11. Allowed and blocked cross-origin requests.
12. Structured JSON logging.
13. Automated API testing using pytest.
14. Middleware-based request monitoring.

## Future Improvements

- Integrate a real LLM provider and handle actual upstream failures.
- Add persistent session storage.
- Add request-body size limits at middleware or server level.
- Add structured logging to rotating log files.
- Add authentication and authorization.
- Add tests specifically for CORS preflight logging and request ID headers.
- Introduce more comprehensive integration and browser automation tests.

## Author

**Kalyana Sundar**

GitHub: [@kalyanasundar66](https://github.com/kalyanasundar66)

## Repository

[Week 5 Day 4 – First Half – Task 2: Errors and CORS](https://github.com/kalyanasundar66/Week5_Day4_FirstHalf-Task-2-Errors-and-CORS)

---

**Project Status:** Middleware logging order updated. Final automated verification is pending.

**Concepts:** HTTPException | Global Exception Handling | CORS | Middleware Ordering | Preflight Logging | Request IDs | Structured JSON Logging | FastAPI | Pytest