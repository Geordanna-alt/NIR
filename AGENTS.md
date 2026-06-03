# AGENTS.md

## Project Overview

NIR is an AI-agent platform for automated generation of Russian educational program documentation (РПД — Рабочая программа дисциплины). It is a research/thesis project (Научно-исследовательская работа) that uses LLM + RAG + Multi-Agent architecture to produce structured academic documents from regulatory sources, templates, and lecture materials.

The system takes a discipline name or topic and generates:
- Паспорт образовательной программы (program passport)
- Рабочая программа дисциплины (РПД — primary output)
- Методические материалы (methodological guidelines)
- Лекционный курс (lecture course)
- Практические задания и лабораторные (labs and practice tasks)
- Критерии оценивания (assessment criteria)
- Презентации лекций в формате PPTX

All output documents are in Russian. Code, comments, and docstrings are in English unless explicitly requested otherwise.

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.13 |
| Backend | FastAPI + Uvicorn |
| RAG | LlamaIndex |
| Vector DB | Qdrant |
| Embeddings | HuggingFace (intfloat/multilingual-e5-small, 384d) |
| LLM | Ollama (Qwen2.5 primary, Llama 3 fallback) |
| Agents | LangGraph |
| Export | python-docx, python-pptx |
| Config | pydantic-settings + .env |
| Validation | Pydantic v2 |
| Infra | Docker Compose (Qdrant + app + Ollama) |
| Linting | ruff |
| Testing | pytest |

## Project Structure

```
nir/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app factory + lifespan
│   ├── config.py               # pydantic-settings (all config from .env)
│   ├── logging_config.py       # Structured logging setup
│   ├── api/
│   │   ├── __init__.py
│   │   ├── router.py           # v1 router aggregation
│   │   └── endpoints/
│   │       ├── __init__.py
│   │       ├── health.py       # GET /health
│   │       ├── generation.py   # POST /generate endpoints
│   │       └── rag.py          # POST /rag endpoints
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base.py             # Base agent interface
│   │   ├── orchestrator.py     # LangGraph orchestrator
│   │   ├── normative.py        # ФГОС regulatory agent
│   │   ├── passport.py         # Program passport agent
│   │   ├── rpd.py              # РПД generation agent
│   │   ├── methods.py          # Methodological materials agent
│   │   ├── lecture.py          # Lecture course agent
│   │   ├── practice.py         # Practice/lab agent
│   │   └── qa.py               # QA/validation agent
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── loader.py           # DOCX/PDF/PPTX loaders
│   │   ├── chunker.py          # Chunking strategies
│   │   ├── vectorstore.py      # Qdrant manager
│   │   ├── embeddings.py       # Embedding model factory
│   │   └── pipeline.py          # Ingest/retrieve orchestration
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── program.py           # EducationalProgram, DisciplinePassport
│   │   ├── competency.py        # Competency, LearningOutcome
│   │   ├── content.py           # Lecture, Practice, LabWork
│   │   ├── assessment.py        # AssessmentCriteria
│   │   └── generation.py        # GenerationRequest/Response
│   ├── exporters/
│   │   ├── __init__.py
│   │   ├── docx_exporter.py
│   │   └── pptx_exporter.py
│   ├── prompts/
│   │   ├── __init__.py
│   │   └── templates/           # Prompt template files
│   └── services/
│       ├── __init__.py
│       └── generation_service.py
├── data/                        # Source documents (fgos/, lectures/, passports/, practices/, templates/)
├── scripts/                     # CLI utilities
│   └── ingest_cli.py           # Document ingestion command
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_api/
│   ├── test_rag/
│   └── test_agents/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── requirements.txt             # Legacy, will be deprecated
├── .env.example
├── .gitignore
├── main.py                     # Thin CLI entrypoint
└── readme.md                    # Russian project description
```

## Setup & Run Commands

```bash
# Install dependencies
uv sync
# or: pip install -e ".[dev]"

# Start infrastructure
docker compose up -d qdrant ollama

# Run development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run Streamlit frontend
streamlit run app/frontend.py

# Ingest documents into Qdrant
python scripts/ingest_cli.py

# Run tests
pytest

# Lint
ruff check .
ruff format .

# Type check
mypy app/
```

## Coding Conventions

