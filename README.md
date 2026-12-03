# HN-Sage
### Multi-Source, Provider-Agnostic Retrieval-Augmented Generation System

**A Local-First AI Knowledge Engine and Analytical Platform for Technology Discussions**

HN-Sage is a full-stack Retrieval-Augmented Generation (RAG) application that transforms discussions from **Hacker News** and **Lobsters** into a searchable, AI-powered knowledge base.

The system integrates heterogeneous data sources through a modular ingestion architecture, processes discussion content at the passage level, and combines semantic and keyword-based retrieval to find relevant information. Retrieved passages are supplied to a configurable Large Language Model (LLM), enabling users to ask natural-language questions and receive context-grounded answers with source citations.

Beyond AI-powered search, HN-Sage incorporates an operational database, a Star Schema data warehouse, an ETL pipeline, an interactive analytics dashboard, session-based authentication, and automated background ingestion.

It supports local inference through **Ollama** and cloud inference through **DeepSeek** or other compatible API providers.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Core Capabilities](#2-core-capabilities)
3. [System Architecture](#3-system-architecture)
4. [Technical Implementation](#4-technical-implementation)
5. [Database and Data Warehouse](#5-database-and-data-warehouse)
6. [Retrieval Evaluation](#6-retrieval-evaluation)
7. [Project Structure](#7-project-structure)
8. [Installation and Setup](#8-installation-and-setup)
9. [Configuration](#9-configuration)
10. [API Reference](#10-api-reference)
11. [Testing](#11-testing)
12. [Design Decisions](#12-design-decisions)
13. [Security and Privacy](#13-security-and-privacy)
14. [Limitations and Future Improvements](#14-limitations-and-future-improvements)
15. [Academic Project Context](#15-academic-project-context)

---

## 1. Project Overview

### 1.1 Background

Technology communities generate large amounts of valuable information through discussions, questions, technical explanations, and shared experiences.

Platforms such as Hacker News and Lobsters contain useful knowledge, but their discussions are distributed across different services. Finding specific information can require manually searching multiple platforms and navigating lengthy discussion threads.

Conventional keyword search also has limitations. A user may describe a problem differently from how it was originally discussed, making relevant information difficult to discover.

HN-Sage addresses these challenges by combining multi-source data integration, hybrid information retrieval, and generative AI.

### 1.2 Proposed Solution

HN-Sage provides a centralized platform that collects, indexes, searches, and analyzes technology discussions.

Its processing pipeline consists of five major stages:

| Stage | Description |
|---|---|
| Data Ingestion | Retrieves discussions from Hacker News and Lobsters through source-specific adapters. |
| Data Processing | Normalizes records, divides discussions into passages, and generates embeddings. |
| Information Retrieval | Combines semantic vector search and keyword-based BM25 retrieval. |
| AI Generation | Supplies retrieved passages to an LLM to generate context-aware responses. |
| Data Analytics | Transfers operational records into a warehouse for analytical queries and visualizations. |

### 1.3 Project Objectives

- Develop a centralized knowledge base for technology discussions.
- Integrate multiple external data sources using the Adapter Pattern.
- Implement hybrid information retrieval using FAISS and SQLite FTS5.
- Apply RAG to generate answers grounded in retrieved source material.
- Support multiple LLM inference providers through a common interface.
- Design an operational database and analytical data warehouse.
- Develop an interactive web application for search, AI chat, and analytics.
- Implement authentication, automated testing, and background processing.

---

## 2. Core Capabilities

### 2.1 Artificial Intelligence and Information Retrieval

**Retrieval-Augmented Generation**

Combines information retrieval with LLM generation. Instead of relying exclusively on the model's internal knowledge, HN-Sage retrieves relevant discussions and supplies them as context for answering user questions.

**Hybrid Search**

Combines two complementary retrieval methods:

- Dense semantic retrieval using FAISS.
- Sparse keyword retrieval using SQLite FTS5 and BM25.

**Reciprocal Rank Fusion**

Combines the rankings from semantic and keyword retrieval without directly comparing their differently scaled relevance scores.

**Maximal Marginal Relevance**

Diversifies retrieved passages to reduce repetitive or near-duplicate context.

**Provider-Agnostic Inference**

Supports local inference through Ollama and cloud inference through OpenAI-compatible API providers, including DeepSeek.

**Streaming Generation**

Progressively delivers generated answers through newline-delimited JSON (`application/x-ndjson`).

**Source Citations**

Provides references to retrieved discussions, allowing users to inspect the material used to support generated answers.

### 2.2 Data Engineering and Advanced Database Systems

- **Multi-Source Integration:** Retrieves content from Hacker News and Lobsters.
- **Adapter Pattern:** Converts different external API formats into a common document structure.
- **Incremental Ingestion:** Uses content hashes to identify changed chunks and avoid unnecessary re-embedding.
- **Operational Database:** Stores stories, comments, chunks, vectors, and user records in SQLite.
- **Full-Text Indexing:** Uses SQLite FTS5 with synchronization triggers.
- **Data Warehouse:** Organizes analytical records using a Star Schema.
- **ETL Pipeline:** Extracts, transforms, and loads operational data into warehouse tables.
- **Analytics Dashboard:** Presents source distribution and author-related visualizations using Chart.js.
- **Data Explorer:** Provides filtered access to analytical records.

### 2.3 Full-Stack Application and System Integration

- **Web Interface:** Provides authentication, discussion feeds, search, AI chat, and analytics.
- **FastAPI Backend:** Coordinates application services and exposes API endpoints.
- **Session Authentication:** Supports registration, login, logout, bcrypt password hashing, and signed HTTP-only cookies.
- **Live Feed:** Retrieves current Hacker News stories through the backend.
- **Article Summarization:** Extracts text from HTML and PDF URLs and generates streamed summaries.
- **Background Processing:** Periodically refreshes discussion sources, executes ETL, and reloads the retrieval index.
- **Database Migrations:** Applies versioned SQL schema changes during application startup.
- **API Documentation:** Exposes interactive OpenAPI documentation through `/docs`.

---

## 3. System Architecture

HN-Sage follows a modular, layered architecture that separates the frontend, application services, external data integration, retrieval engine, AI inference, and database operations.

### 3.1 Architecture Diagram

```mermaid
flowchart TB
    USER["End Users"]

    subgraph FRONTEND["Presentation Layer"]
        WEB["Web Application<br/>HTML / CSS / JavaScript"]
        UI["Authentication | Search | AI Chat | Analytics"]
        WEB --- UI
    end

    subgraph BACKEND["Application Layer"]
        API["FastAPI Application"]
        AUTH["Authentication and Sessions"]
        ROUTES["Application API Routes"]
        API --- AUTH
        API --- ROUTES
    end

    subgraph SERVICES["Core Services"]
        RET["Hybrid Retrieval Engine"]
        LLM["LLM Provider Abstraction"]
        ANALYTICS["Analytics Services"]
    end

    subgraph INGESTION["Data Integration Layer"]
        HN["Hacker News Adapter"]
        LOB["Lobsters Adapter"]
        ORCH["Ingestion Orchestrator"]
        HN --> ORCH
        LOB --> ORCH
    end

    subgraph STORAGE["Data Layer"]
        DB[("Operational Database<br/>SQLite")]
        FAISS[("FAISS Vector Index")]
        FTS["SQLite FTS5 / BM25"]
        DW[("Data Warehouse<br/>Star Schema")]
    end

    subgraph AI["AI Inference Providers"]
        OLLAMA["Ollama"]
        DEEPSEEK["DeepSeek / Compatible API"]
    end

    USER --> WEB
    WEB <-->|"HTTP / NDJSON"| API

    ROUTES --> RET
    ROUTES --> LLM
    ROUTES --> ANALYTICS

    RET --> FAISS
    RET --> FTS
    RET --> DB

    LLM --> OLLAMA
    LLM --> DEEPSEEK

    ORCH --> DB
    ORCH --> FAISS

    DB -->|"ETL"| DW
    DW --> ANALYTICS
    ANALYTICS --> WEB
```

### 3.2 Architectural Layers

| Layer | Main Components | Responsibility |
|---|---|---|
| Presentation | HTML, CSS, JavaScript | User interaction and data visualization. |
| Application | FastAPI, routes, authentication | Request handling, session management, and service coordination. |
| Integration | Hacker News and Lobsters adapters | External data retrieval and normalization. |
| Processing | Ingestion orchestrator | Chunking, embeddings, and index maintenance. |
| Retrieval | FAISS, FTS5, RRF, MMR | Finding and ranking relevant discussion passages. |
| AI Inference | Ollama, DeepSeek | Generating responses using retrieved context. |
| Operational Storage | SQLite | Transactional and application data. |
| Analytical Storage | Star Schema warehouse | Reporting and analytical queries. |

### 3.3 RAG Query Workflow

1. A user submits a natural-language question through the web interface.
2. FastAPI receives the request and passes it to the retrieval service.
3. The retrieval engine performs dense vector search and sparse keyword search.
4. Reciprocal Rank Fusion combines the resulting rankings.
5. Maximal Marginal Relevance selects a diverse set of relevant passages.
6. The selected passages are assembled into the LLM prompt.
7. The configured inference provider generates a response.
8. The backend streams the answer and supporting references to the frontend.

### 3.4 Data Ingestion Workflow

1. Source adapters retrieve discussion records from external platforms.
2. Each adapter converts its source-specific data into the common `RawDoc` structure.
3. The ingestion orchestrator processes stories and comments.
4. Discussions are divided into searchable passages.
5. Content hashes are used to identify changed records.
6. New or modified passages are embedded and indexed.
7. Processed records are stored in SQLite and the FAISS index.
8. The ETL pipeline updates the analytical warehouse.

---

## 4. Technical Implementation

### 4.1 Multi-Source Integration: Adapter Pattern

Hacker News and Lobsters expose different data structures and retrieval interfaces. Directly coupling the ingestion pipeline to each platform would make the application difficult to extend and maintain.

HN-Sage addresses this through the **Adapter Pattern**.

Each source implements the `SourceAdapter` protocol, providing a consistent interface for retrieving source data.

The adapters normalize retrieved records into shared structures:

- `RawDoc`
- `RawComment`
- `SourceAdapter`

The ingestion orchestrator then processes the normalized records without needing to know the original platform's API structure.

**Main implementation files:**

| File | Responsibility |
|---|---|
| `sources/base.py` | Defines shared data structures and the adapter protocol. |
| `sources/hackernews.py` | Retrieves Hacker News discussions. |
| `sources/lobsters.py` | Retrieves Lobsters discussions. |
| `orchestrator.py` | Coordinates document processing, chunking, embeddings, and index maintenance. |

This design provides a clear separation between external data integration and internal application processing.

### 4.2 Passage-Level Chunking and Incremental Ingestion

HN-Sage processes discussions at the passage level rather than treating each discussion thread as a single large document.

A discussion is divided into:

- A title and story-content passage.
- Individual comment passages.

This allows the retrieval engine to identify a particular comment that addresses a question rather than returning only an entire discussion thread.

The system also uses content hashing to detect changes. Unchanged content does not need to be embedded again, reducing unnecessary processing.

### 4.3 Hybrid Retrieval Engine

HN-Sage combines dense and sparse retrieval to improve search coverage.

| Method | Technology | Function |
|---|---|---|
| Dense Retrieval | FAISS | Finds passages with similar semantic meaning. |
| Sparse Retrieval | SQLite FTS5 / BM25 | Finds passages based on keyword relevance. |
| Rank Fusion | Reciprocal Rank Fusion | Combines rankings from different retrieval methods. |
| Diversification | Maximal Marginal Relevance | Reduces redundant retrieved passages. |

#### Dense Retrieval: FAISS

Dense retrieval converts discussion passages and user queries into numerical embeddings using a sentence-transformer model.

The default embedding model is:

`all-MiniLM-L6-v2`

FAISS performs similarity search over the stored vectors to identify semantically related passages.

#### Sparse Retrieval: SQLite FTS5 and BM25

Sparse retrieval uses SQLite's Full-Text Search extension to identify passages containing relevant terms.

BM25 ranking helps prioritize keyword matches according to their relevance.

This method complements semantic search, particularly when users search for specific technical terms, names, or phrases.

#### Reciprocal Rank Fusion (RRF)

The two retrieval methods produce rankings that use different relevance scales. Combining their raw scores directly can produce unreliable results.

HN-Sage uses Reciprocal Rank Fusion to combine rankings instead.

\[
RRF(d)=\sum_{r\in R}\frac{1}{k+rank_r(d)}
\]

Where:

- \(d\) = Candidate document.
- \(R\) = Set of retrieval rankings.
- \(rank_r(d)\) = Document position in ranking \(r\).
- \(k\) = Ranking constant.

RRF rewards documents that appear near the top of multiple retrieval rankings.

#### Maximal Marginal Relevance (MMR)

After rank fusion, MMR helps select passages that are both relevant to the query and different from previously selected passages.

\[
MMR(D)=\lambda Sim(D,Q)
-(1-\lambda)\max_{D_j\in S}Sim(D,D_j)
\]

Where:

- \(D\) = Candidate passage.
- \(Q\) = User query.
- \(S\) = Previously selected passages.
- \(\lambda\) = Relevance/diversity parameter.

A higher lambda emphasizes query relevance, while a lower lambda places greater emphasis on diversity.

### 4.4 Provider-Agnostic LLM Integration

The `src/core/llm.py` module abstracts the inference provider from the rest of the application.

HN-Sage currently supports:

| Provider | Technology | Execution |
|---|---|---|
| Local | Ollama | Runs inference on the host machine. |
| Cloud | DeepSeek | Sends inference requests to a compatible API endpoint. |

The provider is selected through environment configuration.

This abstraction makes it possible to change inference providers without rewriting the retrieval or application layers.

### 4.5 Streaming Responses

HN-Sage delivers generated responses incrementally instead of waiting for the complete answer.

The backend uses newline-delimited JSON (`application/x-ndjson`) for streaming output.

This allows the frontend to process incoming response data progressively, improving the interaction experience during longer generations.

### 4.6 Article Summarization

The application also supports on-demand summarization of external article URLs.

The backend extracts text from supported HTML and PDF documents and passes the extracted content to the configured language model for summarization.

This feature extends HN-Sage beyond its indexed discussion corpus by allowing users to summarize individual documents on demand.

---

## 5. Database and Data Warehouse

HN-Sage uses separate operational and analytical database structures to support application transactions and reporting requirements.

### 5.1 Operational Database (OLTP)

**Technology:** SQLite

The operational database stores the primary application records, including discussions, comments, searchable passages, and user information.

Key database features:

| Feature | Purpose |
|---|---|
| WAL Mode | Improves concurrency between database readers and writers. |
| Foreign Keys | Maintains relationships between related records. |
| FTS5 | Provides full-text keyword search. |
| Synchronization Triggers | Keeps full-text indexes synchronized with source records. |
| Versioned Migrations | Manages schema changes through SQL migration files. |

The database uses versioned SQL migrations to support controlled schema evolution.

### 5.2 Analytical Database (OLAP)

The data warehouse uses a **Star Schema** designed for analytical queries and reporting.

It consists of a central fact table connected to descriptive dimension tables.

| Table | Type | Description |
|---|---|---|
| `dw_fact_stories` | Fact | Stores story-level measures such as score and comment count. |
| `dw_dim_source` | Dimension | Identifies the original discussion platform. |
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

### 5.4 ETL Pipeline

The ETL implementation is located in:

`src/scripts/etl.py`

The pipeline performs three major operations:

**Extract**
- Retrieves story records from the operational database.

**Transform**
- Resolves source and author dimension records.
- Converts dates into `time_key` values using the `YYYYMMDD` format.
- Prepares fact records and dimension relationships.

**Load**
- Inserts or updates the corresponding warehouse records.

The ETL pipeline is also scheduled through the application's background processing mechanism.

### 5.5 Analytics Dashboard

The dashboard uses Chart.js to visualize information stored in the data warehouse.

Its documented capabilities include:

- Source distribution.
- Top-author charts.
- Filterable analytical records.
- Warehouse-backed data exploration.

The warehouse separates reporting workloads from the primary application operations and provides a structured foundation for further analysis.

---

## 6. Retrieval Evaluation

HN-Sage includes a retrieval evaluation framework that compares different search configurations using a 25-query golden dataset.

Relevance is matched against the expected title, URL, or retrieved passage.

### 6.1 Evaluation Results

| Configuration | Recall@5 | MRR | Average Latency |
|---|---:|---:|---:|
| Vector Only (FAISS) | 88.0% | 0.833 | 25.8 ms |
| BM25 Only (FTS5) | 28.0% | 0.280 | 21.5 ms |
| Hybrid, MMR λ = 1.0 | **92.0%** | **0.860** | 25.9 ms |
| Hybrid, MMR λ = 0.7 (Default) | **92.0%** | **0.860** | 31.3 ms |
| Hybrid, MMR λ = 0.5 | 88.0% | 0.833 | 32.0 ms |
| Hybrid, MMR λ = 0.3 | 88.0% | 0.833 | 25.7 ms |

### 6.2 Results Interpretation

The evaluation demonstrates several observations:

**Hybrid retrieval improves search coverage.**

Hybrid retrieval achieves 92% Recall@5, compared with 88% for vector-only retrieval. Combining semantic and keyword-based retrieval improves the likelihood of retrieving relevant passages within the top five results.

**BM25 alone performs less effectively on this dataset.**

BM25 achieves 28% Recall@5. This suggests that keyword matching alone is less effective for the conceptual queries represented in the evaluation dataset.

**MMR introduces a relevance-diversity trade-off.**

The default lambda value of 0.7 maintains the same Recall@5 and MRR as pure rank fusion in this evaluation, while introducing a modest increase in average latency.

Lower lambda values produce weaker retrieval metrics on this particular dataset.

**Hybrid retrieval provides the strongest measured result.**

The hybrid configuration with MMR lambda 0.7 achieves 92% Recall@5 and 0.860 MRR.

These results apply to the current 25-query evaluation dataset and should not be interpreted as universal performance guarantees.

### 6.3 Reproducing the Evaluation

Run the evaluation script:

```bash
python -m src.scripts.eval
```

For the evaluation methodology, interpretation, and threats to validity, see:

[`docs/evaluation.md`](docs/evaluation.md)

---

## 7. Project Structure

```text
HN-Sage/
│
├── data/                         # Generated local data (gitignored)
│   ├── hn.db                     # Operational database and warehouse
│   └── hn.faiss                  # FAISS vector index
│
├── docs/                         # Supporting documentation
│   └── evaluation.md             # Retrieval evaluation methodology
│
├── migrations/                   # Versioned SQL migrations
│   ├── 000_init_v1.sql
│   ├── 001_v2_schema.sql
│   ├── 002_warehouse.sql
│   └── 003_users.sql
│
├── src/
│   ├── main.py                   # FastAPI entry point and background tasks
│   ├── config.py                 # Environment configuration
│   ├── db.py                     # Database connections and migrations
│   │
│   ├── api/
│   │   ├── auth.py               # Registration, login, and session handling
│   │   └── routes.py             # Search, AI, live feed, and analytics routes
│   │
│   ├── core/
│   │   ├── retrieval.py          # Hybrid search, RRF, and MMR
│   │   └── llm.py                # LLM provider abstraction
│   │
│   ├── ingest/
│   │   ├── orchestrator.py       # Chunking, embedding, and index maintenance
│   │   └── sources/
│   │       ├── base.py           # RawDoc, RawComment, SourceAdapter
│   │       ├── hackernews.py     # Hacker News adapter
│   │       └── lobsters.py       # Lobsters adapter
│   │
│   └── scripts/
│       ├── etl.py                # Data warehouse ETL
│       └── eval.py               # Retrieval evaluation
│
├── static/                       # Frontend application
│   ├── index.html                # Main application interface
│   ├── login.html                # Authentication interface
│   ├── style.css                 # Application styling
│   └── app.js                    # Frontend application logic
│
├── tests/
│   └── test_system.py            # Unit and integration tests
│
├── requirements.txt
└── README.md
```

---

## 8. Installation and Setup

### 8.1 Prerequisites

Ensure the following are installed:

- Python 3.10 or newer.
- Git.
- pip.
- Ollama, if using local inference.
- A DeepSeek API key or another compatible API key, if using cloud inference.

### 8.2 Clone the Repository

```bash
git clone <repository-url>
cd HN-Sage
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

### 8.5 Configure Environment Variables

Create a `.env` file in the project root.

**Recommended local configuration:**

```env
# LLM Provider
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3.2

# Session Security
SESSION_SECRET=replace-with-a-long-random-string
```

**Alternative cloud configuration:**

```env
# LLM Provider
LLM_PROVIDER=openai
LLM_API_KEY=your-deepseek-api-key
LLM_BASE_URL=https://api.deepseek.com/v1
LLM_MODEL=deepseek-chat

# Session Security
SESSION_SECRET=replace-with-a-long-random-string
```

Do not commit your `.env` file or expose API credentials.

### 8.6 Prepare Ollama (Local Inference Only)

Download the model:

```bash
ollama pull llama3.2
```

Ensure the Ollama service is running before using the application.

### 8.7 Ingest Discussion Data

Run the source ingestion modules:

```bash
python -m src.ingest.sources.hackernews
python -m src.ingest.sources.lobsters
```

The ingestion process retrieves and processes discussions from the supported platforms.

The `data/` directory and database schema are created automatically during initialization, according to the current project implementation.

### 8.8 Start the Application

```bash
uvicorn src.main:app --reload
```

Open the application:

**http://localhost:8000**

Interactive API documentation:

**http://localhost:8000/docs**

### 8.9 Default Account

On first startup, the database is seeded with a default account:

| Field | Value |
|---|---|
| Username | `admin` |
| Password | `admin123` |

Change the default password immediately or register another account through the login page.

If the database is empty, the application also performs a small bootstrap ingestion and begins its scheduled background ingestion process.

---

## 9. Configuration

HN-Sage uses environment variables to control its AI provider, retrieval behavior, embedding model, ingestion limits, and session security.

### 9.1 Environment Variables

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | Selects `ollama` or `openai`. |
| `OLLAMA_MODEL` | `llama3.2` | Local Ollama model name. |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama service endpoint. |
| `LLM_API_KEY` | None | API key for cloud inference. |
| `LLM_BASE_URL` | DeepSeek endpoint | Cloud provider API base URL. |
| `LLM_MODEL` | `deepseek-chat` | Cloud inference model name. |
| `EMBED_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformer embedding model. |
| `RETRIEVAL_MODE` | `hybrid` | Selects `hybrid`, `vector`, or `bm25`. |
| `MMR_LAMBDA` | `0.7` | Controls the relevance/diversity balance. |
| `INGEST_LIMIT` | `300` | Number of stories fetched per ingestion run. |
| `COMMENTS_PER_STORY` | `10` | Maximum comments retained per story. |
| `SESSION_SECRET` | Development default | Secret used to sign session cookies. |

The listed defaults should be kept synchronized with `src/config.py`.

### 9.2 Changing AI Providers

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

### 9.3 Retrieval Configuration

The retrieval engine supports three configurations:

| Mode | Behavior |
|---|---|
| `vector` | FAISS semantic retrieval only. |
| `bm25` | SQLite FTS5 keyword retrieval only. |
| `hybrid` | Combines vector and keyword rankings through RRF. |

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

The `MMR_LAMBDA` variable controls the relevance-diversity balance.

| Value | Behavior |
|---|---|
| `1.0` | Prioritizes relevance without a diversity penalty. |
| `0.7` | Default balance, favoring relevance. |
| `0.5` | Equal weighting of relevance and diversity. |
| `0.3` | Places greater emphasis on diversity. |

Example:

```powershell
$env:MMR_LAMBDA="1.0"
uvicorn src.main:app --reload
```

---

## 10. API Reference

The FastAPI backend exposes endpoints for application health, discussion feeds, retrieval, AI generation, summarization, analytics, and authentication.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Returns service status, vector count, and active model information. |
| GET | `/live` | Retrieves recent Hacker News stories through the backend. |
| GET | `/stories?limit=` | Retrieves recent stories across supported sources. |
| GET | `/search?q=&k=` | Performs retrieval against the local index. |
| GET | `/ask/stream?q=&k=` | Streams a RAG-generated response with citations. |
| GET | `/summarize?url=` | Streams a summary of an external HTML or PDF URL. |
| GET | `/analytics?limit=&source=` | Retrieves warehouse aggregates and fact records. |
| GET / POST | `/login` | Handles authentication. |
| GET / POST | `/register` | Handles user registration. |
| GET | `/logout` | Clears the active session. |

**Interactive API documentation**

While the application is running, visit:

`http://localhost:8000/docs`

The Swagger interface provides an interactive view of the available API operations and their request parameters.

---

## 11. Testing

HN-Sage includes an automated test suite covering important application components.

### 11.1 Unit and Integration Tests

Run the tests using:

```bash
python -m pytest tests/test_system.py -v
```

The test suite covers:

- Database operations.
- Retrieval engine behavior.
- Prompt construction.
- API functionality.
- Integration between application components.

### 11.2 Retrieval Evaluation

Run the retrieval benchmark separately:

```bash
python -m src.scripts.eval
```

The evaluation framework measures:

- Recall@5.
- Mean Reciprocal Rank (MRR).
- Average retrieval latency.

For detailed results, refer to the [Retrieval Evaluation](#6-retrieval-evaluation) section.

---

## 12. Design Decisions

This section explains the main architectural decisions behind HN-Sage.

### 12.1 One Shared Index for Multiple Sources

All supported sources use a shared embedding model and FAISS index.

Using a single index simplifies retrieval and ranking across platforms. Separate source-specific indexes could provide additional flexibility, but would introduce more complexity in storage and result fusion.

### 12.2 Rank Fusion Instead of Raw Score Fusion

Dense vector similarity and BM25 scores use different scales.

Directly combining their raw scores can allow one retrieval method to dominate the other.

RRF avoids this issue by combining ranking positions rather than raw relevance scores.

### 12.3 SQLite for Operational and Analytical Storage

SQLite keeps the application lightweight and easy to run without requiring a separate database server.

WAL mode supports concurrent readers while allowing database writes. The database also supports FTS5 indexing and the structured tables required by the warehouse.

This approach is appropriate for the project's current deployment and dataset size, although a larger production deployment may require a server-based database.

### 12.4 Local-First AI Inference

Ollama is the default inference provider, allowing language-model execution on the host machine.

Cloud inference is available through an OpenAI-compatible API configuration.

This design gives users control over where inference takes place while keeping the retrieval and application architecture independent of the selected provider.

### 12.5 Separate Operational and Analytical Workloads

The operational database supports ingestion, application data, and retrieval-related records.

The warehouse provides a structured environment for analytical queries and dashboard reporting.

Separating these responsibilities makes the application easier to extend and maintain.

---

## 13. Security and Privacy

### 13.1 Authentication

HN-Sage uses session-based authentication.

Security mechanisms include:

- **Password Hashing:** Passwords are hashed using bcrypt through Passlib.
- **Signed Sessions:** Session cookies use itsdangerous signing.
- **HTTP-Only Cookies:** Prevent JavaScript from directly accessing the session cookie.
- **Registration and Login:** Provides account creation and authentication workflows.

HTTP-only cookies reduce exposure to certain client-side attacks, but do not replace broader web security protections.

### 13.2 Credential Management

- Store API keys and session secrets in environment variables.
- Do not commit `.env` files to version control.
- Replace development secrets before deployment.
- Change the default administrator password.
- Avoid exposing API credentials in frontend JavaScript.

### 13.3 Data Privacy

HN-Sage follows a local-first approach.

**When using Ollama:**

- Database files remain on the local machine.
- FAISS indexes remain local.
- Embedding and retrieval operations run locally.
- LLM inference runs through the local Ollama service.

External source ingestion still requires network access to the supported platforms.

**When using cloud inference:**

When `LLM_PROVIDER=openai` is configured, prompts and retrieved discussion passages are sent to the configured API provider.

Users should review the provider's data-handling policies before enabling cloud inference.

---

## 14. Limitations and Future Improvements

HN-Sage provides a working foundation for multi-source retrieval and AI-assisted knowledge discovery. However, several areas can be improved.

### Current Limitations

**Evaluation Dataset Size**

The current golden dataset contains 25 queries. A larger dataset with graded relevance judgments would provide stronger evidence of retrieval quality.

**MMR Representation**

MMR operates over a single vector per story in the current implementation. A passage-level or thread-centroid representation could better capture the structure of longer discussions.

**Cross-Source Deduplication**

The same article may appear on both Hacker News and Lobsters. Cross-source deduplication is not currently implemented, so similar results may appear more than once.

**Conversation Context**

The application currently uses single-turn interactions. Persistent multi-turn conversation context is not yet implemented.

### Future Improvements

- Integrate additional discussion sources such as Reddit, Stack Overflow, and GitHub Discussions.
- Introduce cross-encoder reranking to improve retrieval precision.
- Expand the evaluation dataset and use graded relevance judgments.
- Implement cross-source deduplication.
- Add persistent conversation history and multi-turn context.
- Expand analytics with topic clustering and trend analysis.
- Improve monitoring, logging, and ingestion observability.
- Introduce containerized deployment through Docker.
- Explore scalable database and vector-storage alternatives.

---

## 15. Academic Project Context

HN-Sage is developed as a final project integrating concepts and practical applications from four computing subjects.

| Subject | Concepts Demonstrated | Project Implementation |
|---|---|---|
| Application Development and Emerging Technologies (ICS 106) | Artificial intelligence, RAG, LLM integration, vector search, and emerging technologies | AI-powered question answering, provider abstraction, streaming generation, and document summarization |
| Systems Integration and Architecture (SIA) | API integration, modular architecture, design patterns, and orchestration | Hacker News and Lobsters adapters, layered architecture, and background processing |
| Advanced Database Systems (ADS) | Database design, indexing, migrations, data warehousing, ETL, and analytics | SQLite, FTS5, synchronization triggers, Star Schema, and warehouse queries |
| Full Stack Web Development (FSWD) | Frontend development, backend services, authentication, and API communication | HTML, CSS, JavaScript, FastAPI, session authentication, and interactive dashboard |

### Project Outcomes

The completed system demonstrates the integration of several major computing concepts into one application:

1. A functional multi-source web application.
2. A centralized knowledge base for technology discussions.
3. A hybrid information retrieval engine.
4. An AI-powered question-answering system with source references.
5. A provider-independent LLM integration layer.
6. An operational database and analytical data warehouse.
7. An ETL pipeline and interactive analytics dashboard.
8. A modular architecture with authentication and automated testing.

---

<p align="center">
  <strong>HN-Sage</strong><br>
  Turning Community Discussions into Searchable Knowledge.
</p>