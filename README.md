# Apple Product Buddy

Apple Product Buddy is a narrow, local AI agent prototype that answers Apple product questions using:

- Strands as the orchestration layer
- LM Studio as the local OpenAI-compatible model endpoint
- a local LM Studio model such as `qwen3-8b-4bit-mlx`
- curated Apple India buy pages as the source of truth
- a separate React + TypeScript frontend that talks to the Python backend over HTTP

The main V1 goal is not breadth. It is correctness, clarity, and a structure that is easy to extend without becoming a web crawler.

Python note:

- the current `strands-agents` package requires Python 3.10+
- on this machine I verified the project with Python 3.12

## What V1 Does

- accepts a user question about supported Apple India products
- uses a Strands agent with small Python tools
- maps the question to a curated Apple India buy page
- fetches only allowed Apple India URLs
- extracts compact structured data such as:
  - product name
  - product family
  - page URL
  - visible starting price
  - visible configuration options when clearly visible
- asks the local model to turn that structured data into a grounded natural-language answer
- returns both the final answer and the extracted structured data through a FastAPI backend
- displays the answer in a clean React + Tailwind frontend

## What V1 Does Not Do

- crawl the full Apple website
- browse arbitrary external domains
- use browser automation
- use a database or vector store
- invent hidden Apple configurations
- dump full HTML pages into the model by default
- support every Apple product family out of the box

At the moment the curated catalog is intentionally small:

- MacBook Air buy page on Apple India
- Mac Studio buy page on Apple India

That scope is deliberate. The code is organized so more product families can be added later without changing the overall architecture.

## Architecture Overview

### Backend

- `FastAPI` exposes:
  - `POST /ask`
  - `GET /health`
- `AppleConsultantAgent` creates a fresh Strands agent per request
- `OpenAIModel` from Strands connects to LM Studio through its OpenAI-compatible local API
- Python tools do the operational work:
  - `apple_search_tool` selects a curated Apple India page
  - `apple_fetch_tool` fetches the page safely and caches raw HTML in request-local state
  - `apple_extract_tool` parses the fetched page and returns compact structured data
- `AppleSiteService` contains the fetching and parsing logic
- `AppleIndiaDomainGuard` blocks anything outside `https://www.apple.com/in/`

### Frontend

- `React + TypeScript + Vite`
- `Tailwind CSS` for restrained styling
- calls the backend over HTTP
- does not contain agent logic, scraping logic, or parsing logic

### Data Flow

1. User enters a question in the frontend.
2. Frontend sends `POST /ask` to the Python backend.
3. FastAPI passes the question to `AppleConsultantAgent`.
4. Strands calls Python tools.
5. Tools search, fetch, and extract compact Apple India data.
6. LM Studio generates the final grounded answer from the structured tool output.
7. Backend returns:
   - final answer
   - extracted structured data
   - source URLs
8. Frontend renders the answer and an expandable details panel.

## Project Structure

```text
apple-product-buddy/
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── app/
│   ├── __init__.py
│   ├── agent.py
│   ├── config.py
│   ├── main.py
│   ├── models.py
│   ├── prompts.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── apple_site_service.py
│   │   └── lm_studio_client.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── apple_extract_tool.py
│   │   ├── apple_fetch_tool.py
│   │   └── apple_search_tool.py
│   └── utils/
│       ├── __init__.py
│       ├── domain_guard.py
│       ├── html_helpers.py
│       └── logging_utils.py
├── frontend/
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── src/
│       ├── App.tsx
│       ├── main.tsx
│       ├── vite-env.d.ts
│       ├── components/
│       │   ├── AnswerCard.tsx
│       │   ├── DetailsPanel.tsx
│       │   ├── ErrorState.tsx
│       │   ├── LoadingState.tsx
│       │   └── QueryInput.tsx
│       ├── lib/
│       │   ├── api.ts
│       │   └── types.ts
│       └── styles/
│           └── globals.css
└── tests/
    ├── test_domain_guard.py
    └── test_extractors.py
```

