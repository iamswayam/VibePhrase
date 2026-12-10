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

## Overview

VibePhrase generates professional messages from your intent and available context. It uses writing samples and personal-profile data to preserve a natural, individualized voice rather than producing a generic AI template.

The workflow is designed to keep facts separate from writing style, so professional claims come only from the user's profile and source material.

## Features

- Context-aware job application emails
- Recruiter reply drafting
- Tone guidance from user-written examples
- Structured Pydantic outputs
- LangGraph-based workflow orchestration
- Evidence-grounded generation with controlled revision
- Single-prompt baseline script for workflow comparisons
- A modular LLM integration that is designed for additional providers

## How It Works

VibePhrase separates context extraction, generation, and validation instead of relying on an unrestricted prompt.

```mermaid
flowchart TD
    A[User input] --> B[Load profile and writing samples]
    B --> C[Extract context and intent]
    C --> D{Is the information sufficient?}
    D -->|No| E[Request clarification]
    E --> C
    D -->|Yes| F[Plan evidence-backed claims]
    F --> G[Generate a structured draft]
    G --> H[Validate content]
    H --> I{Validation passed?}
    I -->|No| J[Revise with constraints]
    J --> H
    I -->|Yes| K[Return final response]
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12+ |
| Workflow orchestration | LangGraph |
| LLM | Google Gemini |
| Structured output | Pydantic |
| Configuration | Python Dotenv |
| Testing | Pytest |

## Project Structure

```text
VibePhrase/
├── context_agent/
│   ├── cli.py             # Command-line interface
│   ├── graph.py           # LangGraph workflow
│   ├── nodes.py           # Workflow nodes
│   ├── llm.py             # Provider integration
│   ├── profile.py         # Profile loading
│   ├── prompts.py         # System and user prompts
│   └── schemas.py         # Structured output models
├── profile.example/       # Safe profile templates
│   ├── personal_profile.md
│   └── writing_samples.md
├── evals/                 # Evaluation cases and fixtures
├── scripts/
│   └── baseline.py        # Single-prompt comparison baseline
├── tests/                 # Automated tests
├── .env.example
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or later
- A Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone https://github.com/iamswayam/VibePhrase.git
cd VibePhrase
```

### 2. Create a virtual environment

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows:**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure the environment

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Set your API key in `.env`:

```env
GOOGLE_API_KEY=your-key-here
CONTEXT_AGENT_PROVIDER=gemini
CONTEXT_AGENT_MODEL=gemini-3.8-flash
CONTEXT_AGENT_TEMPERATURE=0.7
```

Only the `gemini` provider is implemented currently. Never commit `.env` or expose API credentials in source code.

### 5. Create your profile

Copy the example profile directory:

```bash
cp -R profile.example profile
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse profile.example profile
```

Then edit:

- `profile/personal_profile.md` — Your factual professional background, skills, and other claims the assistant is allowed to use.
- `profile/writing_samples.md` — Examples that guide tone and phrasing.

The profile directory is git-ignored, so personal information will not be included in commits. Use accurate facts and review all generated claims before sending a message.

## Usage

The CLI accepts source content from a file or standard input.

### Job application email

```bash
python -m context_agent --mode job --source job.txt
```

### Recruiter reply

```bash
python -m context_agent --mode reply --source recruiter.txt --instructions "Decline politely and leave the door open for future roles"
```

To read source content from standard input:

```bash
cat recruiter.txt | python -m context_agent --mode reply --source - --instructions "Ask for more details about the role"
```

Use `--profile-dir` to point to another profile directory:

```bash
python -m context_agent --mode job --source job.txt --profile-dir profile.example
```

For the other options:

```bash
python -m context_agent --help
```

## Development

Run the test suite:

```bash
python -m pytest
```

Run the single-prompt baseline:

```bash
python scripts/baseline.py --mode job --source job.txt
```

## Project Status

VibePhrase is under active development. The current implementation supports CLI-driven job application and recruiter reply generation. Context handling, factual validation, evaluation, and provider configuration remain areas of ongoing work.

Planned improvements include:

- Missing-information follow-up questions
- Stronger evidence-backed claim validation
- Better evaluation datasets and quality metrics
- Additional LLM providers
- A web or desktop interface
- Human review and approval workflows

## Contributing

Contributions, bug reports, and suggestions are welcome.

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
