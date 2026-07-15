# AI Customer Support System Explanation

This document explains the code that exists in the project so far, what each
file is for, and what the important variables, classes, and functions do.

## Project Overview

The project is currently an early-stage AI customer support backend with a
planned frontend.

The backend is a Python FastAPI application. Right now it can:

- Load configuration from `backend/.env`.
- Expose a `/health` endpoint.
- Create OpenAI and Groq API clients.
- Send a simple request to OpenAI or Groq through a shared LLM gateway.
- Normalize customer text and check for full-word or full-phrase matches for
  future rule-based agent logic.
- Run a manual smoke test script for the LLM providers.
- Run a basic automated health test.

The frontend folder currently contains a README describing planned customer
chat UI features, but no frontend application code yet.

## Repository Structure

```text
.
|-- .gitignore
|-- README.md
|-- explanation.md
|-- backend
|   |-- .env.example
|   |-- pyproject.toml
|   |-- README.md
|   |-- scripts
|   |   `-- smoke_test_llms.py
|   |-- src
|   |   `-- ai_customer_support_system
|   |       |-- config.py
|   |       |-- llm_gateway.py
|   |       |-- main.py
|   |       |-- agents
|   |       |   |-- intent_classifier.py
|   |       |   |-- sentiment_analyzer.py
|   |       |   `-- text_utils.py
|   |       |-- api
|   |       |   `-- chat.py
|   |       `-- conversation
|   |           |-- manager.py
|   |           |-- models.py
|   |           `-- store.py
|   `-- tests
|       |-- test_chat.py
|       `-- test_health.py
`-- frontend
    `-- README.md
```

Most Python files are still intentionally empty placeholders right now. They
create the future project shape, but they do not contain behavior yet. The
main exception is the shared text utility module in `agents/text_utils.py`.

## Root Files

### `.gitignore`

This file tells Git which files and folders should not be committed.

It ignores:

- Python virtual environments, such as `.venv/` and `backend/.venv/`.
- Python cache files, such as `__pycache__/` and `*.pyc`.
- test and tooling caches, such as `.pytest_cache/`, `.mypy_cache/`, and
  `.ruff_cache/`.
- local secret files, such as `.env` and `backend/.env`.
- editor and OS files, such as `.vscode/` and `.DS_Store`.

The important security detail is that `backend/.env` is ignored, because it can
contain real API keys.

### `README.md`

The root README currently exists but is empty.

## Backend Configuration

### `backend/.env.example`

This is the safe example configuration file. It shows which environment
variables the backend expects without storing real secrets.

Variables:

- `APP_NAME`: Display name for the FastAPI app.
- `ENVIRONMENT`: Name of the current runtime environment, such as
  `development`.
- `OPENAI_API_KEY`: OpenAI API key. Empty in the example.
- `GROQ_API_KEY`: Groq API key. Empty in the example.
- `OPENAI_MODEL`: OpenAI model name used by the LLM gateway.
- `GROQ_MODEL`: Groq model name used by the LLM gateway.

The real values should live in `backend/.env`, which is ignored by Git.

### `backend/pyproject.toml`

This file defines the Python package metadata, runtime dependencies,
development dependencies, and build system.

Project metadata:

- `name`: The package name, `ai-customer-support-system`.
- `version`: Current version, `0.1.0`.
- `description`: Placeholder description.
- `readme`: Points to `README.md`.
- `authors`: Project author information.
- `requires-python`: Requires Python `>=3.11`.

Runtime dependencies:

- `fastapi`: Web API framework.
- `uvicorn[standard]`: ASGI server for running FastAPI.
- `pydantic`: Data validation and typed models.
- `pydantic-settings`: Environment-based settings management.
- `python-dotenv`: Helps read `.env` files.
- `openai`: Official OpenAI Python SDK.
- `groq`: Groq Python SDK.
- `httpx`: HTTP client used by tooling and tests.

Development dependencies:

- `pytest`: Test runner.
- `pytest-asyncio`: Async test support.
- `mypy`: Static type checker.
- `ruff`: Linter and formatter.

The script entry point is:

```toml
ai-customer-support-system = "ai_customer_support_system:main"
```

At the moment, the package `__init__.py` is empty, so this script entry point
does not yet point to an implemented `main` function.

### `backend/README.md`

