# HN-Sage
### Multi-Source, Provider-Agnostic Retrieval-Augmented Generation System

**Turning Distributed Technology Discussions into Searchable, AI-Powered Knowledge**

> **Live Deployment:** [HN-Sage](https://hn-sage-production.up.railway.app)  
> Access is invitation-only. Submit an access request through `/request-invite` or use the credentials provided with the project submission.

HN-Sage is a full-stack Retrieval-Augmented Generation (RAG) application that transforms discussions from **Hacker News** and **Lobsters** into a centralized, searchable knowledge base.

By combining multi-source data integration, hybrid information retrieval, and Large Language Model (LLM) inference, HN-Sage allows users to explore technical discussions and ask natural-language questions with answers grounded in retrieved source material.

Beyond AI-powered search, the application incorporates an operational database, a Star Schema data warehouse, an ETL pipeline, an interactive analytics dashboard, session-based authentication, invitation management, usage quotas, and automated background processing.

HN-Sage follows a local-first approach with support for local inference through **Ollama** and cloud inference through **DeepSeek** and compatible API providers.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Core Features](#2-core-features)
3. [System Architecture](#3-system-architecture)
4. [Technical Implementation](#4-technical-implementation)
5. [Database and Data Warehouse](#5-database-and-data-warehouse)
6. [Retrieval Evaluation](#6-retrieval-evaluation)
7. [Project Structure](#7-project-structure)
8. [Installation and Setup](#8-installation-and-setup)
9. [Configuration](#9-configuration)
10. [API Reference](#10-api-reference)
11. [Testing](#11-testing)
12. [Architectural Design Decisions](#12-architectural-design-decisions)
13. [Security and Privacy](#13-security-and-privacy)
14. [Limitations and Future Development](#14-limitations-and-future-development)
15. [Academic Project Context](#15-academic-project-context)

---

## 1. Project Overview

### 1.1 Background

Online technology communities generate substantial amounts of technical knowledge through discussions, questions, troubleshooting experiences, and shared discoveries.

Platforms such as Hacker News and Lobsters contain valuable information, but their discussions are distributed across separate services. Finding relevant information often requires users to search multiple platforms and manually examine lengthy threads.

Traditional keyword-based search also has limitations. A user may describe a problem differently from how it was originally discussed, making relevant information difficult to discover.

At the same time, general-purpose LLMs can generate inaccurate or unsupported responses when they lack access to relevant source material.

### 1.2 Proposed Solution

HN-Sage addresses these challenges by integrating multiple discussion sources, advanced retrieval techniques, and generative AI into one application.

The system follows a structured processing pipeline:

| Stage | Description |
|---|---|
| Data Integration | Collects discussions from Hacker News and Lobsters through source-specific adapters. |
| Data Processing | Normalizes records, divides discussions into searchable passages, and generates embeddings. |
| Information Retrieval | Combines semantic vector search and keyword-based retrieval. |
| AI Generation | Supplies retrieved context to a configurable LLM to generate responses. |
| Data Analytics | Processes operational records through ETL into a Star Schema data warehouse. |
| Presentation | Provides AI chat, search, discussion browsing, and analytical visualizations through a web interface. |

### 1.3 Project Objectives

- Develop a centralized knowledge base for technology discussions.
- Integrate heterogeneous external data sources using the Adapter Pattern.
- Implement hybrid retrieval using FAISS and SQLite FTS5.
- Apply RAG to generate responses grounded in retrieved source material.
- Support multiple LLM providers through a configurable interface.
- Design an operational database and analytical data warehouse.
- Implement an ETL pipeline and interactive analytics dashboard.
- Develop a full-stack web application with authentication and administrative functionality.
- Evaluate retrieval performance using a predefined golden dataset.

---

## 2. Core Features

### 2.1 Artificial Intelligence and Information Retrieval

| Feature | Description |
|---|---|
| Retrieval-Augmented Generation | Combines retrieved discussions with LLM generation to provide context-grounded responses. |
| Hybrid Search | Combines dense vector retrieval and sparse keyword retrieval. |
| Reciprocal Rank Fusion | Combines rankings from different retrieval methods into a unified result list. |
| Maximal Marginal Relevance | Balances relevance and diversity to reduce repetitive retrieval results. |
| Provider Abstraction | Supports local Ollama inference and cloud-based compatible API providers. |
| Streaming Generation | Progressively delivers AI responses using NDJSON. |
| Source References | Provides links to the discussions used as supporting context. |
| Article Summarization | Extracts and summarizes content from supported HTML and PDF URLs. |

### 2.2 Data Engineering and Advanced Database Systems

- **Multi-Source Integration:** Retrieves discussion content from Hacker News and Lobsters.
- **Adapter Pattern:** Normalizes source-specific records into a common internal structure.
- **Passage-Level Processing:** Divides discussion content into searchable units.
- **Incremental Ingestion:** Uses content hashing to identify changed records and avoid unnecessary re-embedding.
- **Operational Database:** Stores application and discussion records using SQLite.
- **Full-Text Search:** Uses SQLite FTS5 and synchronization triggers.
- **Data Warehouse:** Organizes analytical information through a Star Schema.
- **ETL Pipeline:** Extracts, transforms, and loads records into warehouse tables.
- **Analytics Dashboard:** Visualizes warehouse information through Chart.js.
- **Database Migrations:** Applies versioned SQL schema changes.

### 2.3 Full-Stack Development and System Integration

- **Web Application:** Provides authentication, discussion browsing, search, AI chat, and analytics.
- **FastAPI Backend:** Handles application requests and coordinates backend services.
- **Session Authentication:** Supports invitation-gated registration, login, and session verification.
- **Password Security:** Uses bcrypt password hashing and signed HTTP-only cookies.
- **Administration:** Provides invitation management, user roles, AI usage analytics, and maintenance operations.
- **Usage Quotas:** Tracks and limits AI requests according to account-level allowances.
- **Background Processing:** Periodically refreshes discussion sources, updates the warehouse, and maintains the retrieval index.
- **Unified Application Serving:** FastAPI serves both the frontend and backend API.
- **API Documentation:** Provides interactive OpenAPI/Swagger documentation through `/docs`.

---

## 3. System Architecture

HN-Sage follows a modular, layered architecture. Each major component has a defined responsibility, allowing data ingestion, retrieval, AI inference, database operations, and frontend functionality to evolve independently.

### 3.1 Architecture Diagram

```mermaid
flowchart TB
    USER["End Users"]

    subgraph PRESENTATION["Presentation Layer"]
        WEB["Web Application<br/>HTML / CSS / JavaScript"]
        FEATURES["Authentication | Search | AI Chat | Analytics | Admin"]
        WEB --> FEATURES
    end

    subgraph APPLICATION["Application Layer"]
        API["FastAPI Application"]
        AUTH["Authentication and Sessions"]
        ROUTES["API Routes"]
        ADMIN["Administration Services"]
        API --> AUTH
        API --> ROUTES
        API --> ADMIN
    end

    subgraph CORE["Core Application Services"]
        RET["Hybrid Retrieval Engine"]
        LLM["LLM Provider Abstraction"]
        ANALYTICS["Analytics Services"]
    end

    subgraph INTEGRATION["Data Integration Layer"]
        HN["Hacker News Adapter"]
        LOB["Lobsters Adapter"]
        ORCH["Ingestion Orchestrator"]
        HN --> ORCH
        LOB --> ORCH
    end

    subgraph STORAGE["Storage Layer"]
        DB[("SQLite Operational Database")]
        FAISS[("FAISS Vector Index")]
        FTS["SQLite FTS5 / BM25"]
        DW[("Star Schema Data Warehouse")]
    end

    subgraph PROVIDERS["LLM Providers"]
        LOCAL["Ollama"]
        CLOUD["DeepSeek / Compatible API"]
    end

    USER --> WEB
    WEB <-->|"HTTP / NDJSON"| API

    ROUTES --> RET
    ROUTES --> LLM
    ROUTES --> ANALYTICS
    ADMIN --> DB

    RET --> DB
    RET --> FAISS
    RET --> FTS

    ORCH --> DB
    ORCH --> FAISS

    LLM --> LOCAL
    LLM --> CLOUD

    DB -->|"ETL Pipeline"| DW
    DW --> ANALYTICS
```

### 3.2 Architectural Layers

| Layer | Main Components | Responsibility |
|---|---|---|
| Presentation | HTML, CSS, JavaScript | User interaction and data visualization. |
| Application | FastAPI, routes, authentication, administration | Request handling and application coordination. |
| Integration | Hacker News and Lobsters adapters | External data retrieval and normalization. |
| Processing | Ingestion orchestrator | Chunking, embedding, and index maintenance. |
| Retrieval | FAISS, FTS5, RRF, MMR | Finding and ranking relevant information. |
| AI Inference | Ollama, DeepSeek | Generating responses using retrieved context. |
| Operational Storage | SQLite | Transactional and application data. |
| Analytical Storage | Star Schema warehouse | Reporting and analytical queries. |

### 3.3 Data Ingestion Workflow

1. Source adapters retrieve discussion records from external platforms.
2. Each adapter normalizes its records into a common `RawDoc` structure.
3. The ingestion orchestrator processes stories and comments.
4. Discussion content is divided into searchable chunks.
5. Content hashes identify new or modified content.
6. Embeddings are generated for content that requires indexing.
7. Processed records and vector representations are stored.
8. The ETL process transfers relevant operational records into the data warehouse.

### 3.4 RAG Query Workflow

1. A user submits a natural-language question through the web interface.
2. FastAPI receives the request and passes it to the retrieval service.
3. FAISS performs semantic vector retrieval.
4. SQLite FTS5 performs keyword-based retrieval.
5. Reciprocal Rank Fusion combines the search rankings.
6. Maximal Marginal Relevance helps select diverse context.
7. The selected information is assembled into an LLM prompt.
8. The configured provider generates a response.
9. The backend streams the answer and supporting references to the frontend.

---

## 4. Technical Implementation

### 4.1 Multi-Source Integration: Adapter Pattern

Hacker News and Lobsters have different API structures and data representations. Directly coupling the ingestion pipeline to each source would make the application more difficult to maintain and extend.

HN-Sage addresses this using the **Adapter Pattern**.

Each source implements the `SourceAdapter` protocol, providing a consistent interface for retrieving and processing external data.

The adapters convert source-specific records into normalized internal structures:

- `RawDoc`
- `RawComment`
- `SourceAdapter`

The ingestion orchestrator processes these normalized structures without depending on the original platform's API format.

**Implementation files:**

| File | Responsibility |
|---|---|
| `sources/base.py` | Defines shared structures and the source adapter protocol. |
| `sources/hackernews.py` | Handles Hacker News data retrieval. |
| `sources/lobsters.py` | Handles Lobsters data retrieval. |
| `orchestrator.py` | Coordinates processing, chunking, embedding, and storage. |

This separation allows additional sources to be integrated without redesigning the retrieval engine.

### 4.2 Passage-Level Processing and Incremental Ingestion

Instead of indexing an entire discussion as one large document, HN-Sage divides discussions into smaller searchable units.

The processing approach includes:

- A title and story-content chunk.
- Individual comment chunks.

This allows the retrieval engine to identify relevant discussion content without necessarily returning an entire thread.

HN-Sage also uses content hashing to detect changes. When a chunk remains unchanged, the system can avoid unnecessary embedding operations.

### 4.3 Hybrid Information Retrieval

HN-Sage combines two complementary retrieval methods.

| Retrieval Method | Technology | Purpose |
|---|---|---|
| Dense Retrieval | FAISS | Finds semantically related information. |
| Sparse Retrieval | SQLite FTS5 / BM25 | Finds keyword-relevant information. |
| Rank Fusion | RRF | Combines retrieval rankings. |
| Diversification | MMR | Balances relevance and diversity. |

#### Dense Retrieval: FAISS

Dense retrieval converts discussion content and user queries into numerical embeddings using a sentence-transformer model.

The default embedding model is:

`all-MiniLM-L6-v2`

This model produces 384-dimensional embeddings.

FAISS performs similarity search over the stored vectors, allowing HN-Sage to retrieve conceptually related discussions even when the exact search terms differ.

#### Sparse Retrieval: SQLite FTS5 and BM25

Sparse retrieval uses SQLite's Full-Text Search extension to identify relevant content through keyword matching.

BM25 ranking helps prioritize results according to their lexical relevance.

This complements semantic search, particularly when users search for technical terms, specific names, or phrases.

#### Reciprocal Rank Fusion (RRF)

FAISS and BM25 produce rankings using different relevance measurements. Combining their raw scores directly can lead to inconsistent ranking behavior.

HN-Sage uses Reciprocal Rank Fusion to combine the rankings.

\[
RRF(d)=\sum_{r\in R}\frac{1}{k+rank_r(d)}
\]

Where:

- \(d\) = Candidate document.
- \(R\) = Set of retrieval rankings.
- \(rank_r(d)\) = Position of the document in ranking \(r\).
- \(k\) = Ranking constant.

RRF prioritizes documents that appear near the top of multiple retrieval rankings.

#### Maximal Marginal Relevance (MMR)

MMR helps balance query relevance and diversity when selecting retrieved information.

\[
MMR(D)=\lambda Sim(D,Q)
-(1-\lambda)\max_{D_j\in S}Sim(D,D_j)
\]

Where:

- \(D\) = Candidate document.
- \(Q\) = User query.
- \(S\) = Previously selected documents.
- \(\lambda\) = Relevance/diversity parameter.

A higher lambda emphasizes relevance, while a lower lambda places greater emphasis on diversity.

### 4.4 Provider-Agnostic LLM Integration

The `src/core/llm.py` module separates language-model inference from the retrieval and application layers.

HN-Sage supports:

| Provider | Technology | Execution |
|---|---|---|
| Local inference | Ollama | Runs on the host machine. |
| Cloud inference | DeepSeek | Uses a compatible remote API. |

The provider is selected through environment configuration.

This approach reduces dependency on a single AI service and allows the inference provider to be changed without redesigning the retrieval engine.

### 4.5 Streaming Responses

HN-Sage delivers generated responses incrementally.

The backend uses newline-delimited JSON:

`application/x-ndjson`

Each streamed response can be processed by the frontend as it arrives, rather than waiting for the complete generation to finish.

This improves responsiveness during longer AI interactions.

### 4.6 On-Demand Article Summarization

HN-Sage supports summarization of external article URLs.

The backend extracts text from supported HTML and PDF documents and passes the extracted content to the configured LLM provider.

The resulting summary is streamed back to the frontend.

Requests are validated before fetching. Only HTTP and HTTPS schemes are accepted, and hosts resolving to private, loopback, or link-local address space are rejected to reduce the risk of server-side request forgery (SSRF).

This extends the application beyond its indexed discussion database by allowing users to summarize individual external documents.

---

## 5. Database and Data Warehouse

HN-Sage separates operational data management from analytical reporting through an operational database and a Star Schema data warehouse.

### 5.1 Operational Database (OLTP)

**Technology: SQLite**

The operational database stores the application's primary records, including discussions, comments, searchable content, and user information.

Key database features include:

| Feature | Purpose |
|---|---|
| WAL Mode | Improves concurrency between database readers and writers. |
| Foreign Keys | Maintains relationships between related records. |
| FTS5 | Provides full-text keyword retrieval. |
| Synchronization Triggers | Keep full-text indexes synchronized with source records. |
| Versioned Migrations | Manage schema evolution through SQL migration files. |

### 5.2 Analytical Data Warehouse (OLAP)

The analytical database uses a **Star Schema** consisting of a central fact table and supporting dimension tables.

| Table | Type | Description |
|---|---|---|
| `dw_fact_stories` | Fact | Stores story-level measurements, including scores and comment counts. |
| `dw_dim_source` | Dimension | Identifies the originating discussion platform. |
| `dw_dim_author` | Dimension | Stores normalized author information. |
| `dw_dim_time` | Dimension | Stores date-related attributes. |

**Fact table grain:** One record per story.

### 5.3 Star Schema Diagram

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
        string username
    }

    DW_DIM_TIME {
        int time_key PK
        int year
        int month
        int day
    }

    DW_FACT_STORIES {
        string story_id PK
        int source_key FK
        int author_key FK
        int time_key FK
        string title
        int score
        int num_comments
    }
```

### 5.4 ETL Pipeline

The ETL implementation is located in:

`src/scripts/etl.py`

The pipeline performs three major operations.

**Extract**
- Retrieves story records from the operational database.

**Transform**
- Resolves source and author dimension records.
- Converts dates into `time_key` values using the `YYYYMMDD` format.
- Prepares fact records and dimension relationships.

**Load**
- Inserts or updates warehouse records.

The ETL process is also integrated with the application's background processing mechanism.

### 5.5 Analytics Dashboard

The analytics dashboard uses Chart.js to visualize information from the data warehouse.

Its documented capabilities include:

- Source distribution charts.
- Top-author visualizations.
- Filterable analytical records.
- Warehouse-backed data exploration.

The warehouse provides a structured environment for reporting without requiring every analytical query to operate directly on the primary application data.

---

## 6. Retrieval Evaluation

HN-Sage includes a retrieval evaluation framework that compares different search configurations using a **25-query golden dataset**.

Relevance is matched against expected titles, URLs, or retrieved passages.

### 6.1 Benchmark Results

| Configuration | Recall@5 | MRR | Average Latency |
|---|---:|---:|---:|
| Vector Only (FAISS) | 88.0% | 0.833 | 25.8 ms |
| BM25 Only (FTS5) | 28.0% | 0.280 | 21.5 ms |
| Hybrid, MMR lambda = 1.0 | **92.0%** | **0.860** | 25.9 ms |
| Hybrid, MMR lambda = 0.7 | **92.0%** | **0.860** | 31.3 ms |
| Hybrid, MMR lambda = 0.5 | 88.0% | 0.833 | 32.0 ms |
| Hybrid, MMR lambda = 0.3 | 88.0% | 0.833 | 25.7 ms |

### 6.2 Results Analysis

**Hybrid retrieval achieves the highest measured retrieval performance.**

The hybrid configuration achieves 92% Recall@5, compared with 88% for vector-only retrieval. Combining semantic and keyword-based search improves retrieval coverage for the tested queries.

**BM25 alone performs less effectively on this dataset.**

The BM25-only configuration achieves 28% Recall@5. This suggests that keyword matching alone is insufficient for many conceptual queries represented in the golden dataset.

**MMR introduces a relevance-diversity trade-off.**

The configuration using lambda 0.7 maintains the hybrid configuration's measured Recall@5 and MRR, with an increase in average latency to 31.3 ms.

Lower lambda values show reduced retrieval metrics in this particular benchmark.

**Overall observation:**

Hybrid retrieval provides the strongest measured balance of search coverage and ranking quality in the current evaluation.

These measurements apply to the existing 25-query dataset and should not be interpreted as universal performance guarantees.

### 6.3 Reproducing the Evaluation

Run the evaluation script:

```bash
python -m src.scripts.eval
```

The evaluation harness loads the FAISS index directly. It therefore requires an already-ingested corpus. See [§8.7](#87-ingest-discussion-data).

Each retrieval configuration is evaluated in an isolated subprocess.

For additional details about the dataset, methodology, interpretation, and limitations, see:

[`docs/evaluation.md`](docs/evaluation.md)

---

## 7. Project Structure

```text
HN-Sage/
|
|-- data/                       # Generated at runtime (gitignored)
|   |-- hn.db                   # Operational DB and warehouse
|   |-- hn.faiss                # FAISS index
|   `-- ids.json                # Vector-to-record mapping
|
|-- docs/
|   `-- evaluation.md           # Retrieval evaluation methodology
|
|-- migrations/                 # Versioned SQL migrations
|   |-- 000_init_v1.sql
|   |-- 001_v2_schema.sql
|   |-- 002_warehouse.sql
|   |-- 003_users.sql
|   |-- 004_invites.sql
|   |-- 005_users_role.sql
|   |-- 006_invite_requests.sql
|   `-- 007_usage.sql
|
|-- src/
|   |-- main.py                 # FastAPI entry point and background tasks
|   |-- config.py               # Environment configuration
|   |-- db.py                   # Connections, path validation, migrations
|   |
|   |-- api/
|   |   |-- auth.py             # Sessions, login, registration
|   |   |-- admin.py            # Administration endpoints
|   |   |-- ratelimit.py        # Per-IP fixed-window limiter
|   |   `-- routes.py           # Application API endpoints
|   |
|   |-- core/
|   |   |-- retrieval.py        # Hybrid search, RRF, and MMR
|   |   |-- llm.py              # Provider-agnostic streaming LLM client
|   |   |-- quotas.py           # Per-account AI quotas
|   |   |-- mailer.py           # Optional SMTP invitation delivery
|   |   `-- embedder.py         # Shared embedding model
|   |
|   |-- ingest/
|   |   |-- orchestrator.py     # Chunking, embedding, index maintenance
|   |   `-- sources/
|   |       |-- base.py         # RawDoc, RawComment, SourceAdapter
|   |       |-- hackernews.py   # Hacker News adapter
|   |       `-- lobsters.py     # Lobsters adapter
|   |
|   `-- scripts/
|       |-- etl.py              # Data warehouse ETL
|       |-- eval.py             # Retrieval evaluation
|       |-- invite.py           # CLI invitation management
|       `-- admin_password.py   # Administrator credential reconciliation
|
|-- static/
|   |-- index.html              # Main application interface
|   |-- login.html              # Authentication interface
|   |-- request_access.html     # Invitation request form
|   |-- admin.html              # Administration dashboard
|   |-- style.css               # Application styling
|   `-- app.js                  # Frontend application logic
|
|-- tests/
|   `-- test_system.py          # Unit and integration tests
|
|-- Dockerfile
|-- .dockerignore
|-- railway.json
|-- requirements.txt
`-- README.md
```

---

## 8. Installation and Setup

### 8.1 Prerequisites

Before running HN-Sage, install:

- Python 3.11 or newer.
- Git.
- pip.
- Ollama, if using local inference.
- A DeepSeek API key or another compatible API key, if using cloud inference.

### 8.2 Clone the Repository

```bash
git clone https://github.com/kuyamix/HN-SAGE.git
cd HN-SAGE
```

### 8.3 Create a Virtual Environment

```bash
python -m venv venv
```

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 8.4 Install Dependencies

```bash
pip install -r requirements.txt
```

Dependency versions are pinned to improve reproducibility across development machines and deployments.

### 8.5 Configure Environment Variables

Create a `.env` file in the project's root directory.

**Local inference configuration:**

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2

SESSION_SECRET=replace-with-a-long-random-secret
ADMIN_PASSWORD=replace-with-a-strong-password
```

**Cloud inference configuration:**

```env
LLM_PROVIDER=openai
LLM_API_KEY=your-deepseek-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

SESSION_SECRET=replace-with-a-long-random-secret
ADMIN_PASSWORD=replace-with-a-strong-password
```

Local development uses the default paths under `data/`. Deployments override them to point to a mounted persistent volume; see [§8.10](#810-deployment).

Do not commit `.env` files or expose API credentials in frontend code.

### 8.6 Prepare Ollama

For local inference, download the model:

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running before starting the application.

### 8.7 Ingest Discussion Data

Run the source ingestion modules:

```bash
python -m src.ingest.sources.hackernews
python -m src.ingest.sources.lobsters
```

The ingestion process retrieves and processes discussions from the supported platforms.

Each story can trigger multiple individual comment requests, so a full ingestion run may take several minutes.

The `data/` directory and database schema are created automatically during initialization.

Alternatively, ingestion can be triggered from the administration panel, which also reloads the retrieval index afterwards.

### 8.8 Start the Application

```bash
uvicorn src.main:app --reload
```

Open the application:

`http://localhost:8000`

Interactive API documentation:

`http://localhost:8000/docs`

### 8.9 Administrator Account

The administrator account is initialized using environment variables rather than a hardcoded password.

| Field | Source |
|---|---|
| Username | `ADMIN_USERNAME` (default: `admin`) |
| Password | `ADMIN_PASSWORD` (default: `admin123`) |

The configured administrator password is reconciled on every startup. If the stored password hash does not match the configured value, it is updated.

Changing `ADMIN_PASSWORD` and restarting the application is sufficient to rotate the administrator password.

The application logs a warning if the default password is still in use. Never expose a public deployment with the default administrator password.

To force credential reconciliation from a service console:

```bash
python -m src.scripts.admin_password
```

If the database is empty, the application performs a small bootstrap ingestion and then begins its scheduled hourly ingestion.

### 8.10 Deployment

HN-Sage is deployed as a single container with a persistent volume.

The Docker image is defined in `Dockerfile`, while `railway.json` configures the Railway build process, health check, and restart behavior.

**Deployment requirements:**

| Requirement | Value |
|---|---|
| Build | `Dockerfile` (`python:3.11-slim`) |
| Port | `$PORT` (default: `8080`) |
| Volume mount | `/data` |
| Replicas | Exactly 1 |
| Health check | `GET /health` |
| Health-check timeout | 300 seconds |

**Why one replica?**

The operational database is a SQLite file stored on a persistent volume. The deployment is designed around a single application instance and one mounted database volume.

Additional replicas are not supported by this storage arrangement and may fail database path validation rather than silently writing to ephemeral storage.

**Required environment variables:**

```env
LLM_PROVIDER=openai
LLM_API_KEY=<provider-key>
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

HN_DB=/data/hn.db
HN_INDEX=/data/hn.faiss
HN_IDS=/data/ids.json
HF_HOME=/data/hf

SESSION_SECRET=<48-byte-random-token>
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<strong-password>
PUBLIC_BASE_URL=https://<your-service>.up.railway.app
COOKIE_SECURE=auto

RETRIEVAL_MODE=hybrid
MMR_LAMBDA=0.7
INGEST_LIMIT=150
COMMENTS_PER_STORY=10
QUOTA_ASK_PER_DAY=50
QUOTA_SUMMARIZE_PER_DAY=30
```

Leave `REGISTRATION_KEY` unset to keep public registration disabled and require administrator-issued invitations.

**Persistent storage**

The following paths are stored on the mounted volume:

- `HN_DB`: SQLite database.
- `HN_INDEX`: FAISS vector index.
- `HN_IDS`: Ingested-ID cache.
- `HF_HOME`: Embedding-model cache.

This ensures that application data and the downloaded embedding model survive redeployments and restarts.

If the persistent volume is missing, startup aborts with an explanatory error rather than silently writing to the container's ephemeral filesystem.

**First-run sequence**

1. Apply database migrations.
2. Reconcile the administrator account.
3. Bootstrap a small number of stories if the database is empty.
4. Load the retrieval engine.
5. Start the hourly background refresh loop.
6. Perform bulk ingestion from the administration panel.
7. Rebuild the data warehouse through the ETL operation.

Bulk ingestion is available under:

**Administration → Maintenance → Run ingestion now**

After ingestion, run:

**Rebuild warehouse (ETL)**

**Operational notes**

- Avoid restarting the container while an ingestion operation is in progress.
- Keep `HF_HOME` on the persistent volume to avoid repeatedly downloading the embedding model.
- Ingestion runs in the background and may take several minutes.
- The application is designed to retain its indexed content between deployments.

---

## 9. Configuration

HN-Sage uses environment variables to configure its inference provider, retrieval behavior, embedding model, ingestion limits, authentication, and deployment settings.

### 9.1 Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | Selects `ollama` or `openai`. |
| `OLLAMA_MODEL` | `llama3.2` | Local Ollama model. |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama service endpoint. |
| `LLM_API_KEY` | None | Cloud inference API key. |
| `LLM_BASE_URL` | DeepSeek endpoint | Compatible provider API base URL. |
| `LLM_MODEL` | `deepseek-chat` | Cloud model name. |
| `EMBED_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformer model. |
| `RETRIEVAL_MODE` | `hybrid` | Selects `hybrid`, `vector`, or `bm25`. |
| `MMR_LAMBDA` | `0.7` | Relevance/diversity balance. |
| `INGEST_LIMIT` | `300` | Stories fetched per ingestion run. |
| `COMMENTS_PER_STORY` | `10` | Maximum comments retained per story. |
| `HN_COMMENT_DEPTH` | `1` | Comment reply depth fetched. |
| `HN_DB` | `data/hn.db` | Operational database path. |
| `HN_INDEX` | `data/hn.faiss` | FAISS index path. |
| `HN_IDS` | `data/ids.json` | Ingested-ID cache path. |
| `HF_HOME` | System default | Embedding-model cache directory. |
| `SESSION_SECRET` | Development default | Secret used for signing session cookies. |
| `ADMIN_USERNAME` | `admin` | Seeded administrator username. |
| `ADMIN_PASSWORD` | `admin123` | Administrator password, reconciled at startup. |
| `REGISTRATION_KEY` | Empty | If set, enables key-based public registration. |
| `COOKIE_SECURE` | `auto` | `auto`, `true`, or `false` for the cookie Secure flag. |
| `PUBLIC_BASE_URL` | `http://localhost:8000` | Origin used in invitation links. |
| `QUOTA_ASK_PER_DAY` | `50` | Daily AI question allowance per member (`0` disables). |
| `QUOTA_SUMMARIZE_PER_DAY` | `30` | Daily summarization allowance per member. |
| `LOGIN_RATE_LIMIT` | `5` | Login attempts allowed per window. |
| `LOGIN_RATE_WINDOW` | `60` | Rate-limit window in seconds. |
| `SMTP_HOST` | Empty | SMTP host; empty disables email delivery. |
| `SMTP_PORT` | `587` | SMTP port. |
| `SMTP_USER` | Empty | SMTP username. |
| `SMTP_PASSWORD` | Empty | SMTP password. |
| `SMTP_FROM` | Empty | Sender address; falls back to `SMTP_USER`. |
| `SMTP_USE_TLS` | `true` | Whether to negotiate STARTTLS. |

Path and URL values tolerate one layer of surrounding quotes, allowing quoted environment values to be normalized.

When SMTP is not configured, invitation approval can still create a valid invitation. The administration panel displays a copyable link instead of sending an email.

### 9.2 Switching AI Providers

**Local inference:**

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2
```

**Cloud inference:**

```env
LLM_PROVIDER=openai
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat
```

### 9.3 Retrieval Modes

| Mode | Description |
|---|---|
| `vector` | FAISS semantic retrieval only. |
| `bm25` | SQLite FTS5 keyword retrieval only. |
| `hybrid` | Combines semantic and keyword rankings using RRF. |

**Windows PowerShell examples:**

```powershell
$env:RETRIEVAL_MODE="vector"
uvicorn src.main:app --reload
```

```powershell
$env:RETRIEVAL_MODE="bm25"
uvicorn src.main:app --reload
```

```powershell
$env:RETRIEVAL_MODE="hybrid"
uvicorn src.main:app --reload
```

### 9.4 MMR Configuration

The `MMR_LAMBDA` variable controls the balance between relevance and diversity.

| Value | Behavior |
|---|---|
| `1.0` | Prioritizes relevance without a diversity penalty. |
| `0.7` | Default configuration. |
| `0.5` | Balances relevance and diversity equally. |
| `0.3` | Places greater emphasis on diversity. |

Example:

```powershell
$env:MMR_LAMBDA="1.0"
uvicorn src.main:app --reload
```

---

## 10. API Reference

HN-Sage exposes API endpoints for authentication, discussion retrieval, search, AI generation, summarization, administration, and analytics.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Main application interface; requires a session. |
| GET | `/health` | Service status, vector count, database counts, and active model. |
| GET | `/stories?limit=` | Retrieves recent stories across supported sources. |
| GET | `/search?q=&k=` | Performs retrieval against the local index. |
| GET | `/ask/stream?q=&k=` | Streams a RAG response as NDJSON with citations. |
| GET | `/summarize?url=` | Streams a summary of an HTML or PDF URL. |
| GET | `/analytics?limit=&source=` | Retrieves warehouse aggregates and recent fact records. |
| GET | `/api/quota` | Returns the current account's usage against its limits. |
| GET | `/api/me` | Returns the current username and role. |
| GET / POST | `/login` | Handles session authentication. |
| GET | `/logout` | Clears the active session. |
| GET / POST | `/request-invite` | Public invitation request form. |
| GET / POST | `/register` | Invite- or key-gated account creation. |
| GET | `/admin` | Administration page for administrator accounts. |
| GET | `/api/admin/overview` | Returns counts for stories, chunks, users, invitations, and AI calls. |
| GET | `/api/admin/users` | Lists accounts and roles. |
| PATCH | `/api/admin/users/{username}?role=` | Changes an account's role. |
| DELETE | `/api/admin/users/{username}` | Deletes an account. |
| GET | `/api/admin/requests` | Lists access requests awaiting review. |
| POST | `/api/admin/requests/{id}/approve` | Approves a request and creates an email-bound invitation. |
| POST | `/api/admin/requests/{id}/reject` | Rejects an access request. |
| GET | `/api/admin/invites` | Lists invitations. |
| POST | `/api/admin/invites?count=` | Creates new invitations. |
| DELETE | `/api/admin/invites/{token}` | Revokes an unused invitation. |
| GET | `/api/admin/usage?days=` | Retrieves AI usage per user and per day. |
| POST | `/api/admin/ingest` | Starts a background ingestion run. |
| POST | `/api/admin/etl` | Rebuilds the data warehouse. |

Interactive OpenAPI documentation is available at:

`http://localhost:8000/docs`

---

## 11. Testing

HN-Sage includes an automated test suite covering important application components.

### 11.1 Unit and Integration Tests

Run the test suite:

```bash
python -m pytest tests/test_system.py -v
```

The tests cover:

- Database operations.
- Retrieval engine functionality.
- Prompt construction.
- API behavior.
- Integration between application components.

### 11.2 Retrieval Evaluation

Run the retrieval benchmark:

```bash
python -m src.scripts.eval
```

The evaluation framework measures:

- Recall@5.
- Mean Reciprocal Rank (MRR).
- Average retrieval latency.

For the recorded benchmark results and methodology, see [Retrieval Evaluation](#6-retrieval-evaluation).

---

## 12. Architectural Design Decisions

### 12.1 Shared Index Across Data Sources

All supported sources use a shared embedding model and FAISS index.

This simplifies retrieval across platforms and allows the application to compare relevant discussions without maintaining separate retrieval pipelines for each source.

### 12.2 Rank Fusion Instead of Raw Score Fusion

Vector similarity and BM25 scores operate on different scales.

Combining their raw scores directly can allow one retrieval method to dominate the other.

RRF avoids this issue by combining ranking positions instead of raw relevance scores.

### 12.3 SQLite for Operational and Analytical Storage

SQLite keeps the application lightweight and eliminates the need for a separately managed database server.

WAL mode improves read/write concurrency, while FTS5 provides built-in full-text search functionality.

This architecture is suitable for the current project scope. Larger deployments may eventually benefit from a server-based database.

### 12.4 Local-First AI Inference

Ollama is the default inference provider, allowing LLM execution on the host machine.

Cloud inference is available as an alternative through compatible API configuration.

This provides flexibility without coupling the retrieval pipeline to a specific AI provider.

### 12.5 Separation of Operational and Analytical Workloads

The operational database supports application functionality and ingestion.

The warehouse provides a structured environment for reporting and analytical queries.

Separating these responsibilities makes the application easier to maintain and extend.

### 12.6 Single-Instance Deployment

The current deployment uses SQLite and a persistent mounted volume.

Running one application instance avoids unsupported multi-replica access to the same SQLite storage and keeps database and index maintenance within one application process.

---

## 13. Security and Privacy

### 13.1 Authentication and Access Control

HN-Sage implements session-based authentication and invitation-controlled registration.

Security mechanisms include:

- **Password Hashing:** Uses bcrypt through Passlib.
- **Signed Sessions:** Uses itsdangerous for session-cookie signing.
- **HTTP-Only Cookies:** Prevents client-side JavaScript from directly reading session cookies.
- **Invitation-Based Registration:** Restricts account creation to approved invitations unless key-based registration is enabled.
- **Role-Based Access:** Separates administrator and standard member capabilities.
- **Usage Quotas:** Controls daily AI usage according to account limits.
- **Login Rate Limiting:** Restricts repeated login attempts within a configured time window.

### 13.2 URL Fetching and SSRF Protection

The article summarization feature retrieves external HTML and PDF documents.

Because arbitrary URL fetching can expose internal services, requests are validated before content retrieval.

The application rejects:

- Unsupported URL schemes.
- Hosts resolving to private IP address ranges.
- Loopback addresses.
- Link-local addresses.

This helps prevent server-side request forgery attacks.

### 13.3 Credential Management

- Store API keys and session secrets in environment variables.
- Never commit `.env` files to version control.
- Replace development credentials before deployment.
- Change the default administrator password.
- Avoid exposing API credentials in frontend JavaScript.
- Use HTTPS and appropriate cookie security settings in production.

### 13.4 Data Privacy

HN-Sage follows a local-first approach.

**When using Ollama:**

- SQLite database files remain on the local machine.
- FAISS indexes remain locally stored.
- Embedding and retrieval operations run locally.
- LLM inference is performed through the local Ollama service.

External discussion ingestion still requires network access to the supported platforms.

**When using cloud inference:**

When `LLM_PROVIDER=openai` is configured, prompts and retrieved discussion passages are sent to the configured API provider.

Users should review the provider's data-handling policies before enabling cloud inference.

---

## 14. Limitations and Future Development

HN-Sage provides a foundation for multi-source retrieval and AI-assisted knowledge discovery. Several areas remain open for improvement.

### 14.1 Current Limitations

**Evaluation Dataset Size**

The current golden dataset contains 25 queries. A larger dataset with graded relevance judgments would provide a more comprehensive evaluation of retrieval performance.

**MMR Representation**

The current implementation operates over a single vector per story. A passage-level or thread-centroid representation could better capture the structure of longer discussions.

**Cross-Source Deduplication**

The same article may appear on both Hacker News and Lobsters. Cross-source deduplication is not implemented, so similar results may appear more than once.

**Conversation Context**

The application currently supports single-turn interactions. Persistent multi-turn conversation context is not yet implemented.

**Index Maintenance**

Long-running ingestion may increase the size of the vector index. Index pruning and compaction are potential areas for improvement.

**Storage Concurrency**

The current SQLite-based deployment is designed for a single application instance. A larger multi-instance deployment would require a different shared-storage architecture.

**Process-Local Rate Limiting**

The current rate limiter is process-local. A distributed deployment would require shared rate-limit storage.

### 14.2 Future Improvements

- Integrate additional sources such as Reddit, Stack Overflow, and GitHub Discussions.
- Introduce cross-encoder reranking to improve retrieval precision.
- Expand the evaluation dataset and introduce graded relevance judgments.
- Implement cross-source deduplication.
- Add persistent conversation history and multi-turn context.
- Introduce topic clustering and discussion trend analysis.
- Improve logging, monitoring, and ingestion observability.
- Introduce CI-based automated testing.
- Explore PostgreSQL and scalable vector-storage alternatives.
- Improve index pruning and long-term storage management.

---

## 15. Academic Project Context

HN-Sage is developed as a final project demonstrating the integration of concepts from four computing subjects.

| Subject | Concepts Demonstrated | Implementation in HN-Sage |
|---|---|---|
| Application Development and Emerging Technologies (ICS 106) | Artificial intelligence, RAG, LLMs, vector search, and emerging technologies | AI question answering, provider abstraction, streaming generation, and article summarization |
| Systems Integration and Architecture (SIA) | API integration, modular architecture, design patterns, and orchestration | Multi-source adapters, layered architecture, and background processing |
| Advanced Database Systems (ADS) | Database design, indexing, migrations, data warehousing, and ETL | SQLite, FTS5, synchronization triggers, Star Schema, and warehouse queries |
| Full Stack Web Development (FSWD) | Frontend development, backend services, authentication, and API communication | HTML, CSS, JavaScript, FastAPI, session authentication, and interactive dashboard |

### Project Outcomes

HN-Sage demonstrates the integration of multiple computing disciplines into one functional application:

1. A multi-source web application.
2. A centralized knowledge base for technology discussions.
3. A hybrid semantic and keyword-based retrieval engine.
4. An AI-powered question-answering system with source references.
5. A configurable LLM inference architecture.
6. An operational database and analytical data warehouse.
7. An ETL pipeline and interactive analytics dashboard.
8. A modular application architecture with authentication and administrative controls.
9. An automated retrieval evaluation framework.
10. A persistent cloud deployment.

---

<p align="center">
  <strong>HN-Sage</strong><br>
  Turning Community Discussions into Searchable Knowledge.
</p>