- **No comments in code** unless explicitly requested
- **Type hints** on all function signatures
- **Pydantic v2** models for all data schemas (use `model_config = ConfigDict(...)` not `class Config`)
- **Async** for all FastAPI endpoints and I/O-bound operations
- **Config via `app/config.py`** using pydantic-settings, never hardcoded values
- **Environment variables** loaded from `.env` via `Settings`, never read `os.environ` directly
- **.env file** must never be committed to git
- **Russian** in output documents, prompts, and generated content; **English** in code, variable names, docstrings, and commit messages
- **snake_case** for files and variables, **PascalCase** for classes
- **One module per concern** — don't put unrelated logic in the same file
- **Prefer `pathlib.Path`** over `os.path`
- **Prefer f-strings** over `.format()` or `%`
- **Prefer `async` sessions** for external service calls (Qdrant, Ollama)
- **Error handling**: use custom exceptions in `app/exceptions.py` or raise built-in exceptions with context

## Architecture Decisions

### Agent Orchestration (LangGraph)
- Use `StateGraph` from LangGraph for the generation pipeline
- State flows through: Input → NormativeAgent → PassportAgent → RPDAgent → MethodsAgent → (QA validation loop) → Output
- Each agent receives shared state and appends its output
- QA agent can loop back if validation fails (max 3 retries)

### RAG Pipeline
- Single Qdrant collection (`education_docs`) with metadata filtering by document type (`fgos`, `lecture`, `passport`, `practice`, `template`)
- Semantic chunking (SemanticSplitterNodeParser) as default
- Structure-aware chunking for ФГОС documents (competency-based)
- Question-based chunking for ФОС (assessment materials)
- All documents tagged with `source` and `doc_type` metadata

### LLM Configuration
- Provider system in `app/llm/` package with pluggable providers:
  - `OllamaProvider` — local via Ollama API (primary default: Qwen2.5, fallback: Llama 3)
  - `OpenAIProvider` — OpenAI-compatible API (works with OpenAI, YandexGPT, GigaChat, etc.)
- Provider selection via `LLM_PROVIDER` env var (`ollama` or `openai`)
- Temperature, top_p, and max_tokens configurable per agent via settings
- Each provider records metrics (latency, tokens, success/failure) via `LLMMetrics`

### Embedding Model
- `intfloat/multilingual-e5-small` (384 dimensions)
- Lazy initialization with singleton pattern
- Shared across ingest and retrieval pipelines

### Export
- DOCX generation uses `python-docx` with template files from `data/templates/`
- PPTX generation uses `python-pptx`
- Each exporter takes a Pydantic schema model and returns bytes or writes to file

## Key File Locations

| Purpose | File |
|---|---|
| Config & settings | `app/config.py` |
| FastAPI entrypoint | `app/main.py` |
| API routes | `app/api/router.py` |
| RAG pipeline | `app/rag/pipeline.py` |
| Qdrant manager | `app/rag/vectorstore.py` |
| Document loaders | `app/rag/loader.py` |
| Chunking strategies | `app/rag/chunker.py` |
| Embedding factory | `app/rag/embeddings.py` |
| Agent orchestrator | `app/agents/orchestrator.py` |
| Base agent | `app/agents/base.py` |
| Normative agent | `app/agents/normative.py` |
| РПД agent | `app/agents/rpd.py` |
| Domain schemas | `app/schemas/program.py` |
| Generation API contracts | `app/schemas/generation.py` |
| Prompt templates | `app/prompts/templates/` |
| DOCX exporter | `app/exporters/docx_exporter.py` |
| Source data | `data/` |

## Git Conventions

- Commit messages: short, imperative English (e.g., "add RPD generation agent", "fix chunking strategy")
- `.env` must never be committed
- `venv/`, `__pycache__/`, `qdrant_storage/`, `*.egg-info` must stay in `.gitignore`
- Large data files (PDFs, DOCX) in `data/` are tracked in git since they are source documents for the project

## Docker Infrastructure

- `docker-compose.yml` defines three services: `qdrant` (port 6333), `ollama` (port 11434), `app` (port 8000)
- Qdrant data persisted via named volume `qdrant_storage`
- Ollama models pulled on first start via `ollama pull qwen2.5`
- App service builds from `Dockerfile` using Python 3.13 slim