This backend README currently exists but is empty.

## Main Backend Package

The main Python package is:

```text
backend/src/ai_customer_support_system
```

This is where the backend application code lives.

### `config.py`

This file centralizes application configuration.

It uses `pydantic-settings` to load settings from environment variables and
from `backend/.env`.

Important imports:

- `lru_cache`: Used to cache settings after the first load.
- `Path`: Used to calculate the backend directory.
- `Field`: Used to define settings fields and environment variable aliases.
- `SecretStr`: Used for sensitive values like API keys.
- `BaseSettings`: Pydantic base class for environment-driven settings.
- `SettingsConfigDict`: Pydantic settings configuration helper.

Important variable:

- `BACKEND_DIR`: Absolute path to the `backend` folder.

`BACKEND_DIR` is calculated from the location of `config.py`:

```python
BACKEND_DIR = Path(__file__).resolve().parents[2]
```

Because `config.py` lives at:

```text
backend/src/ai_customer_support_system/config.py
```

`parents[2]` resolves to:

```text
backend
```

This lets the app find `backend/.env` even when commands are run from a
different working directory.

#### `Settings`

`Settings` is a `BaseSettings` subclass. It defines all backend configuration in
one typed place.

Fields:

- `app_name`: Name shown in FastAPI metadata and health responses.
  - Default: `"AI Customer Support System"`
  - Environment variable: `APP_NAME`
- `environment`: Current environment name.
  - Default: `"development"`
  - Environment variable: `ENVIRONMENT`
- `openai_api_key`: Optional OpenAI API key.
  - Type: `SecretStr | None`
  - Environment variable: `OPENAI_API_KEY`
- `groq_api_key`: Optional Groq API key.
  - Type: `SecretStr | None`
  - Environment variable: `GROQ_API_KEY`
- `openai_model`: OpenAI model to use.
  - Default: `"gpt-5.4-mini"`
  - Environment variable: `OPENAI_MODEL`
- `groq_model`: Groq model to use.
  - Default: `"llama-3.3-70b-versatile"`
  - Environment variable: `GROQ_MODEL`

Important class variable:

- `model_config`: Tells Pydantic settings to read from `backend/.env`, use
  UTF-8 encoding, and ignore unknown extra environment variables.

#### `get_settings()`

```python
@lru_cache
def get_settings() -> Settings:
    return Settings()
```

This function loads settings once and reuses the same `Settings` object every
time it is called.

The `@lru_cache` decorator matters because settings are needed in multiple
places, but the app should not rebuild them over and over.

### `main.py`

This file creates the FastAPI app and defines the current HTTP endpoint.

Important imports:

- `FastAPI`: The web framework application class.
- `get_settings`: Loads the central backend settings.

Important variables:

- `settings`: The cached `Settings` object returned by `get_settings()`.
- `app`: The FastAPI application instance.

The app is created like this:

```python
app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)
```

That means the API title comes from configuration, while the API version is
currently hardcoded as `0.1.0`.

#### `health_check()`

```python
@app.get("/health")
def health_check() -> dict[str, str]:
    ...
```

This function handles `GET /health`.

It returns:

- `status`: Always `"ok"` if the app is running.
- `app`: The configured app name.
- `environment`: The configured environment name.

This endpoint proves that:

- FastAPI can import the app.
- configuration can load successfully.
- the API process can answer HTTP requests.

### `llm_gateway.py`

This file is the shared gateway for calling language model providers.

It hides provider-specific SDK details from the rest of the app. OpenAI and
Groq have different Python APIs, but this file returns one common response
shape.

Important imports:

- `dataclass`: Used to create simple typed data containers.
- `lru_cache`: Used to cache API clients.
- `Literal`: Used to restrict allowed provider names.
- `Groq`: Groq SDK client.
- `OpenAI`: OpenAI SDK client.
- `SecretStr`: Pydantic secret type.
- `get_settings`: Loads configured API keys and model names.

#### `LLMProvider`

```python
LLMProvider = Literal["openai", "groq"]
```

This type means provider names should be exactly:

- `"openai"`
- `"groq"`

This helps type checkers catch mistakes like `"OpenAI"` or `"groq-api"`.

#### `LLMRequest`

`LLMRequest` is a frozen dataclass with slots.

Fields:

