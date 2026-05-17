# IT Support Automation Agent

> An autonomous LLM-driven web agent that navigates IT admin panels and executes support workflows — no rules, no scripts, just reasoning.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/status-active-22c55e?style=flat-square">
    <img alt="Status" src="https://img.shields.io/badge/status-active-22c55e?style=flat-square">
  </picture>
  <img src="https://img.shields.io/badge/python-3.11+-3b82f6?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/llm-groq-ff6b6b?style=flat-square" alt="LLM">
  <img src="https://img.shields.io/badge/runtime-playwright-45ba4b?style=flat-square&logo=playwright&logoColor=white" alt="Playwright">
  <img src="https://img.shields.io/badge/license-MIT-64748b?style=flat-square" alt="License">
</p>

---

## Overview

```
┌─────────────────────────────────────────────────────┐
│                   User Request                      │
│           "Create a new user"                       │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              ┌───────────────────┐                   │
│              │   Agent Loop      │                   │
│              │  (executor.py)    │                   │
│              └────────┬──────────┘                   │
│                       │  observe page                │
│                       ▼                              │
│              ┌───────────────────┐                   │
│              │  LLM Engine       │                   │
│              │  (llm_engine.py)  │  ◄── Groq API     │
│              └────────┬──────────┘                   │
│                       │  decide next action          │
│                       ▼                              │
│              ┌───────────────────┐                   │
│              │  Playwright       │                   │
│              │  Executor         │  ──► Browser      │
│              └───────────────────┘                   │
└──────────────────────┬──────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────┐
│              IT Admin Panel (mock)                   │
│         ┌──────┐  ┌──────┐  ┌──────┐                │
│         │Login │→ │Dash. │→ │Tasks │                │
│         └──────┘  └──────┘  └──────┘                │
└─────────────────────────────────────────────────────┘
```

The agent operates in a **perception → reasoning → action** loop. At each step it scrapes the browser page, sends the context to a large language model, receives a structured JSON action, and executes it via Playwright — until the goal is met.

---

## Architecture

```
├── agent/
│   ├── main.py          CLI entry point. Accepts a task string.
│   ├── llm_engine.py    Groq LLM wrapper. Returns structured JSON actions.
│   └── executor.py      Playwright automation loop + page context scraper.
├── mock_panel/
│   └── panel.py         FastAPI mock IT admin panel (login, CRUD, password reset).
├── .env                 GROQ_API_KEY
└── requirements.txt
```

### Components

**`agent/main.py`** — Entry point. Reads a task from CLI args (default: `"Create a new user"`) and kicks off the agentic loop.

**`agent/llm_engine.py`** — Wraps Groq's `llama-3.3-70b-versatile` model. The system prompt instructs the LLM to act as an autonomous web agent that returns only valid JSON actions:

| Action     | Description                        |
|------------|------------------------------------|
| `goto`     | Navigate to a URL                  |
| `click`    | Click an element (CSS or `text=`)  |
| `fill`     | Type into an input field           |
| `select`   | Choose a dropdown option           |
| `wait`     | Pause 1s                          |
| `finish`   | Signal task completion             |

**`agent/executor.py`** — The core loop. Uses Playwright to:
1. Launch a Chromium browser (headed)
2. Navigate to the target URL
3. Scrape page context (URL, title, body text, interactive elements, visible messages)
4. Query the LLM for the next action
5. Execute the action
6. Detect repeated states (stuck protection — halts after 2 identical actions)
7. Repeat until `finish` or max 15 steps

**`mock_panel/panel.py`** — A FastAPI-based mock IT support panel with:
- `/login` — authentication (admin/admin)
- `/dashboard` — navigation hub
- `/create_user` — user registration form
- `/reset_password` — password reset form
- `/users` — user listing

---

## Getting Started

### Prerequisites

- Python 3.11+
- A [Groq API key](https://console.groq.com)

### Installation

```bash
# Clone the repo
git clone https://github.com/your-org/it-support-agent.git
cd it-support-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Set your API key
echo "GROQ_API_KEY=gsk_your_key_here" > .env
```

### Usage

**Terminal 1** — Start the mock admin panel:
```bash
python mock_panel/panel.py
# → http://localhost:8000
```

**Terminal 2** — Run the agent:
```bash
python agent/main.py "Create a new user"
```

Watch the browser automate itself as the LLM reasons through each step.

---

## Example Workflow

```
Request: "Create a new user"

Step 1  →  navigate to http://localhost:8000
            Thought: "I see a login form, need to authenticate"

Step 2  →  fill #username with "admin"
            fill #password with "admin"
            click #login-btn
            Thought: "Credentials submitted, waiting for redirect"

Step 3  →  click #nav-create-user
            Thought: "On the dashboard, navigating to user creation"

Step 4  →  fill #email with "jane@company.com"
            fill #name with "Jane Doe"
            select #role with "admin"
            click #submit-user-btn
            Thought: "Form submitted, confirming success"

Step 5  →  finish
            Reason: "User created successfully"
```

---

## Design Decisions

| Decision | Rationale |
|----------|-----------|
| **Headed browser** | Visual debugging — you see exactly what the LLM sees |
| **No hardcoded selectors** | The LLM infers field targets from page context, making the agent site-agnostic |
| **Stuck detection** | Prevents infinite loops when the LLM repeats itself |
| **Mock panel** | Isolated, deterministic environment for testing without touching real infrastructure |
| **JSON-only actions** | Constrained output format eliminates ambiguity in action execution |

---

## Roadmap

- [ ] Planner/Parser modules (bytecode stubs exist, source TBD)
- [ ] Headless mode flag
- [ ] Multi-task batching
- [ ] Real panel integrations (ServiceNow, Jira, Zendesk)
- [ ] Screenshot-based context (visual grounding)
- [ ] Confidence threshold gating

---

<p align="center">
  <sub>Built with Python, Playwright, and Groq.</sub>
</p>
