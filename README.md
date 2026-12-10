# VibePhrase

<p align="center">
  <strong>Your intent. Your voice. Better words.</strong>
</p>

<p align="center">
  A context-aware AI assistant for writing natural, personalized professional communication.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C" alt="LangGraph">
  <img src="https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google" alt="Google Gemini">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Status-In%20Development-orange" alt="In Development">
</p>

---

## Overview

Most AI writing tools generate polished text. However, professional communication requires more than grammatically correct sentences.

It requires understanding the context, identifying the user's intent, selecting relevant information, and communicating it in a way that sounds natural and personal.

**VibePhrase** is an AI-powered communication assistant designed to bridge that gap.

It uses personal context and writing preferences to help generate professional messages while preserving the user's individual voice.

The goal is simple: produce communication that sounds like something the user would actually write, not a generic AI-generated template.

## Core Use Cases

| Use Case | Description |
|---|---|
| Job Applications | Draft tailored application emails using a job description and relevant professional experience. |
| Recruiter Communication | Generate contextual replies to recruiter messages across email and professional platforms. |
| Professional Messaging | Compose clear, natural messages based on user intent and available context. |
| Personalized Writing | Adapt tone and writing style using examples of the user's actual communication. |

## Design Principles

- **Context before generation** — Understand the situation before drafting a response.
- **Personal voice** — Use writing samples to guide tone, structure and phrasing.
- **Factual accuracy** — Never invent skills, experience, achievements, metrics or commitments.
- **Intent preservation** — Improve expression without changing what the user wants to communicate.
- **Human-readable output** — Prefer clear, direct language over generic AI phrasing.
- **Controlled generation** — Validate important claims and request clarification when essential information is missing.

## How It Works

VibePhrase is designed around a structured workflow orchestrated with LangGraph.

```mermaid
flowchart TD
    A["User Input"] --> B["Load Profile & Writing Samples"]
    B --> C["Extract Context & Intent"]
    C --> D{"Information Sufficient?"}
    D -->|No| E["Request Clarification"]
    E --> C
    D -->|Yes| F["Plan Relevant Claims"]
    F --> G["Generate Draft"]
    G --> H["Validate Content"]
    H --> I{"Validation Passed?"}
    I -->|No| J["Controlled Revision"]
    J --> H
    I -->|Yes| K["Final Response"]
```

The workflow separates context extraction, claim planning, generation and validation instead of relying on a single unrestricted prompt.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Workflow Orchestration | LangGraph |
| LLM Integration | Google Gemini |
| Structured Outputs | Pydantic |
| Configuration | Python Dotenv |
| Testing | Pytest |

The architecture is intended to remain modular so that additional LLM providers and capabilities can be introduced without tightly coupling them to the communication workflow.

## Project Structure

```text
VibePhrase/
│
├── context_agent/
│   └──                 # Application and workflow modules
│
├── profile/
│   ├── personal_profile.md
│   └── writing_samples.md
│
├── evals/
│   └──                 # Evaluation cases and fixtures
│
├── scripts/
│   └──                 # Utility scripts
│
├── tests/
│   └──                 # Automated tests
│
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or later
- Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/iamswayam/VibePhrase.git
cd VibePhrase
```

### 2. Create a virtual environment

**Windows:**

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit your `.env` file or expose API credentials in source code.

### 5. Configure personal context

Update the files inside `profile/`:

- `personal_profile.md` — Professional background, skills and relevant information.
- `writing_samples.md` — Examples of your actual writing style and communication preferences.

Use accurate information. Writing samples should guide style, not serve as evidence for professional claims.

> **Note:** The application entry point and execution commands will be documented here as the CLI implementation is completed.

## Project Status

VibePhrase is currently under active development.

The initial focus is building a reliable, context-aware communication workflow with structured generation and deterministic validation.

Planned development areas include:

- Context extraction and missing-information handling.
- Claim planning with evidence-backed information.
- Personalized response generation.
- Deterministic validation and controlled revision.
- Evaluation of factual accuracy and writing quality.
- Human review and approval.

Features will be documented as they are implemented and tested.

## Development Philosophy

VibePhrase is being developed as a focused AI engineering project.

Rather than introducing multiple autonomous agents or unnecessary infrastructure, the initial architecture prioritizes:

1. Explicit workflow orchestration.
2. Predictable and testable behavior.
3. Evidence-grounded generation.
4. Separation of business logic and LLM integration.
5. Measurable evaluation of output quality.

## Contributing

Contributions, bug reports and suggestions are welcome.

If you would like to contribute:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Add or update relevant tests.
5. Submit a pull request with a clear description.

For significant changes, open an issue first to discuss the proposed approach.

## License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  <strong>VibePhrase</strong>
  <br>
  <sub>Better communication, without losing your voice.</sub>
</p>