- `user_message`: The customer message or internal prompt to send to the model.
- `system_message`: The instruction that tells the model how to behave.

Default `system_message`:

```text
You are a professional customer support assistant. Give concise, factual, safe support guidance.
```

Dataclass options:

- `frozen=True`: Prevents accidental changes after the object is created.
- `slots=True`: Prevents accidental new attributes and uses memory efficiently.

#### `LLMResponse`

`LLMResponse` is the standard response object returned by the gateway.

Fields:

- `provider`: Which provider answered, either `"openai"` or `"groq"`.
- `model`: The model name that was used.
- `text`: The generated text returned by the model.

This lets the rest of the app receive a consistent object no matter which SDK
was called.

#### `MissingAPIKeyError`

```python
class MissingAPIKeyError(RuntimeError):
    ...
```

This custom error is raised when code tries to call OpenAI or Groq without a
valid API key.

It inherits from `RuntimeError` because the app is in a bad runtime state for
that provider.

#### `has_secret(secret)`

```python
def has_secret(secret: SecretStr | None) -> bool:
    return secret is not None and bool(secret.get_secret_value().strip())
```

This helper checks whether a secret exists and is not blank.

It is used by the smoke test script so missing providers can be skipped instead
of crashing the whole script.

Parameter:

- `secret`: A `SecretStr` or `None`.

Return value:

- `True` if the secret exists and has non-whitespace content.
- `False` if the secret is missing or blank.

#### `_require_secret(secret, env_var_name)`

This internal helper converts a `SecretStr` into a normal string only when an
SDK client needs it.

Parameters:

- `secret`: The optional secret value.
- `env_var_name`: Name of the environment variable, used in error messages.

Local variable:

- `value`: The stripped plain-text secret.

Behavior:

- If `secret` is `None`, raises `MissingAPIKeyError`.
- If the stripped secret is blank, raises `MissingAPIKeyError`.
- Otherwise returns the plain string API key.

The leading underscore in `_require_secret` means it is intended for internal
use inside this module.

#### `get_openai_client()`

This function creates and caches an OpenAI client.

Important local variable:

- `settings`: Current backend settings.

It reads `settings.openai_api_key`, validates it through `_require_secret`, and
passes the resulting string to `OpenAI(api_key=...)`.

The `@lru_cache` decorator means the OpenAI client is created once and reused.

#### `get_groq_client()`

This function creates and caches a Groq client.

Important local variable:

- `settings`: Current backend settings.

It reads `settings.groq_api_key`, validates it through `_require_secret`, and
passes the resulting string to `Groq(api_key=...)`.

The structure mirrors `get_openai_client()` so both providers are configured in
a consistent way.

#### `ask_openai(request)`

This function sends one request to OpenAI.

Parameter:

- `request`: An `LLMRequest`.

Important local variables:

- `settings`: Current backend settings.
- `response`: Raw response object returned by the OpenAI SDK.

It calls:

```python
get_openai_client().responses.create(
    model=settings.openai_model,
    instructions=request.system_message,
    input=request.user_message,
)
```

Then it returns an `LLMResponse` with:

- `provider="openai"`
- `model=settings.openai_model`
- `text=response.output_text or ""`

The `or ""` protects the rest of the app from receiving `None`.

#### `ask_groq(request)`

This function sends one request to Groq.

Parameter:

- `request`: An `LLMRequest`.

Important local variables:

- `settings`: Current backend settings.
- `completion`: Raw response object returned by the Groq SDK.
- `message`: The assistant text extracted from the first completion choice.

It calls Groq's chat completions API with two messages:

- a `system` message from `request.system_message`
- a `user` message from `request.user_message`

Then it returns an `LLMResponse` with:

- `provider="groq"`
- `model=settings.groq_model`
- `text=message`

## Backend Scripts

### `backend/scripts/smoke_test_llms.py`

This script manually checks whether OpenAI and Groq are reachable.

It calls real external APIs, so it should not be run repeatedly unless API usage
is intentional.

Important imports:

- `get_settings`: Loads API keys and model settings.
- `LLMRequest`: Creates the prompt object.
- `ask_groq`: Sends the request to Groq.
- `ask_openai`: Sends the request to OpenAI.
- `has_secret`: Checks whether each provider has an API key.

#### `main()`

