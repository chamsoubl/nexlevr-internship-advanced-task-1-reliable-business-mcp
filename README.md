# Nexlevr Internship – Advanced Task 1: Reliable MCP Server for a Business

**Organization:** [Nexlevr](https://github.com/Nexlevr)   
**Internship Track:** Advanced  
**Task:** 1 of 2 – Reliable MCP Server for a Business  
**Project:** HYFUX MIXBAR Business MCP Server    
**Website:** https://hyfux-mixbar.vercel.app

---

## 1. Project Overview

This project implements a reliable, read-only Model Context Protocol (MCP) server for HYFUX MIXBAR, a non-alcoholic drinks business.

The server provides an MCP-compatible interface that allows AI assistants and other MCP clients to retrieve business and product information from a local SQLite database.

The implementation focuses on:

- Exposing business data through MCP tools.
- Validating tool inputs before database operations.
- Preventing database modifications during normal server operation.
- Limiting request frequency to reduce excessive usage.
- Logging tool activity, errors, and execution times.
- Testing the main database, security, observability, and server functionality.

The server is built with Python, the MCP Python SDK, and SQLite.

**Important:** The MCP server accesses the database in read-only mode. The separate setup scripts create and populate the database during initial project setup.

## 2. Project Objectives

The main objectives are:

1. Build a read-only MCP server connected to a business data source.
2. Expose useful business information through clearly defined MCP tools.
3. Validate input parameters before executing database queries.
4. Implement rate limiting to control request frequency.
5. Record tool activity and errors through structured application logging.
6. Protect the database from accidental modifications at runtime.
7. Write automated tests to verify the main components.
8. Document the architecture, setup process, security measures, and known limitations.

## 3. System Architecture

The server follows a layered structure. MCP requests are handled by the server, logged, rate-limited, validated, and then passed to the database module.

```text
             MCP Client
                 |
                 v
          MCP Server (stdio)
                 |
                 v
         Logging Decorator
                 |
                 v
        Shared Rate Limiter
                 |
                 v
          Input Validation
                 |
                 v
          Database Module
                 |
                 v
          SQLite Database
             (Read-Only)
```

### Main Components

| Component | Responsibility |
|---|---|
| `server.py` | Defines the MCP server and registers its tools. |
| `database.py` | Handles read-only SQLite connections and database queries. |
| `security.py` | Implements the sliding-window rate limiter. |
| `observability.py` | Configures logging and records tool execution events. |
| `create_database.py` | Creates the database and its tables during setup. |
| `seed_database.py` | Validates and inserts business and product data during setup. |

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language. |
| MCP Python SDK | Implements the Model Context Protocol server. |
| SQLite | Stores business and product information. |
| `sqlite3` | Provides database connectivity. |
| `threading` | Protects shared rate-limiter state. |
| `time.monotonic()` | Measures elapsed time for rate limiting. |
| Python `logging` | Records application events and errors. |
| `RotatingFileHandler` | Rotates log files when they reach the configured size. |
| `pytest` | Runs automated tests. |
| `uv` / `pip` | Supports Python dependency and environment management. |

## 5. Project Structure

```text
nexlevr-business-mcp/
│
├── data/
│   └── menu.json
│
├── scripts/
│   ├── create_database.py
│   └── seed_database.py
│
├── src/
│   └── business_mcp/
│       ├── __init__.py
│       ├── database.py
│       ├── observability.py
│       ├── security.py
│       └── server.py
│
├── tests/
│   ├── test_database.py
│   ├── test_observability.py
│   ├── test_security.py
│   └── test_server.py
│
├── .gitignore
├── pyproject.toml
├── README.md
├── REVIEW.md
└── uv.lock
```

**Generated locally:**

- `data/business.db` – the SQLite database created and populated by the setup scripts.
- `logs/` – the directory containing the server log and rotated backups.

These generated files are excluded from Git. The `data/menu.json` file contains the source business data used to seed the database.

## 6. Business Data

The server uses HYFUX MIXBAR as its example business data source.

The database contains two main tables:

### Business

Stores the business information, including:

- Business name.
- Currency.

### Products

Stores product information, including fields such as:

- Product ID.
- Product name.
- Description.
- Category.
- Price.
- Order availability.

The database uses DZD as the business currency.

The initial data is defined in `data/menu.json` and inserted into SQLite through the setup scripts.

## 7. Available MCP Tools

The server exposes five read-only MCP tools.

| Tool | Parameters | Description |
|---|---|---|
| `get_business_info` | None | Retrieves the business name and currency. |
| `get_product` | `product_id` | Retrieves one product using its UUID. |
| `list_products` | `category`, `orderable_only`, `limit` | Lists products with optional category and availability filters. |
| `search_products` | `search_term`, `limit` | Searches product names, descriptions, and categories. |
| `list_categories` | None | Retrieves the available unique product categories. |

All five tools return structured output.

**Implementation note:** The public MCP tool is named `get_product`. Its underlying Python function is named `get_product_info`.

## 8. Input Validation and Security

Input validation helps prevent invalid parameters from reaching database queries.

The implementation includes the following checks:

| Input | Validation |
|---|---|
| `product_id` | Must be a valid UUID. |
| `category` | Must be a non-empty string containing alphabetic words and spaces. |
| `search_term` | Must be a non-empty string with a maximum length of 100 characters. |
| `limit` | Must be an integer between 1 and 50. |
| `orderable_only` | Must be a Boolean value. |

Additional database protections include:

- Parameterized SQL queries to avoid directly inserting user input into SQL statements.
- Escaping SQL `LIKE` wildcard characters in search terms.
- Case-insensitive matching for product searches and category filtering.
- SQLite read-only connection mode using `mode=ro`.
- `PRAGMA query_only = ON` to prevent database modifications through runtime connections.
- Proper connection cleanup using `finally` blocks.

The database creation and seeding scripts require write access during setup. This is separate from the read-only runtime behavior of the MCP server.

## 9. Rate Limiting

The project implements a sliding-window rate limiter in `security.py`.

### Configuration

| Setting | Value |
|---|---:|
| Algorithm | Sliding Window |
| Maximum requests | 30 |
| Time window | 60 seconds |
| Storage | In-memory `deque` |
| Thread safety | `threading.Lock` |
| Time measurement | `time.monotonic()` |

The limiter tracks request timestamps and removes expired entries from the current window. When the request limit is reached, it rejects additional requests with a `RateLimitExceeded` exception.

### Important Limitations

- The limiter is shared across all five MCP tools.
- All clients connected to the same server process share the same request quota.
- The request history is stored in memory and resets when the server restarts.
- Separate server instances do not share rate-limit state.
- Rate limiting is checked before tool-level parameter validation, so invalid requests also consume quota.

This implementation is suitable as a basic single-process rate-limiting mechanism, but it does not provide distributed or per-client rate limiting.

## 10. Logging and Monitoring

Logging is implemented in `observability.py`.

The `log_tool_call` decorator records tool execution events.

The server logs:

- Request started.
- Request completed successfully.
- Rate-limit rejection.
- Unexpected exceptions, including exception details.
- Tool execution duration in milliseconds.

### Log Destinations

Logs are written to:

1. **Standard error (`stderr`)** – keeps log messages separate from standard output, which is used by the MCP stdio transport.
2. **Log file (`logs/server.log`)** – stores application logs locally.

### Log Rotation

The file logger uses Python's `RotatingFileHandler` with:

| Setting | Value |
|---|---:|
| Maximum file size | 1,000,000 bytes |
| Backup files | 3 |
| Encoding | UTF-8 |

This prevents the log file from growing indefinitely.

## 11. Installation and Setup

### Requirements

- Python 3.11 or later.
- Git.
- pip.
- A Windows, Linux, or macOS environment.

### Step 1: Clone the Repository

```bash
git clone https://github.com/chamsoubl/nexlevr-internship-advanced-task-1-reliable-business-mcp.git
cd nexlevr-internship-advanced-task-1-reliable-business-mcp
```

### Step 2: Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### Step 4: Create the Database

```powershell
python scripts/create_database.py
```

This creates the SQLite database and its required tables.

### Step 5: Seed the Database

```powershell
python scripts/seed_database.py
```

This reads and validates `data/menu.json`, then inserts the business and product records into the database.

## 12. Running the MCP Server

After completing the installation and database setup, start the server with:

```powershell
python -m business_mcp.server
```

The server uses the MCP standard input/output (`stdio`) transport.

It is designed to communicate with an MCP-compatible client. The server's standard output must remain available for MCP protocol communication; application logs are sent to standard error and the log file.

## 13. Testing

Automated tests are located in the `tests/` directory.

The test suite covers:

- Database operations and validation.
- Rate-limiter behavior.
- Logging and observability.
- MCP tool behavior and server functionality.

Run the tests using:

```powershell
pytest -v
```

**Last recorded local test result:** 42 tests passed.

```text
42 passed
```

This result reflects the recorded test run in the development environment.

## 14. Code Review

A separate code review is provided in [`REVIEW.md`](REVIEW.md).

It documents:

- Implementation strengths.
- Security and reliability limitations.
- Areas that could be improved.
- Recommended future improvements.
- Overall assessment of the project.

## 15. Conclusion

This project delivers a read-only MCP server that exposes HYFUX MIXBAR business information through five structured tools.

It implements input validation, parameterized database queries, SQLite read-only access, a thread-safe sliding-window rate limiter, and application logging with file rotation.

The automated test suite provides coverage for the main components.

The implementation establishes a foundation for a reliable single-process business MCP server. Additional work, particularly authentication, per-client rate limiting, standardized error handling, and integration testing, would be required before using it as a production multi-client service.

---

**[Nexlevr](https://github.com/Nexlevr) Internship – Advanced Track | Task 1 of 2**
