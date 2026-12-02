# HN-Sage
### Multi-Source, Provider-Agnostic Retrieval-Augmented Generation (RAG) System

<p align="center">
  <strong>A Secure, Local-First AI Knowledge Engine and Data Warehouse for Technology Discussions</strong>
</p>

HN-Sage is a full-stack Retrieval-Augmented Generation (RAG) application that transforms discussions from **Hacker News** and **Lobsters** into a searchable, AI-powered knowledge base.

The system integrates multiple data sources through a modular ingestion architecture, stores and organizes information using SQLite, and retrieves relevant discussions through a hybrid search engine combining FAISS vector search and SQLite FTS5/BM25 keyword search.

Retrieved information is passed to a configurable Large Language Model (LLM), allowing users to ask natural-language questions and receive context-aware answers with source citations.

HN-Sage supports local AI inference through **Ollama** and cloud-based inference through **DeepSeek**, making the application adaptable to different deployment environments.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Key Features](#2-key-features)
3. [System Architecture](#3-system-architecture)
4. [Technical Implementation](#4-technical-implementation)
5. [Database and Data Warehouse](#5-database-and-data-warehouse)
6. [Project Structure](#6-project-structure)
7. [Installation and Setup](#7-installation-and-setup)
8. [Configuration](#8-configuration)
9. [Testing and Evaluation](#9-testing-and-evaluation)
10. [Security and Privacy](#10-security-and-privacy)
11. [Future Improvements](#11-future-improvements)
12. [Academic Project Information](#12-academic-project-information)

---

## 1. Project Overview

### The Problem

Technology discussions contain valuable technical knowledge, opinions, troubleshooting experiences, and community insights. However, this information is distributed across different platforms and can be difficult to search efficiently.

Traditional keyword-based search may also fail to identify relevant discussions when users describe a problem using different terminology.

Additionally, general-purpose AI models may produce inaccurate answers when responding without access to relevant source material.

### The Solution

HN-Sage addresses these challenges by combining:

- **Multi-source data integration** to collect discussions from Hacker News and Lobsters.
- **Hybrid information retrieval** to find relevant content using semantic and keyword-based search.
- **Retrieval-Augmented Generation** to ground AI responses in retrieved discussions.
- **Data warehousing and analytics** to organize information and generate analytical insights.
- **Provider-independent AI inference** to support both local and cloud-based language models.

### Project Objectives

- Develop a centralized knowledge base for technology discussions.
- Demonstrate multi-source integration using the Adapter Pattern.
- Implement hybrid retrieval using vector and keyword search.
- Apply RAG to generate context-aware AI responses.
- Design an operational database and analytical data warehouse.
- Provide a web-based interface for searching, interacting with AI, and viewing analytics.
- Demonstrate authentication, testing, and application security practices.

---

## 2. Key Features

### Artificial Intelligence and Emerging Technologies

- **Retrieval-Augmented Generation (RAG):** Uses retrieved discussions as supporting context for AI-generated answers.
- **Provider-Agnostic Inference:** Supports local inference through Ollama and cloud inference through DeepSeek.
- **Hybrid Search:** Combines FAISS dense vector retrieval with SQLite FTS5/BM25 keyword retrieval.
- **Reciprocal Rank Fusion (RRF):** Combines results from multiple retrieval methods into a unified ranking.
- **Maximal Marginal Relevance (MMR):** Reduces redundant passages and encourages result diversity.
- **Streaming Responses:** Uses Server-Sent Events (SSE) to progressively deliver AI-generated answers.
- **Source Citations:** Provides references to the discussions used to support generated responses.

### Data Engineering and Advanced Database Systems

- **Multi-Source Integration:** Collects discussions from Hacker News and Lobsters.
- **Adapter Pattern:** Normalizes different source formats into a unified data structure.
- **Operational Database:** Stores stories, comments, chunks, and related application data using SQLite.
- **Data Warehouse:** Implements a Star Schema for analytical queries.
- **ETL Pipeline:** Extracts operational data, transforms records, and loads analytical tables.
- **Analytics Dashboard:** Uses Chart.js to present visualizations based on warehouse data.
- **Database Migrations:** Uses versioned SQL migration files to manage schema changes.
- **Full-Text Search:** Uses SQLite FTS5 virtual tables and synchronization triggers.

### Full-Stack Development and System Integration

- **Web-Based Interface:** Provides login, search, AI chat, and analytics functionality.
- **FastAPI Backend:** Handles API requests, authentication, and application services.
- **Session Authentication:** Uses signed HTTP-only cookies and bcrypt password hashing.
- **Background Processing:** Uses an asynchronous task loop to periodically retrieve new discussions and update analytics.
- **RESTful API:** Exposes application functionality through API endpoints.
- **API Documentation:** Provides interactive Swagger documentation through `/docs`.

---

## 3. System Architecture

HN-Sage follows a modular, layered architecture that separates the frontend, backend services, data ingestion, retrieval, AI inference, and database operations.

### Architecture Overview

```mermaid
flowchart TB
    U["End Users"] --> FE["Web Application<br/>HTML / CSS / JavaScript"]

    FE <-->|"HTTP / SSE<br/>Session Cookies"| API["FastAPI Application"]

    API --> AUTH["Authentication<br/>Session Management"]
    API --> RET["Hybrid Retrieval Engine"]
    API --> LLM["LLM Provider Abstraction"]
    API --> ANA["Analytics Services"]

    SRC["Hacker News API"] --> AD["Source Adapters"]
    SRC2["Lobsters API"] --> AD

    AD --> ING["Ingestion Orchestrator"]
    ING --> DB[("Operational Database<br/>SQLite")]
    ING --> VEC[("FAISS Vector Index")]

    RET --> DB
    RET --> VEC
    RET --> FTS["SQLite FTS5 / BM25"]

    FTS --> RRF["Reciprocal Rank Fusion"]
    RET --> RRF
    RRF --> MMR["MMR Diversification"]
    MMR --> LLM

    LLM --> LOCAL["Ollama"]
    LLM --> CLOUD["DeepSeek API"]

    DB --> ETL["ETL Pipeline"]
    ETL --> DW[("Data Warehouse<br/>Star Schema")]
    DW --> ANA
    ANA --> DASH["Analytics Dashboard"]

    LLM --> API
    DASH --> FE
```

### Main Architectural Components

| Component | Responsibility |
|---|---|
| Frontend | Provides the user interface for authentication, searching, AI chat, and analytics. |
| FastAPI Backend | Coordinates application requests and connects the frontend to backend services. |
| Source Adapters | Retrieve and normalize discussions from external platforms. |
| Ingestion Orchestrator | Handles document processing, chunking, embedding, and storage. |
| Retrieval Engine | Performs semantic and keyword-based retrieval. |
| LLM Provider Layer | Connects the application to local or cloud AI providers. |
| Operational Database | Stores application records and searchable discussion data. |
| Data Warehouse | Stores structured analytical information using a Star Schema. |
| ETL Pipeline | Transfers and transforms operational data for analytical use. |

### Application Workflow

1. Users access the web application through their browser.
2. The frontend communicates with the FastAPI backend.
3. Users submit a question through the AI chat interface.
4. The retrieval engine searches the available discussion data.
5. FAISS and SQLite FTS5 produce semantic and keyword-based results.
6. RRF combines the rankings, and MMR diversifies the selected passages.
7. The selected context is passed to the configured LLM provider.
8. The generated response is streamed back to the frontend with supporting source references.

### Data Ingestion Workflow

1. Source adapters retrieve discussions from Hacker News and Lobsters.
2. Retrieved records are normalized into a common `RawDoc` structure.
3. The ingestion orchestrator processes the records.
4. Stories and comments are divided into searchable chunks.
5. Embeddings are generated for semantic retrieval.
6. Processed information is stored in the operational database and vector index.
7. The ETL pipeline transfers relevant information into the data warehouse.

---

## 4. Technical Implementation

### 4.1 Multi-Source Integration: Adapter Pattern

HN-Sage uses the Adapter Pattern to integrate external discussion platforms with different API structures.

Each source implements the `SourceAdapter` protocol, providing a consistent interface for retrieving records.

The ingestion system uses a unified `RawDoc` structure so that the processing pipeline does not need to depend on the original source format.

**Main components:**

- `base.py` – Defines the source adapter protocol.
- `hackernews.py` – Handles Hacker News data retrieval.
- `lobsters.py` – Handles Lobsters data retrieval.
- `orchestrator.py` – Processes normalized documents.

This architecture makes it easier to introduce additional discussion sources without redesigning the entire ingestion pipeline.

### 4.2 Hybrid Information Retrieval

HN-Sage combines two retrieval approaches:

| Retrieval Method | Technology | Purpose |
|---|---|---|
| Dense Retrieval | FAISS | Finds semantically similar discussions. |
| Sparse Retrieval | SQLite FTS5 / BM25 | Finds keyword-relevant discussions. |
| Rank Fusion | RRF | Combines results from both retrieval methods. |
| Diversification | MMR | Reduces redundant passages. |

**Reciprocal Rank Fusion (RRF)**

RRF combines the rankings generated by different retrieval methods.

\[
RRF(d)=\sum_{r\in R}\frac{1}{k+rank_r(d)}
\]

Where:

- \(d\) = Retrieved document.
- \(R\) = Set of retrieval rankings.
- \(rank_r(d)\) = Position of the document in a ranking.
- \(k\) = Ranking constant.

**Maximal Marginal Relevance (MMR)**

MMR selects passages based on both query relevance and their difference from passages already selected.

\[
MMR(D)=\lambda Sim(D,Q)
-(1-\lambda)\max_{D_j\in S}Sim(D,D_j)
\]

Where:

- \(D\) = Candidate document.
- \(Q\) = User query.
- \(S\) = Previously selected documents.
- \(\lambda\) = Relevance and diversity balance.

A higher lambda prioritizes relevance, while a lower lambda places more emphasis on diversity.

### 4.3 Provider-Agnostic AI Integration

The `src/core/llm.py` module abstracts the language model provider from the rest of the application.

HN-Sage supports:

- **Ollama:** Local inference using models such as Llama 3.2.
- **DeepSeek:** Cloud-based inference through an OpenAI-compatible API client.

The application selects the provider through environment configuration.

This design reduces dependency on a single AI service and allows the inference backend to be changed without redesigning the retrieval system.

### 4.4 Data Warehouse and ETL

The project implements an analytical data warehouse using a Star Schema.

The ETL process:

1. Extracts records from the operational database.
2. Transforms source, author, and time information.
3. Resolves dimension keys and prepares fact records.
4. Loads the resulting records into the warehouse tables.

The warehouse supports analytical queries and dashboard visualizations without relying exclusively on the operational database.

---

## 5. Database and Data Warehouse

HN-Sage separates transactional storage from analytical storage to support both application operations and reporting.

### 5.1 Operational Database (OLTP)

**Technology:** SQLite

The operational database stores the application's primary records and supports search and ingestion operations.

Key features include:

- **WAL Mode:** Improves read/write concurrency.
- **Foreign Keys:** Maintains relationships between related records.
- **FTS5 Virtual Tables:** Supports full-text keyword searching.
- **Synchronization Triggers:** Keep the full-text index synchronized with source records.
- **Versioned Migrations:** Manage database schema changes through SQL migration files.

### 5.2 Data Warehouse (OLAP)

The analytical database uses a Star Schema consisting of a central fact table and supporting dimension tables.

| Table | Description |
|---|---|
| `dw_fact_stories` | Stores story-level metrics, including score and comment counts. |
| `dw_dim_source` | Identifies the discussion platform, such as Hacker News or Lobsters. |
| `dw_dim_author` | Stores normalized author information. |
| `dw_dim_time` | Stores date-related attributes such as year, month, and day. |

**Fact table grain:** One row per story.

### 5.3 ETL Pipeline

The ETL implementation is located at:

`src/scripts/etl.py`

Its responsibilities include:

- Extracting information from the operational `stories` table.
- Transforming dates into `time_key` values using the `YYYYMMDD` format.
- Resolving dimension foreign keys.
- Loading records into the warehouse fact and dimension tables.

The ETL process is also scheduled to run through the application's background task loop.

### 5.4 Database Architecture

```mermaid
erDiagram
    DW_DIM_SOURCE ||--o{ DW_FACT_STORIES : identifies
    DW_DIM_AUTHOR ||--o{ DW_FACT_STORIES : authors
    DW_DIM_TIME ||--o{ DW_FACT_STORIES : dates

    DW_DIM_SOURCE {
        int source_key PK
        string source_name
    }

    DW_DIM_AUTHOR {
        int author_key PK
        string author_name
    }

    DW_DIM_TIME {
        int time_key PK
        int year
        int month
        int day
    }

    DW_FACT_STORIES {
        int story_key PK
        int source_key FK
        int author_key FK
        int time_key FK
        int score
        int comment_count
    }
```

*Note: This illustrates the analytical Star Schema. The operational database contains additional application-specific tables.*

---

## 6. Project Structure

```text
HN-Sage/
│
├── data/                       # Generated local database files
│   ├── hn.db                   # Operational database and warehouse
│   └── hn.faiss                # FAISS vector index
│
├── migrations/                 # Versioned SQL migrations
│   ├── 000_init_v1.sql
│   ├── 001_v2_schema.sql
│   └── 002_warehouse.sql
│
├── src/
│   ├── main.py                 # FastAPI entry point and background tasks
│   ├── config.py               # Environment configuration
│   ├── db.py                   # Database connections and migrations
│   │
│   ├── api/
│   │   ├── auth.py             # Login, logout, and session logic
│   │   └── routes.py           # API endpoints
│   │
│   ├── core/
│   │   ├── retrieval.py        # Hybrid search, RRF, and MMR
│   │   └── llm.py              # LLM provider abstraction
│   │
│   ├── ingest/
│   │   ├── orchestrator.py     # Chunking, embeddings, and storage
│   │   └── sources/
│   │       ├── hackernews.py   # Hacker News adapter
│   │       └── lobsters.py     # Lobsters adapter
│   │
│   └── scripts/
│       ├── etl.py              # Data warehouse ETL
│       └── eval.py             # Retrieval evaluation
│
├── static/
│   ├── index.html              # Main application interface
│   ├── login.html              # Authentication interface
│   ├── style.css               # Application styling
│   └── app.js                  # Frontend functionality
│
├── tests/
│   └── test_system.py          # Unit and integration tests
│
├── requirements.txt
├── .env                        # Local environment variables
├── .gitignore
└── README.md
```

---

## 7. Installation and Setup

### Prerequisites

Before running HN-Sage, ensure the following are installed:

- Python 3.10 or newer
- Git
- pip
- Ollama (for local AI inference)
- A DeepSeek API key (for cloud inference)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd HN-Sage
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project's root directory.

Example configuration for DeepSeek:

```env
# LLM Provider
LLM_PROVIDER=openai
LLM_API_KEY=your-deepseek-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# Session Security
SESSION_SECRET=replace-with-a-secure-random-secret
```

For local inference, see the configuration section below.

### Step 5: Prepare Local AI Inference (Optional)

If using Ollama:

```bash
ollama pull llama3.2
```

Make sure the Ollama service is running before starting the application.

### Step 6: Ingest Discussion Data

Run the source ingestion modules:

```bash
python -m src.ingest.sources.hackernews
python -m src.ingest.sources.lobsters
```

These commands retrieve and process discussion data from the supported platforms.

### Step 7: Start the Application

```bash
uvicorn src.main:app --reload
```

Open the application in your browser:

**http://localhost:8000**

Interactive API documentation:

**http://localhost:8000/docs**

---

## 8. Configuration

### 8.1 Switching AI Providers

HN-Sage supports different inference providers through environment variables.

**Local Inference — Ollama**

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
```

This configuration uses a locally running Ollama model.

**Cloud Inference — DeepSeek**

```env
LLM_PROVIDER=openai
LLM_API_KEY=your-deepseek-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

This configuration uses DeepSeek through the configured OpenAI-compatible client.

### 8.2 Retrieval Modes

The retrieval engine supports different configurations for evaluating search performance.

| Mode | Configuration | Description |
|---|---|---|
| Vector | `vector` | Uses FAISS semantic retrieval only. |
| BM25 | `bm25` | Uses SQLite FTS5 keyword retrieval only. |
| Hybrid | `hybrid` | Combines vector and keyword retrieval using RRF. |

**Windows PowerShell:**

```powershell
$env:RETRIEVAL_MODE="vector"
```

```powershell
$env:RETRIEVAL_MODE="bm25"
```

```powershell
$env:RETRIEVAL_MODE="hybrid"
```

The default retrieval mode is `hybrid`.

### 8.3 Resetting Environment Variables

To clear the configuration overrides in Windows PowerShell:

```powershell
Remove-Item Env:LLM_PROVIDER -ErrorAction SilentlyContinue
Remove-Item Env:LLM_API_KEY -ErrorAction SilentlyContinue
Remove-Item Env:LLM_BASE_URL -ErrorAction SilentlyContinue
Remove-Item Env:LLM_MODEL -ErrorAction SilentlyContinue
Remove-Item Env:RETRIEVAL_MODE -ErrorAction SilentlyContinue
```

---

## 9. Testing and Evaluation

HN-Sage includes automated tests and a retrieval evaluation framework to assess application reliability and search quality.

### 9.1 Unit and Integration Tests

Run the test suite using:

```bash
python -m pytest tests/test_system.py -v
```

The project test suite is designed to cover:

- Database functionality.
- API behavior.
- Retrieval engine operations.
- Integration between application components.

The current project documentation specifies eight automated tests, consisting of five unit tests and three integration tests.

### 9.2 Retrieval Evaluation

Run the evaluation framework:

```bash
python -m src.scripts.eval
```

The evaluation compares different retrieval configurations using:

| Metric | Purpose |
|---|---|
| Hit Rate / Recall@5 | Measures whether relevant results appear among the top five retrieved results. |
| Mean Reciprocal Rank (MRR) | Measures how highly the first relevant result is ranked. |
| Latency | Measures the time required to perform retrieval. |

These metrics help evaluate the effectiveness and performance of vector, keyword, and hybrid retrieval.

---

## 10. Security and Privacy

### 10.1 Authentication

HN-Sage implements session-based authentication.

Security mechanisms include:

- **Password Hashing:** Uses bcrypt through Passlib to avoid storing passwords in plain text.
- **Signed Sessions:** Uses signed cookies through itsdangerous.
- **HTTP-Only Cookies:** Prevents client-side JavaScript from directly accessing the session cookie.

Additional production security considerations include HTTPS, secure cookie settings, appropriate SameSite configuration, CSRF protection, and rate limiting.

### 10.2 Data Privacy

HN-Sage follows a local-first approach.

**Local operation:**
- SQLite database files are stored locally.
- FAISS vector indexes are stored locally.
- Ollama performs inference on the local machine.

**Cloud inference warning:**

When `LLM_PROVIDER=openai` is configured for DeepSeek, the user's prompt and retrieved discussion context are transmitted to the configured API provider for inference.

Users should consider the data-handling policies of the selected provider before enabling cloud inference.

### 10.3 Credential Management

- Store API keys and session secrets in environment variables.
- Do not commit `.env` files to version control.
- Replace development credentials before deployment.
- Use strong, randomly generated session secrets.
- Never expose API keys in frontend JavaScript.

---

## 11. Future Improvements

Potential extensions to HN-Sage include:

- **Additional Data Sources:** Integrate Reddit, Stack Overflow, GitHub Discussions, and other technology communities.
- **Advanced Retrieval:** Explore reranking models and more advanced hybrid retrieval strategies.
- **Improved Analytics:** Add topic clustering, trend analysis, and discussion sentiment analysis.
- **User Personalization:** Introduce saved searches, conversation history, and personalized recommendations.
- **Scalability:** Support larger datasets and more efficient background processing.
- **Monitoring:** Add application logging, performance monitoring, and ingestion status tracking.
- **Deployment:** Containerize the application using Docker and support production deployment.

---

## 12. Academic Project Information

HN-Sage is developed as a final project demonstrating concepts and practical applications from the following subjects:

| Subject | Concepts Demonstrated |
|---|---|
| Application Development and Emerging Technologies (ICS 106) | Artificial intelligence, RAG, LLM integration, and emerging technologies. |
| Systems Integration and Architecture (SIA) | API integration, Adapter Pattern, modular architecture, and service orchestration. |
| Advanced Database Systems (ADS) | SQLite, FTS5, database migrations, data warehousing, Star Schema, and ETL. |
| Full Stack Web Development (FSWD) | Frontend development, FastAPI, authentication, REST APIs, and SSE. |

### Project Outcomes

- A functional, integrated web application.
- A centralized knowledge base for multi-source technology discussions.
- Context-aware AI responses supported by retrieved information.
- A hybrid retrieval system combining semantic and keyword search.
- A structured data warehouse for analytical reporting.
- A modular and maintainable application architecture.

---

<p align="center">
  <strong>HN-Sage — Turning Community Discussions into Searchable Knowledge.</strong>
</p>