The script's `main()` function does the work.

Important local variables:

- `settings`: Backend settings loaded from `backend/.env`.
- `request`: The `LLMRequest` sent to both providers.
- `openai_response`: The normalized `LLMResponse` returned by OpenAI.
- `groq_response`: The normalized `LLMResponse` returned by Groq.

The request asks the model to reply to:

```text
A customer asks: 'Where is my order?' Reply with one short sentence explaining what information is needed.
```

Flow:

1. Load settings.
2. Build one `LLMRequest`.
3. If `OPENAI_API_KEY` is missing or blank, print a skip message.
4. Otherwise call `ask_openai(request)` and print the model and text.
5. If `GROQ_API_KEY` is missing or blank, print a skip message.
6. Otherwise call `ask_groq(request)` and print the model and text.

This block runs the script only when the file is executed directly:

```python
if __name__ == "__main__":
    main()
```

That prevents the smoke test from running just because another file imports it.

## Agents Package

The agents package now contains shared text utilities and planned AI agent
behavior.

### `agents/intent_classifier.py`

This file currently exists but is empty.

Based on the name, it will likely classify customer messages into intents such
as order status, refund request, technical issue, billing question, or human
handoff.

### `agents/sentiment_analyzer.py`

This file currently exists but is empty.

Based on the name, it will likely detect customer sentiment, such as positive,
neutral, frustrated, or angry.

### `agents/text_utils.py`

This file contains reusable text preprocessing helpers for future rule-based
agent logic.

Important imports:

- `re`: Python's regular expression module.

Important variable:

- `_WHITESPACE_PATTERN`: A precompiled regular expression that matches one or
  more whitespace characters.

#### `normalize_text(text)`

```python
def normalize_text(text: str) -> str:
    ...
```

This function prepares customer text for simple rule-based matching.

It does three things:

- `casefold()` converts text to a strong case-insensitive form.
- `_WHITESPACE_PATTERN.sub(" ", ...)` collapses repeated whitespace into one
  ordinary space.
- `strip()` removes leading and trailing whitespace.

Important local variables:

- `casefolded_text`: The text after case-insensitive normalization.
- `normalized_text`: The final cleaned string returned by the function.

#### `contains_phrase(normalized_text, phrase)`

```python
def contains_phrase(normalized_text: str, phrase: str) -> bool:
    ...
```

This function checks whether a full word or full phrase appears in already
normalized text.

Important details:

- The first argument should already be normalized with `normalize_text()`.
- The `phrase` argument is normalized internally before matching.
- `re.escape()` treats punctuation and regex metacharacters as literal text.
- The regex uses boundary-style lookarounds so `"card"` matches `"my card"`
  but not `"cardigan"`.

Important local variables:

- `normalized_phrase`: The normalized search phrase.
- `escaped_phrase`: The phrase after escaping regex characters.
- `pattern`: The final regular expression string used for matching.

### `agents/__init__.py`

This file currently exists as a package marker and is empty.

## API Package

The API package is planned for route modules.

### `api/chat.py`

This file currently exists but is empty.

Based on the name, it will likely contain chat-related FastAPI routes, such as
sending a customer message and receiving an AI response.

### `api/__init__.py`

This file currently exists as a package marker and is empty.

## Conversation Package

The conversation package is planned for conversation state and persistence.

### `conversation/models.py`

This file currently exists but is empty.

Based on the name, it will likely define conversation-related data models, such
as messages, conversations, participants, roles, timestamps, and statuses.

### `conversation/manager.py`

This file currently exists but is empty.

Based on the name, it will likely coordinate conversation flow, call agents,
call the LLM gateway, and decide what response should be sent.

### `conversation/store.py`

This file currently exists but is empty.

Based on the name, it will likely save and load conversation state from memory,
a database, files, or another persistence layer.

### `conversation/__init__.py`

This file currently exists as a package marker and is empty.

## Tests

### `backend/tests/test_health.py`

This test verifies that the FastAPI health endpoint works.

Important imports:

- `TestClient`: FastAPI's testing client.
- `app`: The FastAPI application from `main.py`.

#### `test_health_check_returns_ok()`

Important local variables:

- `client`: A `TestClient` wrapping the FastAPI app.
- `response`: The HTTP response returned by `client.get("/health")`.

