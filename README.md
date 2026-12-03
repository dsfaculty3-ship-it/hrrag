# HR Policy RAG Assistant

A production-oriented **Retrieval-Augmented Generation (RAG)** assistant that answers employee questions about company HR policies through a Streamlit chat interface. Answers are grounded in the policy documents, with security guardrails and automated evaluation built in.

## Overview

Employees often struggle to find answers buried in long HR policy documents. This assistant retrieves the most relevant policy passages and uses an LLM agent to generate accurate, source-grounded answers, and declines to answer when the policies don't cover the question.

**Policies covered (10 documents):**

- Code of Conduct
- Exit Process
- Holidays
- Leave Policy
- Maternity / Paternity
- Notice Period
- Probation
- Reimbursement
- Travel & Expense
- Work From Home

## Features

- Chat-style web UI built with Streamlit, with conversation history
- Semantic search over HR policy documents
- Answers grounded in retrieved context, no hallucinated policies
- Security guardrails against prompt injection and out-of-scope requests
- Easy to extend: drop new policy files into `data/`
- Query and response logging in `logs/`
- LLM-as-judge evaluation of answer quality
- Automated `pytest` smoke tests for CI
- AWS deployment ready

## Tech Stack

| Component        | Technology                                |
| ---------------- | ----------------------------------------- |
| Orchestration    | LangChain                                 |
| LLM              | Groq (`openai/gpt-oss-120b`) via ChatGroq |
| Embeddings       | Jina (`jina-embeddings-v3`)               |
| Vector Store     | Qdrant Cloud                              |
| UI               | Streamlit                                 |
| Evaluation       | openevals (LLM-as-judge)                  |
| Testing          | pytest                                    |
| Language         | Python                                    |
| Deployment       | AWS                                       |

## Project Structure

```
hrrag/
├── data/                                   # HR policy .txt files (add new policies here)
├── hr_assistant/                           # Core package
│   └── pipeline.py                         # build_hr_assistant() and ask()
├── src/end_to_end_hr_rag_policy_assistant/ # End-to-end pipeline code
├── logs/                                   # Application logs
├── app.py                                  # Streamlit chat UI
├── main.py                                 # Script entry point
├── pyproject.toml                          # Project configuration
├── requirements.txt                        # Dependencies
├── .python-version                         # Python version
├── .gitignore
├── 1.png, 2.png                            # Screenshots
└── README.md
```

## Architecture

```
HR policy .txt files
        │
        ▼
  Chunking + Jina embeddings
        │
        ▼
   Qdrant Cloud (vector store)
        │
User question ──► Guardrails ──► Retriever ──► ChatGroq (gpt-oss-120b) ──► Grounded answer
        ▲                                                                        │
        └──────────────────────── Streamlit chat UI ◄────────────────────────────┘
```

## Getting Started

### Prerequisites

- Python (see `.python-version`)
- A [Groq](https://console.groq.com) API key
- A [Jina AI](https://jina.ai) API key
- A [Qdrant Cloud](https://cloud.qdrant.io) cluster URL and API key

### Installation

```bash
git clone https://github.com/dsfaculty3-ship-it/hrrag.git
cd hrrag

# Create and activate a virtual environment
python -m venv hrragenv
hrragenv\Scripts\activate          # Windows
# source hrragenv/bin/activate     # macOS / Linux

pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the project root (never commit it):

```env
GROQ_API_KEY=your_groq_api_key
JINA_API_KEY=your_jina_api_key
QDRANT_URL=your_qdrant_cluster_url
QDRANT_API_KEY=your_qdrant_api_key
```

### Run the App

```bash
streamlit run app.py
```

On first launch the assistant is set up once and cached, so later questions respond faster. Then open the local URL Streamlit prints (usually `http://localhost:8501`) and start asking questions, for example:

- *How many days of casual leave do I get?*
- *What is the notice period during probation?*
- *Can I work from home on Fridays?*

## Adding New Policy Documents

1. Place the new `.txt` policy file in the `data/` folder.
2. Restart the Streamlit app so the assistant is rebuilt with the new content.
3. Ask a question about the new policy to confirm it is retrieved.

## Security Guardrails

- Input checks to block prompt-injection and jailbreak attempts
- Responses restricted to the HR policy context
- Polite refusal for questions outside the policy documents
- Secrets are kept in `.env` and excluded from version control

## Testing & Evaluation

Run the smoke tests with:

```bash
pytest
```

In CI, these tests run before the evaluation, build and deploy steps. Answer quality is then assessed with LLM-as-judge evaluators from `openevals`, with the judge model calling Groq directly. Metrics include correctness and groundedness against the retrieved policy context.

## Screenshots

![Screenshot 1](1.png)
![Screenshot 2](2.png)

## Deployment (AWS)

The app is designed to be deployed on AWS. Store API keys in environment variables or AWS Secrets Manager rather than in the codebase.

## Roadmap

- Support PDF and DOCX policy files
- Role-based access to policies
- Automated evaluation in CI

## Author

**Mayur Salunke**
