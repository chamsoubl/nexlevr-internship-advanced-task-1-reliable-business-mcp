# Nexlevr Internship – Advanced Task 1: Reliable MCP Server for a Business

**Organization:** Nexlevr  
**Internship Track:** Advanced  
**Task:** 1 of 2 – Reliable MCP Server for a Business  
**Project:** HYFUX MIXBAR Business MCP Server  
**Developer:** Chems Eddine Blada  
**Business:** HYFUX MIXBAR  
**Website:** https://hyfux-mixbar.vercel.app

## 1. Project Overview

This project implements a read-only Model Context Protocol (MCP) server for accessing business information and product catalog data.

The server is designed for HYFUX MIXBAR and uses SQLite as its local business data source.

Instead of allowing an AI application to access or modify the database directly, the MCP server exposes specific tools that allow it to retrieve business information, search products, list categories, and inspect individual products.

The project focuses on input validation, rate limiting, logging, and secure read-only database access.

The project uses:

Python for the server implementation.  
MCP Python SDK to expose business tools.  
SQLite to store business and product information.  
Input validation to check incoming requests.  
Rate limiting to prevent excessive requests.  
Python Logging to monitor tool execution and errors.  
Pytest to test the implementation.

## 2. Project Objectives

The main objectives of this task are to:

Build a read-only MCP server for a business data source.  
Connect the server to a local SQLite database.  
Expose business information through MCP tools.  
Validate incoming tool parameters.  
Protect database queries against SQL injection.  
Implement request rate limiting.  
Add logging and error handling.  
Test the server and its main components.  
Review the implementation and identify possible improvements.

## 3. Architecture

The application follows this workflow:

Business information and product data are stored in SQLite.  
The MCP server connects to the database using read-only connections.  
An MCP-compatible client sends a request to the server.  
The server validates the requested tool and its parameters.  
The rate limiter checks whether the request is allowed.  
The database module executes the requested read-only query.  
The result is returned to the MCP client.  
The execution result and duration are recorded in the logs.

```text
          MCP Client
              |
              v
          MCP Server
              |
              v
       Input Validation
              |
              v
        Rate Limiter
              |
              v
        Database Module
              |
              v
        SQLite Database
              |
              v
        Business Data

       Logging and Monitoring
       ----------------------
       Tool execution
       Errors and failures
       Rate-limit rejections
       Execution duration
```

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| MCP Python SDK | MCP server implementation |
| SQLite | Business data storage |
| Pytest | Automated testing |
| Python Logging | Execution monitoring |
| RotatingFileHandler | Log rotation |

## 5. Project Structure

```text
nexlevr-internship-advanced-task-1-reliable-business-mcp/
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
├── CODE_REVIEW.md
├── pyproject.toml
├── README.md
└── uv.lock
```

## 6. Business Data

The project uses HYFUX MIXBAR as its example business.

SQLite stores the business information and product catalog.

The original product data is stored in:

`data/menu.json`

The database is generated locally at:

`data/business.db`

The database contains two main tables:

**business**

Stores the business information.

**products**

Stores the product catalog and related product information.

### Database Access

The server uses SQLite read-only connections.

It also enables:

`PRAGMA query_only = ON`

This prevents database modification through the server's database connections.

## 7. Available MCP Tools

The server exposes five read-only MCP tools:

| Tool | Description |
|---|---|
| `get_business_info` | Retrieves business information. |
| `get_product` | Retrieves a product using its UUID. |
| `list_products` | Lists products with optional category and orderability filters. |
| `search_products` | Searches products by name, description, or category. |
| `list_categories` | Returns available product categories. |

### Search and Filtering

The server supports:

Searching products by name, description, or category.  
Filtering products by category.  
Filtering products by orderability.  
Limiting the number of returned products.  
Case-insensitive and whitespace-tolerant searching and category filtering.

## 8. Input Validation and Security

The server validates incoming parameters before performing database operations.

**Product ID Validation**

Uses UUID validation to ensure that product identifiers have a valid format.

**Search Validation**

Checks that search terms are not empty and do not exceed the allowed length.

**Category Validation**

Validates category input and normalizes whitespace.

**Result Limit Validation**

Restricts the requested number of products to the supported range.

**SQL Injection Protection**

Uses parameterized SQL queries instead of directly inserting user input into SQL statements.

**Read-Only Database Access**

Uses read-only SQLite connections and query-only mode to prevent write operations through the server.

## 9. Rate Limiting

The project implements a thread-safe sliding-window rate limiter.

The current configuration allows:

| Setting | Value |
|---|---|
| Maximum requests | 30 |
| Time window | 60 seconds |
| Algorithm | Sliding Window |
| Thread safety | Enabled |

The rate limiter tracks incoming requests and rejects requests that exceed the configured limit.

It also calculates the retry-after time when a request is rejected.

The implementation uses an in-memory request history, so the rate limit resets when the server restarts.

## 10. Logging and Monitoring

The project uses Python's logging module to monitor server activity.

The logging system records:

Tool execution start.  
Successful tool execution.  
Rate-limit rejections.  
Unexpected errors.  
Execution duration.

### Log Configuration

The project uses a rotating file handler.

| Setting | Value |
|---|---|
| Maximum log file size | 1 MB |
| Backup files | 3 |
| Output | Log file and stderr |

Logging is configured to use stderr for console output so that it does not interfere with MCP stdio communication.

## 11. Installation and Setup

### Prerequisites

Python 3.11 or newer.  
Git (optional, for repository management).

### Step 1: Clone the Repository

```bash
git clone https://github.com/chamsoubl/nexlevr-internship-advanced-task-1-reliable-business-mcp.git
cd nexlevr-internship-advanced-task-1-reliable-business-mcp
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
python -m pip install -e ".[dev]"
```

### Step 4: Create the Database

```bash
python scripts/create_database.py
```

### Step 5: Import the Product Catalog

```bash
python scripts/seed_database.py
```

The database will be generated locally at `data/business.db`.

**Note:** Running the seed script replaces the existing product records with the contents of `data/menu.json`.

## 12. Running the MCP Server

Start the server from the project root:

```bash
python -m business_mcp.server
```

The server uses the standard input/output (stdio) transport.

It can be connected to an MCP-compatible client configured to launch the Python module from the project directory.

## 13. Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
pytest -v
```

The tests cover:

Database operations and product retrieval.  
Input validation and search behavior.  
Read-only database restrictions.  
Rate-limiting behavior.  
MCP server tool execution.  
Logging and error handling.

**Latest recorded test result:** 42 tests passed.

## 14. Code Review

A separate code review document is included in the repository.

`CODE_REVIEW.md`

It evaluates the implementation, identifies current limitations, and describes proposed technical improvements.

## 15. Conclusion

This project demonstrates the development of a read-only MCP server connected to a business data source.

By combining SQLite, the MCP Python SDK, input validation, sliding-window rate limiting, and structured logging, the server provides a foundation for reliable business data access through MCP.

The implementation addresses the main requirements of the Nexlevr Advanced Internship quest: building a validated, rate-limited, and logged read-only MCP server, followed by a review of the code and its possible improvements.

Developed as part of the Nexlevr Advanced Internship Program – Task 1 of 2.