Assertions:

- `response.status_code == 200`
- `response.json()["status"] == "ok"`

This test does not call OpenAI or Groq. That is good because normal unit tests
should be fast, reliable, and not spend API credits.

### `backend/tests/test_chat.py`

This file currently exists but is empty.

It will likely hold tests for future chat API behavior.

## Frontend

### `frontend/README.md`

The frontend currently contains a plan, not implementation code.

Planned features:

- Chat widget.
- WebSocket connection to the FastAPI backend.
- Customer conversation screen.
- Human escalation status display.

## Important Variables and What They Do

### Environment Variables

- `APP_NAME`: Sets the app name shown in API metadata and health responses.
- `ENVIRONMENT`: Describes the current runtime environment.
- `OPENAI_API_KEY`: Secret key used to authenticate with OpenAI.
- `GROQ_API_KEY`: Secret key used to authenticate with Groq.
- `OPENAI_MODEL`: Model name used by `ask_openai()`.
- `GROQ_MODEL`: Model name used by `ask_groq()`.

### Configuration Variables

- `BACKEND_DIR`: Absolute path to the backend folder.
- `settings`: Common variable name for the cached `Settings` object.
- `model_config`: Pydantic settings configuration for `.env` loading.

### FastAPI Variables

- `app`: The FastAPI application object.
- `title`: FastAPI metadata value set from `settings.app_name`.
- `version`: FastAPI metadata value currently set to `"0.1.0"`.

### LLM Gateway Variables

- `LLMProvider`: Type alias that allows only `"openai"` or `"groq"`.
- `user_message`: The actual message or prompt sent by the user side.
- `system_message`: Instruction that guides the model's behavior.
- `provider`: Which LLM provider generated a response.
- `model`: Which model generated a response.
- `text`: The generated response text.
- `secret`: Optional wrapped API key.
- `env_var_name`: Name of the environment variable being validated.
- `value`: Plain string API key after validation and stripping whitespace.
- `response`: Raw OpenAI SDK response.
- `completion`: Raw Groq SDK response.
- `message`: Text extracted from the Groq completion.

### Script Variables

- `request`: The shared `LLMRequest` sent to each provider in the smoke test.
- `openai_response`: Normalized response from OpenAI.
- `groq_response`: Normalized response from Groq.

### Test Variables

- `client`: Test HTTP client for the FastAPI app.
- `response`: Result of a test HTTP request.

## Current Request Flow

### Health Check Flow

1. `main.py` imports `get_settings()`.
2. `get_settings()` loads `Settings` from `backend/.env`.
3. `main.py` creates the FastAPI `app`.
4. A request hits `GET /health`.
5. `health_check()` returns status, app name, and environment.

### LLM Smoke Test Flow

1. `smoke_test_llms.py` loads settings.
2. It creates an `LLMRequest`.
3. It checks whether each API key exists.
4. For available providers, it calls `ask_openai()` or `ask_groq()`.
5. The gateway creates or reuses the provider client.
6. The provider SDK sends the request to the external API.
7. The raw SDK response is converted into an `LLMResponse`.
8. The script prints the model name and text response.

## What Is Implemented vs Planned

Implemented:

- Central backend settings.
- FastAPI app creation.
- `/health` endpoint.
- OpenAI client creation.
- Groq client creation.
- Shared request and response dataclasses for LLM calls.
- Shared text normalization and phrase-matching helpers for rule-based agent
  logic.
- Manual LLM smoke test script.
- Health endpoint test.

Planned or placeholder:

- Chat API route implementation.
- Intent classifier agent.
- Sentiment analyzer agent.
- Conversation models.
- Conversation manager.
- Conversation store.
- Chat endpoint tests.
- Frontend chat UI.
- WebSocket connection.
- Human escalation status UI.

## Notes for Future Development

- Keep real secrets only in `backend/.env`.
- Keep `.env.example` safe and commit only placeholder values.
- Add tests for new behavior before relying on it.
- Keep provider-specific SDK code inside `llm_gateway.py` so the rest of the
  app can use simple shared objects.
- When chat routes are added, they should probably live in `api/chat.py` and be
  included by `main.py`.
- When conversation logic grows, `conversation/manager.py` can coordinate the
  flow between API routes, agents, storage, and the LLM gateway.
