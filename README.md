# 🤖 AI Customer Support System

An intelligent customer support platform powered by multiple LLM providers (OpenAI & Groq). Built with a **FastAPI** backend and a planned real-time chat frontend.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [API Endpoints](#api-endpoints)
- [Running Tests](#running-tests)
- [Roadmap](#roadmap)
- [License](#license)

---

## Overview

This system provides an AI-powered customer support experience by routing customer messages through intelligent agents backed by large language models. It supports **multiple LLM providers** (OpenAI and Groq) through a unified gateway, allowing flexible model selection and easy provider switching.

### Key Features

- **Multi-Provider LLM Gateway** — Seamlessly switch between OpenAI and Groq models through a single, unified interface.
- **Intelligent Agent Pipeline** — Modular agent architecture with intent classification, sentiment analysis, and text preprocessing.
- **Conversation Management** — Planned stateful conversation tracking with persistence.
- **FastAPI Backend** — High-performance async Python API with auto-generated OpenAPI documentation.
- **Extensible Design** — Clean separation of concerns makes it easy to add new providers, agents, or features.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   Frontend (Planned)                │
│            Chat Widget · WebSocket · UI             │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│                  FastAPI Backend                     │
│                                                     │
│  ┌─────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  API     │  │  Conversation│  │   Agents      │  │
│  │  Routes  │→ │  Manager     │→ │  Pipeline     │  │
│  └─────────┘  └──────────────┘  └───────┬───────┘  │
│                                         │           │
│  ┌──────────────────────────────────────┘           │
│  │                                                  │
│  ▼                                                  │
│  ┌─────────────────────────────────────────────┐    │
│  │            LLM Gateway                      │    │
│  │   ┌──────────┐       ┌──────────┐           │    │
│  │   │  OpenAI  │       │   Groq   │           │    │
│  │   └──────────┘       └──────────┘           │    │
│  └─────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────┘
```

---

## Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| **Python 3.11+** | Core language |
| **FastAPI** | Web framework & API |
| **Uvicorn** | ASGI server |
| **Pydantic** | Data validation & settings |
| **OpenAI SDK** | OpenAI API integration |
| **Groq SDK** | Groq API integration |
| **HTTPX** | Async HTTP client |

### Development Tools
| Tool | Purpose |
|---|---|
| **uv** | Package & project manager |
| **pytest** | Testing framework |
| **mypy** | Static type checking |
| **ruff** | Linting & formatting |

---

## Project Structure

```
ai-customer-support-system/
├── backend/
│   ├── scripts/
│   │   └── smoke_test_llms.py      # Manual LLM provider smoke test
│   ├── src/
│   │   └── ai_customer_support_system/
│   │       ├── agents/
│   │       │   ├── intent_classifier.py   # Customer intent detection
│   │       │   ├── sentiment_analyzer.py  # Sentiment analysis
│   │       │   └── text_utils.py          # Text normalization & matching
│   │       ├── api/
│   │       │   └── chat.py               # Chat API routes (planned)
│   │       ├── conversation/
│   │       │   ├── manager.py            # Conversation flow orchestration
│   │       │   ├── models.py             # Data models
│   │       │   └── store.py              # Persistence layer
│   │       ├── config.py                 # Centralized settings
│   │       ├── llm_gateway.py            # Multi-provider LLM interface
│   │       └── main.py                   # FastAPI app & health endpoint
│   ├── tests/
│   │   ├── test_chat.py
│   │   └── test_health.py
│   ├── .env.example                      # Example environment variables
│   └── pyproject.toml                    # Python project configuration
├── frontend/                             # Planned chat UI
├── explanation.md                        # Detailed code explanation
├── LICENSE
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3.11** or higher
- **[uv](https://docs.astral.sh/uv/)** package manager
- An API key for **OpenAI** and/or **Groq**

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/azharyy/ai-customer-support-system.git
   cd ai-customer-support-system
   ```

2. **Install dependencies:**
   ```bash
   cd backend
   uv sync
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `backend/.env` and add your API keys:
   ```env
   OPENAI_API_KEY=sk-your-openai-key
   GROQ_API_KEY=gsk_your-groq-key
   ```

4. **Run the server:**
   ```bash
   uv run uvicorn ai_customer_support_system.main:app --reload
   ```

5. **Verify it's running:**
   ```bash
   curl http://localhost:8000/health
   ```

---

## Configuration

All configuration is managed through environment variables (loaded from `backend/.env`):

| Variable | Description | Default |
|---|---|---|
| `APP_NAME` | Display name for the API | `AI Customer Support System` |
| `ENVIRONMENT` | Runtime environment | `development` |
| `OPENAI_API_KEY` | OpenAI API key | — |
| `GROQ_API_KEY` | Groq API key | — |
| `OPENAI_MODEL` | OpenAI model name | `gpt-5.4-mini` |
| `GROQ_MODEL` | Groq model name | `llama-3.3-70b-versatile` |

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check — returns app status, name, and environment |

> More endpoints (chat, conversations) are planned and will be documented as they're implemented.

---

## Running Tests

```bash
cd backend
uv run pytest
```

### Smoke Test (LLM Providers)

To verify your API keys and provider connectivity:

```bash
cd backend
uv run python scripts/smoke_test_llms.py
```

> ⚠️ This script calls real external APIs and will consume API credits.

---

## Roadmap

- [x] FastAPI backend setup with health endpoint
- [x] Multi-provider LLM gateway (OpenAI + Groq)
- [x] Text normalization and phrase matching utilities
- [x] LLM smoke test script
- [ ] Intent classification agent
- [ ] Sentiment analysis agent
- [ ] Chat API endpoints
- [ ] Conversation state management & persistence
- [ ] Frontend chat widget with WebSocket support
- [ ] Human escalation flow
- [ ] Database integration
- [ ] Authentication & rate limiting
- [ ] Deployment configuration

---

## License

This project is licensed under the terms of the [LICENSE](LICENSE) file.

---

<p align="center">Built by <a href="https://github.com/azharyy">Youssef Yasser</a></p>
