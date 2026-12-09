# Third-Party Attributions

HN-Sage's own source is licensed under MIT (see `LICENSE`). It depends on the
following projects, each used under its own licence. No third-party code was
modified or vendored; all dependencies are installed from PyPI or a CDN.

## Runtime libraries

| Component | Purpose | Licence |
|---|---|---|
| FastAPI | HTTP framework | MIT |
| Uvicorn | ASGI server | BSD-3-Clause |
| Starlette | ASGI toolkit (via FastAPI) | BSD-3-Clause |
| Jinja2 | Server-side templates | BSD-3-Clause |
| passlib | Password hashing abstraction | BSD-3-Clause |
| bcrypt | Password hashing primitive | Apache-2.0 |
| itsdangerous | Signed session cookies | BSD-3-Clause |
| python-dotenv | `.env` loading | BSD-3-Clause |
| SQLite (via `sqlite3`) | Operational store and FTS5 | Public domain |
| FAISS (`faiss-cpu`) | Vector similarity search | MIT |
| sentence-transformers | Embedding model wrapper | Apache-2.0 |
| transformers | Model runtime | Apache-2.0 |
| PyTorch | Tensor runtime | BSD-3-Clause |
| numpy | Array operations | BSD-3-Clause |
| requests / httpx | HTTP clients | Apache-2.0 / BSD-3-Clause |
| beautifulsoup4 | HTML extraction | MIT |
| pypdf | PDF text extraction | BSD-3-Clause |
| curl_cffi | Browser-impersonating HTTP client | MIT |
| Chart.js | Dashboard charts (CDN) | MIT |
| Inter (Google Fonts) | Typography | SIL Open Font License 1.1 |

## Models

| Model | Use | Licence |
|---|---|---|
| `sentence-transformers/all-MiniLM-L6-v2` | Passage and query embeddings | Apache-2.0 |
| `deepseek-chat` (DeepSeek API) | Answer generation | Provider terms of service |
| `llama3.2` (Ollama, optional) | Local answer generation | Meta Llama licence |

## Data sources

Discussion titles, URLs, scores, comment counts and public comment text are
retrieved from the official Hacker News Firebase API and the Lobsters public
JSON endpoints. Content remains the property of the original authors;
HN-Sage stores it locally for indexing and displays links back to the source.
No user-identifying data is collected from those platforms. Ollama, DeepSeek and
compatible providers are used strictly through their documented APIs.
