# 🧭 DataPilot AI

**Ask your data questions in plain English.** DataPilot AI is a multi-agent system built with LangGraph that turns natural-language requests into safe, read-only SQL answers, or into ETL jobs that extract, transform and save data.

![Python](https://img.shields.io/badge/python-3.12+-blue) ![LangGraph](https://img.shields.io/badge/LangGraph-multi--agent-purple) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791) ![Tests](https://img.shields.io/badge/tests-pytest-green) ![Cost](https://img.shields.io/badge/cost-100%25%20free-brightgreen)

## ⚡ Quick Start

```bash
cp .env.example .env          # add your FREE Groq key (console.groq.com/keys)
docker compose up -d db       # start PostgreSQL
pip install -r requirements.txt
python feed_db.py             # create tables + load the sample ride-hailing data
python main.py                # start chatting
```

Try requests like:
- *"Which 5 cities have the most completed rides?"* → routed to the **SQL agent**
- *"Extract https://pokeapi.co/api/v2/pokemon and save it as CSV in data/extract"* → routed to the **ETL agent**

## 💸 100% Free Stack

Nothing in this project needs a paid subscription or a credit card.

| Need | What is used | Cost |
|------|--------------|------|
| LLMs (default) | [Groq](https://console.groq.com) free tier: GPT-OSS 20B and GPT-OSS 120B (open-weight models) | Free, no card. Rate-limited: past the limit Groq returns a "429 Too Many Requests" error, never a charge |
| LLMs (offline option) | [Ollama](https://ollama.com) running open-source models on your own machine | Free, no key, no limits |
| Agent framework | LangChain, LangGraph | Open-source (MIT) |
| Database | PostgreSQL | Open-source |
| Data processing | Pandas, PyArrow | Open-source |
| Sample API | [PokéAPI](https://pokeapi.co) | Free, no key |
| Containers | Docker Engine / Docker Compose (or Podman) | Free. Docker *Desktop* is free for personal use, education and small companies |
| CI | GitHub Actions | Free for public repos; private repos get free monthly minutes |
| Dev tools | pytest, ruff, uv | Open-source |

## 🎥 Reference Tutorial
This project builds on the approach shown in: https://youtu.be/7yOmi4IX-Rs?si=_NGAHOomEPocRoqt

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Usage](#usage)
- [Agent Descriptions](#agent-descriptions)
- [Data Models](#data-models)
- [Examples](#examples)
- [Security Features](#security-features)
- [Testing & CI](#testing--ci)
- [Changelog](#changelog)
- [Contributing](#contributing)

---

## 🎯 Overview

**DataPilot AI** is an intelligent system that processes natural language queries and routes them to specialized agents for execution. The main agent acts as an intelligent router that understands user intent and delegates tasks to either the **SQL Analyst Agent** (for database queries) or the **ETL Analyst Agent** (for data extraction and transformation operations).

This project showcases modern AI engineering practices including:
- Multi-agent orchestration with LangGraph
- Intelligent routing based on natural language understanding
- Safety validation for SQL queries
- Tool-based agent architecture
- Dynamic LLM selection based on task complexity
- Defense-in-depth safety: rule-based SQL guard + LLM judge + read-only database transactions
- Offline test suite, linting, Docker and CI ready

---

## 🏗️ Architecture

The system follows a hierarchical agent architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                  DataPilot Router Agent                     │
│         Routes user queries to appropriate sub-agents       │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
         ▼                       ▼
    ┌──────────────┐        ┌──────────────┐
    │ SQL Analyst  │        │ ETL Analyst  │
    │   Agent      │        │   Agent      │
    └──────────────┘        └──────────────┘
         │                       │
         ├─► Query Curation      ├─► Extract Load
         ├─► Schema Context      ├─► Transform Load
         ├─► SQL Generation      └─► Code Execution
         ├─► Safety Validation (rule guard + LLM judge)
         ├─► Read-only Query Execution
         └─► Answer Generation   
```

### State Flow

1. **User Input** → Natural language query
2. **Router Node** → Classifies query as SQL or ETL
3. **Agent Dispatch** → Routes to appropriate sub-agent
4. **Processing** → Each agent processes the task
5. **Output** → Returns structured result to user

---

## ✨ Features

### Core Capabilities

- **Intelligent Query Routing**: Automatically classifies user queries as SQL or ETL operations
- **SQL Analysis Agent**:
  - Natural language to SQL query conversion
  - Automatic schema context gathering
  - SQL safety validation (prevents harmful operations)
  - Query execution on PostgreSQL database
  - Intelligent query refinement

- **ETL Agent**:
  - API data extraction (JSON to structured formats)
  - Data transformation using Pandas
  - Multi-format support (CSV, JSON, Parquet)
  - Dynamic code generation based on user requirements
  - Safe code execution

- **Multi-LLM Support (free)**:
  - Low-complexity tasks: `openai/gpt-oss-20b` (fastest)
  - Medium-complexity tasks (SQL writing, SQL review): `openai/gpt-oss-120b`
  - High-complexity tasks, routing and tool calling: `openai/gpt-oss-120b` (open-weight)
  - Switch everything to local models with one setting: `LLM_PROVIDER=ollama`

- **Safety & Validation**:
  - SQL query safety checking
  - Protection against database modifications (INSERT, UPDATE, DELETE, DROP, etc.)
  - Input validation and sanitization
  - Structured output validation using Pydantic

---

## 📦 Prerequisites

- Python 3.12+
- PostgreSQL database (for SQL operations)
- A free Groq API key from https://console.groq.com/keys (no credit card), **or** [Ollama](https://ollama.com) installed locally
- Virtual environment (recommended)

---

## 🚀 Installation

### 1. Clone and Setup Project

```bash
cd DataPilot-AI
python -m venv .venv

# Activate virtual environment
# On Windows:
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
uv pip install -r requirements.txt
# or
pip install -e .
```

This installs:
- **langchain**: Core LLM framework
- **langgraph**: Multi-agent orchestration
- **langchain-groq**: Groq integration (free tier)
- **langchain-ollama**: Local open-source models
- **pandas**: Data processing
- **psycopg2**: PostgreSQL driver
- **pydantic**: Data validation
- **python-dotenv**: Environment configuration
- **requests**: API calls for data extraction

### 3. Environment Configuration

Copy the template and fill in your keys:

```bash
cp .env.example .env
```

```env
# LLM Configuration (free)
LLM_PROVIDER=groq
GROQ_API_KEY=your_free_groq_api_key

# Database Configuration
host=localhost
port=5432
user=postgres
password=your_password
database=postgres

# Optional: model per complexity tier (no code change needed)
LLM_MODEL_LOW=openai/gpt-oss-20b
LLM_MODEL_MEDIUM=openai/gpt-oss-120b
LLM_MODEL_HIGH=openai/gpt-oss-120b
LLM_MODEL_AGENT=openai/gpt-oss-120b
```

**No internet / no key?** Install [Ollama](https://ollama.com), run `ollama pull llama3.1:8b`, and set `LLM_PROVIDER=ollama`.

See `.env.example` for every setting, including safety time limits and log level.

### 4. Start PostgreSQL and Load Sample Data

```bash
docker compose up -d db     # or use your own PostgreSQL
python feed_db.py           # creates users, vehicles, rides, payments, ratings (~60k rows)
```

---

## 📁 Project Structure

```
DataPilot-AI/
├── agents/                          # Agent implementations
│   ├── data_agent.py               # Main router agent
│   ├── sql_analyst.py              # SQL query agent
│   └── etl_analyst.py              # ETL operations agent
│
├── Models/
│   └── schema.py                   # Pydantic schemas for state management
│
├── utils/
│   ├── config.py                   # All settings, read from .env
│   ├── database.py                 # PostgreSQL utilities (read-only execution)
│   ├── etl_tools.py                # ETL toolkit (extract, preview, run code)
│   ├── llm_pick.py                 # LLM selection logic
│   ├── logger.py                   # Consistent logging
│   └── sql_guard.py                # Rule-based SQL safety check
│
├── tests/                           # Offline pytest suite (fake LLMs, stub DB)
├── data/                            # Sample ride-hailing dataset + ETL outputs
│   ├── extract/  transform/
│   └── users / vehicles / rides / payments / ratings .csv
│
├── .github/workflows/ci.yml         # Lint + tests on every push / PR
├── Dockerfile  docker-compose.yml   # Containerised app + PostgreSQL
├── Makefile                         # Common commands (make test, make run, ...)
├── main.py                          # CLI entry point
├── feed_db.py                       # Creates tables and loads the CSVs
├── pyproject.toml  requirements.txt
└── README.md
```

---

## ⚙️ Configuration

### LLM Selection (`utils/llm_pick.py`)

The `pick_llm()` function selects a free model based on task complexity:

```python
from utils.llm_pick import pick_llm

llm_fast = pick_llm("low")         # openai/gpt-oss-20b
llm_balanced = pick_llm("medium")  # openai/gpt-oss-120b
llm_powerful = pick_llm("high")    # openai/gpt-oss-120b
llm_agent = pick_llm("agent")      # routing + tool calling
```

With `LLM_PROVIDER=ollama`, every level uses the local `OLLAMA_MODEL` instead.

### Database Configuration (`utils/database.py`)

```python
from utils.config import get_db_config
from utils.database import DatabaseUtil

db = DatabaseUtil(get_db_config())   # connection details come from .env
schema_info = db.schema_details("public")
```

---

## 💻 Usage

### Running DataPilot AI

**Basic Usage:**

```python
from agents.data_agent import data_agent
from langchain_core.messages import HumanMessage

# Example: Extract data from API
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            I want to extract the data from the API endpoint 
            'https://pokeapi.co/api/v2/pokemon' and save it to 
            data/extract folder in CSV format
        """)
    ],
    "route_response": ""
})

print(response)
```

**SQL Query Example:**

```python
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            Show me the top 5 users with the highest ratings
        """)
    ],
    "route_response": ""
})
```

**ETL Example:**

```python
response = data_agent.invoke({
    "messages": [
        HumanMessage(content="""
            Transform the rides.csv data by filtering only rides 
            with rating > 4.5 and save to data/transform
        """)
    ],
    "route_response": ""
})
```

### Running from Command Line

```bash
# Interactive chat
python main.py

# One request, then exit
python main.py -q "What is the average fare by payment method?"

# Original example (extract the PokéAPI into data/extract)
python main.py --demo

# Run individual agents
python agents/sql_analyst.py
python agents/etl_analyst.py
```

### Running with Docker

```bash
docker compose up -d db
docker compose --profile tools run --rm seed    # load sample data
docker compose --profile tools run --rm app     # interactive chat
```

---

## 🤖 Agent Descriptions

### 1. **Data Agent (Main Router)**
**File:** `agents/data_agent.py`

**Responsibility:** 
- Receives natural language user queries
- Classifies queries as either SQL or ETL operations
- Routes queries to appropriate sub-agents
- Aggregates results and returns to user

**Components:**
- **Router Node**: Uses structured output to classify query intent
- **Conditional Routing**: Routes to SQL or ETL based on classification
- **Graph Orchestration**: Manages workflow using LangGraph

---

### 2. **SQL Analyst Agent**
**File:** `agents/sql_analyst.py`

**Responsibility:**
- Converts natural language queries to SQL
- Handles all database query operations
- Validates query safety
- Executes queries and returns results

**Workflow:**
1. **Query Curation** - Refines user question for clarity
2. **Context Gathering** - Fetches database schema details
3. **Prompt Construction** - Creates detailed context for LLM
4. **SQL Generation** - Generates SQL query using LLM
5. **Safety Check** - Validates query safety
6. **Query Execution** - Executes validated query on database
7. **Answer Generation** - Formats and returns results

**Safety Features:**
- Prevents execution of dangerous commands (INSERT, UPDATE, DELETE, DROP, ALTER)
- Validates query before execution
- Automatic result limiting to 10 rows (unless specified)
- Schema validation against database

---

### 3. **ETL Analyst Agent**
**File:** `agents/etl_analyst.py`

**Responsibility:**
- Handles data extraction from APIs
- Performs data transformation using Pandas
- Manages data loading to various formats
- Executes code safely in controlled environment

**Workflow:**
1. **Tool Binding** - Attaches ETL tools to LLM
2. **User Intent Understanding** - Analyzes transformation requirements
3. **Tool Selection** - Chooses appropriate ETL operation
4. **Code Generation** - Generates Pandas code for transformation
5. **Safe Execution** - Executes generated code in sandboxed environment
6. **Result Reporting** - Returns execution status and generated code

**Supported Tools:**
- **extract_load_tool**: Extract from API → Load to storage
- **transform_load_tool**: Transform data using Pandas → Load result

**Supported Formats:**
- CSV (default)
- JSON (Lines or Records)
- Parquet

---

## 📊 Data Models

### AgentSchema (SQL Agent State)
```python
class AgentSchema(BaseModel):
    messages: List                    # Conversation messages
    user_question: str                # Original user query
    curated_ques: str                 # Refined question
    prompt_query_context: str         # Database context + prompt
    generated_sql_query: str          # Generated SQL
    is_safe: Literal["Yes", "No"]     # Safety validation result
    comments: str                     # Safety check comments
    sql_query_execution_result: str   # Query result
    final_answer: str                 # Final formatted answer
```

### ETLAgentSchema (ETL Agent State)
```python
class ETLAgentSchema(BaseModel):
    messages: List                    # Conversation messages
```

### RouterSchema (Query Classification)
```python
class RouterSchema(BaseModel):
    answer: Literal["sql", "etl"]     # Query classification
    comments: str                     # Reasoning for classification
```

### DataAgentSchema (Main Agent State)
```python
class DataAgentSchema(BaseModel):
    messages: List                    # All conversation messages
    route_response: str               # Router decision (sql/etl)
```

---

## 📚 Examples

### Example 1: Database Query

**User Query:**
```
"Show me the average rating for each vehicle type"
```

**Processing:**
1. Router classifies as SQL query
2. SQL Agent fetches schema
3. Generates: `SELECT vehicle_type, AVG(rating) FROM rides GROUP BY vehicle_type LIMIT 10`
4. Validates safety ✓
5. Executes and returns results

---

### Example 2: Data Extraction

**User Query:**
```
"Extract the data from 'https://pokeapi.co/api/v2/pokemon' and save it as CSV"
```

**Processing:**
1. Router classifies as ETL operation
2. ETL Agent selects extract_load_tool
3. Makes API request to endpoint
4. Normalizes JSON response
5. Saves to `data/extract/extracted_data.csv`

---

### Example 3: Data Transformation

**User Query:**
```
"Transform rides.csv to filter only rides with rating > 4.0 and save as JSON"
```

**Processing:**
1. Router classifies as ETL operation
2. ETL Agent analyzes requirement
3. Generates Pandas code to filter and transform
4. Executes code safely
5. Saves result to `data/transform/` in JSON format

---

## 🔐 Security Features

Generated SQL must pass **three independent layers** before it can touch data:

| Layer | Where | What it does |
|-------|-------|--------------|
| 1. Rule-based guard | `utils/sql_guard.py` | Single statement only, must start with `SELECT`/`WITH`, blocks `INSERT/UPDATE/DELETE/DROP/...`, `SELECT INTO`, data-modifying CTEs and risky functions such as `pg_sleep` |
| 2. LLM judge | `agents/sql_analyst.py` | A second model reviews the query and explains its decision |
| 3. Read-only transaction | `utils/database.py` | Query runs in `READ ONLY` mode with a statement timeout and is always rolled back |

✅ **Isolated Code Execution**
- LLM-generated Pandas code runs in a separate Python process, not inside the agent
- Time limit (`CODE_EXECUTION_TIMEOUT_SEC`) stops runaway code
- Errors are reported back to the agent instead of crashing it

✅ **Environment Security**
- Credentials stored in `.env` (not in code); `.env` is git- and docker-ignored
- Timeouts on outbound API calls
- Docker image runs as a non-root user

---

## 🛠️ Development

### Adding a New Agent

1. Create new agent file in `agents/` directory
2. Define state schema in `Models/schema.py`
3. Implement agent nodes using LangGraph
4. Add routing logic in `data_agent.py`
5. Update documentation

### Extending ETL Tools

Add new tools in `utils/etl_tools.py`:

```python
@tool
def new_tool(param: str) -> str:
    """Tool description"""
    # Implementation
    pass
```

### Customizing LLM Selection

Modify `utils/llm_pick.py` to adjust:
- Model selection criteria
- Temperature and parameters
- Token limits
- Response format

---

## 🧪 Testing & CI

The test suite runs fully offline: LLMs are replaced by scripted fakes and the database by a stub, so no API keys, PostgreSQL or internet are needed.

```bash
pip install pytest ruff
ruff check .      # lint
pytest -q         # 42 tests
```

| Test file | Covers |
|-----------|--------|
| `tests/test_sql_guard.py` | Safe queries pass; destructive, multi-statement and hidden-write queries are blocked |
| `tests/test_etl_tools.py` | Extract to CSV/JSON/Parquet, API errors, file preview, isolated code execution and timeouts |
| `tests/test_agents.py` | Full SQL agent graph (happy path, guard block, judge block) and router decisions |
| `tests/test_config.py` | Environment-based configuration |
| `tests/test_llm_pick.py` | Only free providers (Groq, Ollama) are used, with the right model per tier |

GitHub Actions (`.github/workflows/ci.yml`) runs lint and tests on every push and pull request.

---

## 📝 Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `LLM_PROVIDER` | `groq` (free cloud) or `ollama` (local) | `groq` |
| `GROQ_API_KEY` | Free Groq API key | `gsk_...` |
| `OLLAMA_MODEL` / `OLLAMA_BASE_URL` | Local model and server (Ollama only) | `llama3.1:8b` |
| `host` | PostgreSQL host | `localhost` |
| `port` | PostgreSQL port | `5432` |
| `user` | PostgreSQL user | `postgres` |
| `password` | PostgreSQL password | `your_password` |
| `database` | Database name | `postgres` |
| `DB_SCHEMA` | Schema the SQL agent reads | `public` |
| `LLM_MODEL_LOW` / `_MEDIUM` / `_HIGH` / `_AGENT` | Groq model per complexity tier | `openai/gpt-oss-20b` |
| `SQL_STATEMENT_TIMEOUT_MS` | Max SQL run time | `30000` |
| `CODE_EXECUTION_TIMEOUT_SEC` | Max run time of generated Pandas code | `120` |
| `HTTP_TIMEOUT_SEC` | Timeout for API extraction | `30` |
| `LOG_LEVEL` | Logging detail | `INFO` |

`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` are also accepted.

---

## 🚨 Troubleshooting

### Issue: "Database connection failed"
**Solution:** Verify PostgreSQL is running and credentials in `.env` are correct

### Issue: "API key not found"
**Solution:** Set `GROQ_API_KEY` in `.env` (free from https://console.groq.com/keys), or use `LLM_PROVIDER=ollama`

### Issue: "429 Too Many Requests"
**Solution:** You reached Groq's free-tier rate limit. Nothing is charged; wait a minute, choose a smaller model in `.env`, or switch to `LLM_PROVIDER=ollama`

### Issue: "SQL query unsafe"
**Solution:** The query contains destructive operations. Reformulate as a SELECT query only

### Issue: "Module not found"
**Solution:** Activate virtual environment and reinstall dependencies

---

## 📈 Performance Considerations

- **Query Complexity**: Low complexity queries use faster LLMs
- **Database Optimization**: Add indexes for frequently queried columns
- **API Rate Limiting**: Respect rate limits of external APIs
- **Memory Usage**: Large dataset transformations may require optimization

---

## 📝 Changelog

### v0.3.0
- Replaced paid OpenAI and Anthropic models with **free** options: Groq free tier (default) or local Ollama
- Removed paid-provider SDKs and unused packages (`faker`, `ipython`) from dependencies
- Added optional Ollama service to `docker-compose.yml` for fully offline use

### v0.2.0
- Renamed project to **DataPilot AI**
- **Fixed:** conversation history was duplicated on every graph step (nodes returned the full state into an `add` reducer); nodes now return only what they change
- **Fixed:** importing `utils/database.py` opened a database connection with hard-coded credentials and wrote a file; importing `agents/data_agent.py` made a network call to render a graph image
- **Fixed:** `requirements.txt` was UTF-16 encoded; `requests` was missing from `pyproject.toml`; failed queries returned `None` and broke the agent state
- **Added:** rule-based SQL guard, read-only transactions with timeouts, isolated execution of generated code, central config, logging, CLI, Docker, tests, CI and Makefile

### v0.1.0
- Initial multi-agent router with SQL and ETL analysts

---

## 🤝 Contributing

Contributions are welcome! Please ensure:

1. Code follows existing style
2. All agents have proper documentation
3. New features include state schemas
4. Security implications are considered
5. Tests are added for new functionality (`pytest -q` and `ruff check .` must pass)

---

## 📄 License

This project is part of an AI engineering demonstration.

---

## 👨‍💻 Author & Support

For questions, issues, or suggestions, please refer to the project documentation or reach out to the development team.

---

## 🎓 Learning Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [Groq Documentation](https://console.groq.com/docs)
- [Ollama](https://ollama.com)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)

---

**Last Updated:** December 2026
**Version:** 0.3.0