## LM Studio Assumptions

This project assumes:

- LM Studio is installed locally
- the model is already downloaded in LM Studio
- the local server is enabled in LM Studio
- the model loaded for the server is your preferred local model, for example:
  - `qwen3-8b-4bit-mlx`
- LM Studio is exposing an OpenAI-compatible API at something like:
  - `http://127.0.0.1:1234/v1`

The backend uses Strands' `OpenAIModel` provider with LM Studio's `base_url`.

## Backend Setup

### 1. Create a virtual environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Create your backend environment file

```bash
cp .env.example .env
```

Important variables:

- `LM_STUDIO_BASE_URL`
- `LM_STUDIO_MODEL_NAME`
- `LM_STUDIO_API_KEY`
- `REQUEST_TIMEOUT_SECONDS`
- `APPLE_BASE_URL`
- `API_CORS_ORIGINS`

## Frontend Setup

### 1. Install frontend dependencies

```bash
cd frontend
npm install
```

### 2. Create the frontend environment file

```bash
cp .env.example .env
```

Important variable:

- `VITE_API_BASE_URL`

Default:

- `http://127.0.0.1:8000`

## Run The System

### Terminal 1: backend

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Terminal 2: frontend

```bash
cd frontend
npm run dev
```

Open:

- [http://127.0.0.1:5173](http://127.0.0.1:5173)

## API Endpoints

### `GET /health`

Example:

```bash
curl http://127.0.0.1:8000/health
```

### `POST /ask`

Example:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the starting price of Mac Studio on Apple India?"}'
```

Response shape:

```json
{
  "question": "What is the starting price of Mac Studio on Apple India?",
  "answer": "...",
  "extracted_data": [],
  "source_urls": [],
  "notes": []
}
```

## Example Questions

- `What MacBook Air models are available on Apple India?`
- `What is the starting price of Mac Studio on Apple India?`
- `Show me available configurations for MacBook Air on Apple India.`

## Testing

Run lightweight backend tests:

```bash
source .venv/bin/activate
pytest
```

Current tests cover:

- Apple India domain restriction rules
- extraction from a representative Apple-style HTML snippet

## Important Implementation Notes

### Why the tools do not return HTML

The tools keep raw HTML inside request-local state and return only compact metadata or structured extraction results to the model. That keeps prompts smaller and reduces hallucination pressure.

### Why the source catalog is curated

V1 is meant to stay understandable. A curated catalog keeps the system honest and makes it easier to reason about parsing reliability.

### Why buy pages are preferred

Apple buy pages expose useful signals such as:

- JSON-LD product metadata
- aggregate offer pricing
- visible noscript model details
- inline selection metadata for configuration options

That is a much better V1 foundation than trying to scrape arbitrary landing pages.

## Known Limitations

- product coverage is intentionally small in V1
- parsing heuristics are tailored to a curated set of Apple India buy pages
- the agent depends on LM Studio being available locally
- price and configuration extraction is conservative, not exhaustive
- configuration options are summarized rather than turned into a perfect SKU catalog
- no caching or retry strategy is implemented yet
- no authentication, persistence, or observability stack is included

## V2 Improvement Ideas

- add more Apple product families by extending the curated catalog
- improve mapping from visible configurations to exact per-variant pricing
- add caching for fetched Apple pages
- add retries and clearer fetch error categorization
- add richer logging and request tracing
- add evaluation fixtures for more Apple page shapes
- expose structured filters in the frontend
- support side-by-side product comparison in the UI
- add optional server-side response caching for repeated questions

## Strands Integration Assumption

This project uses Strands' current OpenAI-compatible model provider pattern:

- `from strands.models.openai import OpenAIModel`
- `OpenAIModel(client_args={"base_url": "...", "api_key": "..."}, model_id="...")`

That matches the current public Strands documentation for OpenAI-compatible servers and is the main assumption to revisit if the SDK changes in the future.
