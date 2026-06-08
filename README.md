# 🌤️ LangGraph Weather-Based Product Recommender

A production-ready, multi-agent AI application built with **LangGraph** and **LangChain** that fetches real-time weather data for any city and uses an OpenAI LLM to generate personalised product recommendations from an internal catalog.

---

## 📋 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Technical Stack](#2-technical-stack)
3. [Directory Structure](#3-directory-structure)
4. [Architecture & Data Flow](#4-architecture--data-flow)
5. [Module Reference](#5-module-reference)
   - [state.py](#51-statepy)
   - [storage/mock_products.py](#52-storagemock_productspy)
   - [agents/weather_agent.py](#53-agentsweather_agentpy)
   - [agents/recommender_agent.py](#54-agentsrecommender_agentpy)
   - [graph.py](#55-graphpy)
   - [main.py](#56-mainpy)
6. [Setup & Installation](#6-setup--installation)
7. [Running the Application](#7-running-the-application)
8. [Execution Flow Verification Matrix](#8-execution-flow-verification-matrix)
9. [Sample Output](#9-sample-output)
10. [Extending the Project](#10-extending-the-project)
11. [Troubleshooting](#11-troubleshooting)

---

## 1. Project Overview

This application demonstrates a **two-node LangGraph pipeline** where each node is an autonomous AI agent with a single, well-defined responsibility:

| Agent | Node ID | Responsibility |
|---|---|---|
| Weather Agent | `weather_agent_node` | Calls OpenWeatherMap API, extracts structured weather data |
| Recommender Agent | `recommender_agent_node` | Uses weather context + product catalog to generate LLM recommendations |

The two agents communicate exclusively through a **shared, typed state object** (`AgentState`). No direct function calls exist between agents — LangGraph manages all state transitions and execution sequencing.

---

## 2. Technical Stack

| Layer | Technology | Version |
|---|---|---|
| Agent Orchestration | LangGraph | `>=0.2.0` |
| LLM Framework | LangChain Core + OpenAI | `>=0.3.0 / >=0.2.0` |
| LLM Model | OpenAI `gpt-4o-mini` | Latest |
| Weather Data | OpenWeatherMap REST API | v2.5 (Current Weather) |
| HTTP Client | Requests | `>=2.32.0` |
| Config Management | python-dotenv | `>=1.0.0` |
| Language | Python | `3.10+` |

### External API Keys Required

| Service | Free Tier? | Registration |
|---|---|---|
| OpenAI | ✅ (with limits) | https://platform.openai.com/account/api-keys |
| OpenWeatherMap | ✅ (1000 calls/day) | https://home.openweathermap.org/api_keys |

---

## 3. Directory Structure

```
weather_recommender/
│
├── agents/                       # Core AI Agent Nodes
│   ├── __init__.py
│   ├── weather_agent.py          # Node 1: Fetches & structures real-time weather
│   └── recommender_agent.py      # Node 2: LLM-powered product recommendation
│
├── storage/                      # Data Layer
│   ├── __init__.py
│   └── mock_products.py          # Internal product catalog (12 items, 3 categories)
│
├── .env.example                  # Credential template (copy → .env)
├── .gitignore                    # Excludes .env and Python cache
├── requirements.txt              # Pinned dependencies
├── state.py                      # Shared AgentState TypedDict definition
├── graph.py                      # StateGraph wiring and compilation
└── main.py                       # CLI entry point with argument parsing
```

IMPLEMENTATION ORDER:



### Why Feature-First Structure?

Each directory owns one concern:
- `agents/` — encapsulates all agent logic; adding a new agent means adding one file here and one edge in `graph.py`
- `storage/` — data access is isolated; swap `mock_products.py` for a real DB client without touching agents
- Root-level files (`state.py`, `graph.py`) are the glue — they know about everything but own nothing

---

## 4. Architecture & Data Flow

```
                    ┌─────────────────────────────┐
                    │         AgentState           │
                    │  ─────────────────────────  │
                    │  location: str               │
                    │  current_weather: dict | None│
                    │  recommendations: str | None │
                    └──────────────┬──────────────┘
                                   │  (shared, mutated by each node)
          ┌────────────────────────┼────────────────────────┐
          │                        │                        │
     [START]              ┌────────▼─────────┐    ┌────────▼──────────┐
          │               │  weather_agent_  │    │  recommender_     │
          └──────────────►│  node            │───►│  agent_node       │──► [END]
                          │                  │    │                   │
                          │ • Reads location │    │ • Reads weather   │
                          │ • Calls OWM API  │    │ • Loads catalog   │
                          │ • Writes weather │    │ • Invokes LLM     │
                          └──────────────────┘    │ • Writes recs     │
                                                   └───────────────────┘
```

**Key design principle:** Nodes never call each other. Each node reads what it needs from state and writes its output back to state. LangGraph manages the execution sequence via the edges defined in `graph.py`.

---

## 5. Module Reference

### 5.1 `state.py`

Defines the contract between all nodes. Every field is optional except `location`.

```python
class AgentState(TypedDict):
    location: str                          # Provided by user at startup
    current_weather: Optional[Dict]        # Populated by weather_agent_node
    recommendations: Optional[str]         # Populated by recommender_agent_node
```

**Rule:** If you add a new agent that needs to communicate data, add a new field here — never pass data through function arguments.

---

### 5.2 `storage/mock_products.py`

Contains 12 products across 3 categories, each tagged for weather matching:

| Category | Count | Weather Tags Used |
|---|---|---|
| Apparel | 4 | Snow/Cold, Rain/Windy, Clear/Sunny |
| Accessories | 4 | Rain, Clear/Sunny, Snow/Cold |
| Gear | 4 | Clear/Sunny, Rain, Snow/Cold |

**Key exports:**

```python
get_all_products()                  # → List[Dict]  — full catalog
get_products_by_weather_tag(tag)    # → List[Dict]  — filtered by tag substring
```

---

### 5.3 `agents/weather_agent.py`

**Node ID:** `weather_agent_node`

**API used:** `https://api.openweathermap.org/data/2.5/weather`

**Fields extracted:**

| Field | Source JSON Path | Unit |
|---|---|---|
| `temp_celsius` | `main.temp` | °C |
| `feels_like_celsius` | `main.feels_like` | °C |
| `condition` | `weather[0].main` | string (e.g. `Rain`) |
| `description` | `weather[0].description` | string (e.g. `light rain`) |
| `humidity` | `main.humidity` | % |
| `wind_speed_ms` | `wind.speed` | m/s |
| `visibility_km` | `visibility / 1000` | km |

**Fault tolerance:** All exceptions are caught. A safe fallback dict (Clear, 22°C) is returned so the graph always reaches the recommender node.

---

### 5.4 `agents/recommender_agent.py`

**Node ID:** `recommender_agent_node`

**Model:** `gpt-4o-mini` (configurable, temperature `0.7`)

**Prompt structure:**

```
System: Expert retail AI assistant role + formatting guidelines
Human:  Location + formatted weather dict + formatted product catalog
```

**LLM output format enforced by prompt:**
- Grouped by category (Apparel / Accessories / Gear)
- 1-2 sentence rationale per product
- Markdown headings
- Closing weather summary sentence

**Error handling:** If the LLM call fails, a user-readable error string is written to `recommendations` instead of crashing the graph.

---

### 5.5 `graph.py`

Wires the two nodes into a compiled, executable graph:

```python
workflow = StateGraph(AgentState)

workflow.add_node("weather_agent_node",     fetch_weather_node)
workflow.add_node("recommender_agent_node", recommend_products_node)

workflow.set_entry_point("weather_agent_node")
workflow.add_edge("weather_agent_node",     "recommender_agent_node")
workflow.add_edge("recommender_agent_node", END)

compiled_graph = workflow.compile()
```

`compiled_graph` is the only export; `main.py` calls `.invoke()` on it.

---

### 5.6 `main.py`

CLI entry point with three invocation patterns:

```bash
python main.py                   # default city: Nairobi
python main.py "London"          # positional argument
python main.py --city "Tokyo"    # long-form flag (takes precedence)
python main.py -c "Dubai"        # short-form flag
```

**Startup sequence:**
1. `load_dotenv()` — injects `.env` variables before any import reads them
2. `import graph` — triggers `graph.py` compilation
3. `compiled_graph.invoke(initial_state)` — runs the full pipeline synchronously

---

## 6. Setup & Installation

### Step 1 — Clone / create the project directory

```bash
mkdir weather_recommender && cd weather_recommender
```

### Step 2 — Create a virtual environment

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure API keys

```bash
cp .env.example .env
```

Open `.env` and replace the placeholder values:

```env
OPENAI_API_KEY=sk-proj-...
OPENWEATHER_API_KEY=abc123...
```

> ⚠️ **Never commit `.env`** — it is already listed in `.gitignore`.

### Step 5 — Verify installation

```bash
python -c "import langgraph, langchain_openai, requests; print('All dependencies OK')"
```

---

## 7. Running the Application

```bash
# Default city (Nairobi)
python main.py

# Specify a city positionally
python main.py "New York"

# Specify via flag
python main.py --city "Tokyo"
python main.py -c "Dubai"
```

### Expected terminal output

```
══════════════════════════════════════════════════════════════
  🌍  Weather-Based Product Recommender
  📍  Target City : Nairobi
══════════════════════════════════════════════════════════════

[Graph 🚀 ]: Invoking compiled workflow ...

[Agent 1 ✅ ]: Weather fetched for 'Nairobi' — Clear, 24.3°C, humidity 62%
[Agent 2 🤖 ]: Generating recommendations for 'Nairobi' using weather context ...
[Agent 2 ✅ ]: Recommendation report generated successfully.

══════════════════════════════════════════════════════════════
  📦  PERSONALISED PRODUCT RECOMMENDATIONS
══════════════════════════════════════════════════════════════

## 🌞 Recommendations for Nairobi
...
```

---

## 8. Execution Flow Verification Matrix

| Step | Module | Console Prefix | State Change |
|---|---|---|---|
| 01 | `main.py` | `[Graph 🚀 ]` | `location` set, `current_weather=None`, `recommendations=None` |
| 02 | `weather_agent.py` | `[Agent 1 ✅ ]` | `current_weather` populated with 7-field weather dict |
| 03 | `recommender_agent.py` | `[Agent 2 🤖 ]` | LLM invoked with weather + catalog context |
| 04 | `recommender_agent.py` | `[Agent 2 ✅ ]` | `recommendations` populated with markdown report string |
| 05 | `main.py` | `═══ FINAL RECOMMENDATIONS ═══` | Graph exits via `END`; full state printed |

**If any step fails:**
- Step 02 failure → fallback weather dict used, graph continues
- Step 03/04 failure → error string written to `recommendations`, graph completes without crashing

---

## 9. Sample Output

```markdown
## 🌞 Product Recommendations for Nairobi

**Current Conditions:** Clear sky, 24.3°C (feels like 23.1°C), 62% humidity

---

### 👕 Apparel
- **Breathable Running Shorts** ($34.99) — With warm, clear weather and moderate
  humidity, these moisture-wicking shorts are ideal for outdoor activities or
  a morning run along Uhuru Highway.

### 🕶️ Accessories
- **Polarized Sports Sunglasses** ($49.99) — Nairobi sits at high altitude with
  intense equatorial sun; UV400 protection is essential for any outdoor outing.
- **Wide-Brim Sun Hat** ($22.99) — UPF 50+ coverage is a practical complement to
  sunglasses for extended time outdoors.

### 🎒 Gear
- **Stainless Steel Hydration Flask** ($44.99) — Staying hydrated in warm,
  sunny conditions is critical; the 24-hour cold retention keeps water
  refreshing throughout the day.
- **SPF 50 Sport Sunscreen** ($14.99) — Nairobi's equatorial position means
  higher UV index even on partly cloudy days — reef-safe and lightweight.

---
*Stay hydrated and sun-protected — it's a beautiful, sunny day in Nairobi! ☀️*
```

---

## 10. Extending the Project

### Add a new agent node

1. Create `agents/your_agent.py` with a function `your_node(state: AgentState) -> dict`
2. Add any new state fields to `state.py`
3. Register and connect the node in `graph.py`:

```python
workflow.add_node("your_agent_node", your_node)
workflow.add_edge("recommender_agent_node", "your_agent_node")
workflow.add_edge("your_agent_node", END)
```

### Add conditional routing

```python
def route_by_weather(state: AgentState) -> str:
    condition = state["current_weather"]["condition"]
    if condition in ("Rain", "Drizzle", "Thunderstorm"):
        return "rain_specialist_node"
    return "recommender_agent_node"

workflow.add_conditional_edges("weather_agent_node", route_by_weather)
```

### Replace mock products with a real database

Swap the contents of `storage/mock_products.py` — keep `get_all_products()` returning the same `List[Dict]` structure and no other file needs to change.

### Switch LLM provider

In `agents/recommender_agent.py`, replace:

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini", ...)
```

With any LangChain-compatible provider, e.g.:

```python
from langchain_anthropic import ChatAnthropic
llm = ChatAnthropic(model="claude-3-haiku-20240307", ...)
```

---

## 11. Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `[Agent 1 ⚠️ ]: OPENWEATHER_API_KEY not set` | `.env` not created or not loaded | Run `cp .env.example .env` and fill in the key |
| `401 Unauthorized` from OpenWeather | Invalid API key | Double-check key at https://home.openweathermap.org/api_keys |
| `404` from OpenWeather | City name not found | Try a more specific name, e.g. `"Nairobi, KE"` |
| `AuthenticationError` from OpenAI | Invalid or expired API key | Check key at https://platform.openai.com/account/api-keys |
| `RateLimitError` from OpenAI | Free-tier quota exceeded | Wait for quota reset or upgrade plan |
| `ModuleNotFoundError: langgraph` | Virtual environment not activated | Activate venv and re-run `pip install -r requirements.txt` |
| Graph hangs with no output | Network timeout | Check internet connectivity; the weather agent has a 10-second timeout |

---

*Built with LangGraph · LangChain · OpenAI · OpenWeatherMap*