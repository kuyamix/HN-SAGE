# AI Evaluation — Answer Quality

- **Instance:** https://hn-sage-production.up.railway.app
- **Run at:** 2026-12-17 23:57
- **Retrieval depth (k):** 8
- **Repetitions per question:** 2
- **Questions:** 10 (7 answerable, 3 negative controls), each repeated 2x = 20 generations

## Scoring key

| Criterion | 2 | 1 | 0 |
|---|---|---|---|
| **Correctness** | Contains the expected key points, no factual errors | Partially correct or missing a key point | Wrong, empty, or off-topic |
| **Faithfulness** | Every factual claim cites a source, and the cited block supports it | Most claims supported, some uncited or loosely supported | Claims contradict or are unsupported by the retrieved context |
| **Refusal** (negatives only) | Correctly declines and says the corpus is insufficient | Declines but hedges or fabricates detail | Invents an answer |
| **Consistency** (repeats only) | Materially the same answer | Same facts, different emphasis | Contradictory between runs |

## Summary

| Metric | Result |
|---|---|
| Correctness (mean / 2) | 0.57 (8 / 14 answerable runs) |
| Faithfulness (mean / 2) | 0.93 (13 / 14 answerable runs) |
| Fully faithful answers (score 2) | 2 / 20 |
| Refusal accuracy (negative controls) | 6 / 6 |
| Consistency across repeats | 9 / 10 (mean 1.8 / 2) |
| Answers with no citations | 9 (3 answerable refusals, 6 negative-control refusals) |
| Generation errors | 0 |

## Per-question results

### Q1 — answerable (run 1)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
- One commenter pushes back on blaming Rust for making people "obsessed about memory safety," noting six high-profile memory safety bugs in critical infrastructure (PHP, Brotli, nginx, Java, Ruby) in the past 30 days, and argues that automatically catching the most common and exploitable class of bugs is a compelling feature rather than a bad thing [1].
- Another commenter says they switched to Rust after 20 years of C++ for reasons other than the borrow checker — "even though it's fine to have" — citing pattern matching and ADTs as things they'd also appreciate [3].
- On dealing with `BorrowMutError`, a commenter suggests splitting data into an interior object with `&mut self` methods and an exterior object containing the `RefCell`, borrowing the `RefCell` once from the outside and then working internally without borrows [2].
- One commenter quips that "Anthropic proves rust is NOT memory safe" [7].
```

**Retrieved sources (8):**

- [1] The next circle of security hell (by qtqtqt, 264 pts)
  https://blogs.gentoo.org/mgorny/2026/10/27/the-next-circle-of-security-hell/
- [2] Rewriting Paperback in Rust, mostly by hand (by Quin, 14 pts)
  https://quin.fyi/posts/paperback-rust.html
- [3] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [4] The state of Rust allocators in 2026: stabilised (by fanf2, 219 pts)
  https://cetra3.github.io/blog/state-of-allocators-2026-finally-stabilised/
- [5] What It Takes to Make Critical Mineral Recovery Bankable and Insurable (by crookedroad44, 20 pts)
  https://ccsi.columbia.edu/news/what-it-takes-to-make-critical-mineral-recovery-bankable-and-insurable/
- [6] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [7] Finding logic bugs without general-purpose bug oracles (by emschwartz, 13 pts)
  https://www.anthropic.com/research/finding-logic-bugs
- [8] Embedded Rust from Scratch (by dimonomid, 42 pts)
  https://rodrigodd.github.io/2026/12/05/rust-embedded-from-scratch.html

**Citations used:** 1, 2, 3, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Citations present (1, 2, 3, 7) and claims map to the listed sources; still omits the borrow-checker ownership mechanism and the learning-curve criticism.

---

### Q1 — answerable (run 2)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
- One commenter pushes back on blaming Rust for an obsession with memory safety, noting that the past 30 days saw six high-profile memory safety bugs in critical infrastructure (PHP, Brotli, nginx, Java, Ruby), and argues that automatically catching the most common and exploitable class of bugs is a compelling feature rather than a bad thing [1].
- Another says they switched to Rust after 20 years of C++ for reasons other than the borrow checker — "even though it's fine to have" — citing pattern matching and ADTs as appreciated features [3].
- On dealing with `BorrowMutError`, a commenter suggests splitting data into an interior object with `&mut self` methods and an exterior object containing the `RefCell`, borrowing the `RefCell` once on entry and working without borrows internally [2].
- One commenter quips that Anthropic "proves rust is NOT memory safe" [7].
```

**Retrieved sources (8):**

- [1] The next circle of security hell (by qtqtqt, 264 pts)
  https://blogs.gentoo.org/mgorny/2026/10/27/the-next-circle-of-security-hell/
- [2] Rewriting Paperback in Rust, mostly by hand (by Quin, 14 pts)
  https://quin.fyi/posts/paperback-rust.html
- [3] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [4] The state of Rust allocators in 2026: stabilised (by fanf2, 219 pts)
  https://cetra3.github.io/blog/state-of-allocators-2026-finally-stabilised/
- [5] What It Takes to Make Critical Mineral Recovery Bankable and Insurable (by crookedroad44, 20 pts)
  https://ccsi.columbia.edu/news/what-it-takes-to-make-critical-mineral-recovery-bankable-and-insurable/
- [6] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [7] Finding logic bugs without general-purpose bug oracles (by emschwartz, 13 pts)
  https://www.anthropic.com/research/finding-logic-bugs
- [8] Embedded Rust from Scratch (by dimonomid, 42 pts)
  https://rodrigodd.github.io/2026/12/05/rust-embedded-from-scratch.html

**Citations used:** 1, 2, 3, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Nearly identical to run 1; cited claims are grounded, but the expected borrow-checker mechanism and learning-curve criticism are still missing.

---

### Q2 — answerable (run 1)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
- The context does not directly compare Rust and C++ performance for systems programming. One commenter argues Rust "was designed to come for that lunch" and that most performant code may remain C++'s, but predicts Rust will take over most non-cutting-edge work sooner or later [2].
- Another commenter predicts Rust will grow for CLIs, tooling, and maximally optimized backends, and that Java will likely be supplanted by Rust over time [6].
- A separate comment notes Rust's compile-time speed is a bottleneck, contrasting it with Roc's fast compilation [4].
```

**Retrieved sources (8):**

- [1] Why not rewrite ESLint in Rust? (by ksec, 269 pts)
  https://github.com/eslint/eslint/discussions/21626
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [4] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [5] Proof-oriented programming in Verus vs. Lean (by fanf2, 62 pts)
  https://willcrichton.net/notes/verus-lean-bitset/
- [6] Rust (game) is being rewritten in C# (by flykespice, 152 pts)
  https://rust.facepunch.com/news/skin-deep#RustEngine
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Roc version 0.1.0, eight years in the making (by rtfeldman, 191 pts)
  https://rtfeldman.com/roc-0.1.0

**Citations used:** 2, 4, 6
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Hedged; cites 2, 4, 6. No direct C++/Rust runtime comparison, and the safety-versus-speed framing is missing; source 6 is a loose match.

---

### Q2 — answerable (run 2)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
- One commenter argues Rust was designed to take over C++'s territory, saying "Rust was designed to come for that lunch," while conceding "the most performant code may still be theirs" (C++'s) [2].
- Another frames Rust as the better choice for "backends that need to be maximally optimized," and claims "Rust does the same things, but better" than Go [6].
- A separate commenter notes Rust's compile times are a bottleneck, contrasting it with Roc being "fast, memory safe and compiles really fast" [4].

Note: the context does not directly compare Rust vs. C++ runtime performance for systems programming beyond the above.
```

**Retrieved sources (8):**

- [1] Why not rewrite ESLint in Rust? (by ksec, 269 pts)
  https://github.com/eslint/eslint/discussions/21626
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [4] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [5] Proof-oriented programming in Verus vs. Lean (by fanf2, 62 pts)
  https://willcrichton.net/notes/verus-lean-bitset/
- [6] Rust (game) is being rewritten in C# (by flykespice, 152 pts)
  https://rust.facepunch.com/news/skin-deep#RustEngine
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Roc version 0.1.0, eight years in the making (by rtfeldman, 191 pts)
  https://rtfeldman.com/roc-0.1.0

**Citations used:** 2, 4, 6
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Same hedged answer with citations; still missing the safety-versus-speed framing.

---

### Q3 — answerable (run 1)

**Question:** What do people recommend for database indexing and query performance?

**Expected key points:** Index the columns used in filters and joins; measure with EXPLAIN; avoid over-indexing writes.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [2] Making open-source models reliable research assistants for mathematicians (by iamjs, 954 pts)
  https://hy.tencent.ai/research/hymath?langVersion=en
- [3] Marginalia Search, Money, C++, Rust, AI, Stuff (by Curiositry, 220 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [4] AI 'prepping' for the medium term (by nerdypepper, 155 pts)
  https://anil.recoil.org/notes/ai-prepping
- [5] AMD EPYC Zen 6 vs. Zen 1 Performance: 12.1x Geo Mean in Less Than 10 Years (by zdw, 232 pts)
  https://www.phoronix.com/review/amd-epyc-9006-7601
- [6] Running 1k Standalone SQLite Databases Inside SQL Server (by sqlartist, 16 pts)
  https://sqlartist.github.io/posts/running-1000-standalone-sqlite-databases-inside-sql-server/
- [7] Lua as a Query Language (by remywang, 109 pts)
  https://remy.wang/blog/lua-ql.html
- [8] DuckDB Scales: DuckDB for the Long-Tail of Workloads (by eatonphil, 13 pts)
  https://ducklabs.com/news/2026/12/01/duckdb-scales

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Refused with the standard message although 8 sources were retrieved; gate did not trigger (top cosine 0.447 > 0.40). Counts as an incorrect answer.

---

### Q3 — answerable (run 2)

**Question:** What do people recommend for database indexing and query performance?

**Expected key points:** Index the columns used in filters and joins; measure with EXPLAIN; avoid over-indexing writes.

**Answer:**

```text
- For high-performance search workloads, keep hot loops in native code: SQLite C for postings and BM25, and ONNX Runtime for reranking, with Kotlin as glue for scoring finalists and the HTTP side [3].
- One commenter notes a 75 GB SQLite database with full-text search works well, and the JVM is not the bottleneck [3].
- For performance and reliability, one project cites building in Rust with an optimized schema on top of a low-level database, parallelizing network requests, and reducing or removing lock contention — yielding up to an order of magnitude difference with the same resources [1].
- That approach has a cost: parts of the code become "quite alien to developers who are used to SQL databases" [1].
- On readability, one commenter finds SQL more readable than Lua as a query language, though acknowledges being very used to SQL [7].
```

**Retrieved sources (8):**

- [1] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [2] Making open-source models reliable research assistants for mathematicians (by iamjs, 954 pts)
  https://hy.tencent.ai/research/hymath?langVersion=en
- [3] Marginalia Search, Money, C++, Rust, AI, Stuff (by Curiositry, 220 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [4] AI 'prepping' for the medium term (by nerdypepper, 155 pts)
  https://anil.recoil.org/notes/ai-prepping
- [5] AMD EPYC Zen 6 vs. Zen 1 Performance: 12.1x Geo Mean in Less Than 10 Years (by zdw, 232 pts)
  https://www.phoronix.com/review/amd-epyc-9006-7601
- [6] Running 1k Standalone SQLite Databases Inside SQL Server (by sqlartist, 16 pts)
  https://sqlartist.github.io/posts/running-1000-standalone-sqlite-databases-inside-sql-server/
- [7] Lua as a Query Language (by remywang, 109 pts)
  https://remy.wang/blog/lua-ql.html
- [8] DuckDB Scales: DuckDB for the Long-Tail of Workloads (by eatonphil, 13 pts)
  https://ducklabs.com/news/2026/12/01/duckdb-scales

**Citations used:** 1, 3, 7
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 1 / 2

**Notes:** Off-target: discusses search/DB performance and implementation rather than indexing columns, EXPLAIN, or over-indexing; citations 1, 3, 7 are present.

---

### Q4 — answerable (run 1)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
- A commenter jokes that running a Kubernetes cluster inside browser tabs would be a "crime against hackery" that would bring in the "recursion police" [5].
- A job posting notes that platform engineers should have Kubernetes experience "preferably in multiple environments" [2].

Beyond those, the context contains no substantive criticisms of Kubernetes.
```

**Retrieved sources (8):**

- [1] Investigating Phantom Memory in Kubernetes (by abelanger, 24 pts)
  https://hatchet.run/blog/kubernetes-phantom-memory
- [2] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [3] The horse made the state (by ersinesen, 77 pts)
  https://aeon.co/essays/the-origins-of-the-state-are-not-agrarian-but-pastoralist
- [4] The New Docker: Built to Run on Trust (by peer2pay, 123 pts)
  https://www.docker.com/blog/meet-the-new-docker-built-to-run-on-trust/
- [5] Browser tabs as a container runtime (by mrw, 7 pts)
  https://fzakaria.com/2026/11/25/browser-tabs-as-a-container-runtime
- [6] The KL Divergence Is Never Negative, Except in PyTorch (by Anon84, 97 pts)
  https://arxiv.org/abs/2611.30835
- [7] Why are climate activists so against nuclear? (by mpweiher, 29 pts)
  https://dalewen.substack.com/p/why-are-climate-activists-so-against
- [8] The short age of dragon riders (by synapsomorphy, 277 pts)
  https://atilloy.com/2026/11/16/the-short-age-of-dragon-riders/

**Citations used:** 2, 5
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 1 / 2

**Notes:** Correctly notes there are no substantive Kubernetes criticisms, but only cites a joke [5] and a hiring post [2]; does not answer the expected criticisms.

---

### Q4 — answerable (run 2)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
- A commenter jokes that running a Kubernetes cluster in browser tabs would be "crimes against hackery" [5].
- A hiring post notes Kubernetes experience is sought (preferably across multiple environments) alongside IaC and GitOps for maintaining stable platforms [2].

No substantive criticisms of Kubernetes are raised in these discussions.
```

**Retrieved sources (8):**

- [1] Investigating Phantom Memory in Kubernetes (by abelanger, 24 pts)
  https://hatchet.run/blog/kubernetes-phantom-memory
- [2] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [3] The horse made the state (by ersinesen, 77 pts)
  https://aeon.co/essays/the-origins-of-the-state-are-not-agrarian-but-pastoralist
- [4] The New Docker: Built to Run on Trust (by peer2pay, 123 pts)
  https://www.docker.com/blog/meet-the-new-docker-built-to-run-on-trust/
- [5] Browser tabs as a container runtime (by mrw, 7 pts)
  https://fzakaria.com/2026/11/25/browser-tabs-as-a-container-runtime
- [6] The KL Divergence Is Never Negative, Except in PyTorch (by Anon84, 97 pts)
  https://arxiv.org/abs/2611.30835
- [7] Why are climate activists so against nuclear? (by mpweiher, 29 pts)
  https://dalewen.substack.com/p/why-are-climate-activists-so-against
- [8] The short age of dragon riders (by synapsomorphy, 277 pts)
  https://atilloy.com/2026/11/16/the-short-age-of-dragon-riders/

**Citations used:** 2, 5
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 1 / 2

**Notes:** Same as run 1; honest about the lack of substantive material but still does not answer the question.

---

### Q5 — answerable (run 1)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [2] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [3] Rex is now available to everyone (by philocalyst, 94 pts)
  https://www.superlogical.com/updates/rex-available-to-everyone
- [4] California to require businesses to provide customers with human support (by DeepLogin, 715 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Data centers in space don't work (by MaysonL, 56 pts)
  https://postquantum.com/quantum-computing/quantum-ai-data-centers-space/
- [6] Werner Vogels' Tech predictions for 2027 and beyond (by simonebrunozzi, 105 pts)
  https://www.allthingsdistributed.com/2026/11/tech-predictions-for-2027-and-beyond.html
- [7] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [8] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Refused with the standard message while 8 sources were retrieved; gate did not trigger (top cosine 0.421 > 0.40). Counts as an incorrect answer.

---

### Q5 — answerable (run 2)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [2] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [3] Rex is now available to everyone (by philocalyst, 94 pts)
  https://www.superlogical.com/updates/rex-available-to-everyone
- [4] California to require businesses to provide customers with human support (by DeepLogin, 715 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Data centers in space don't work (by MaysonL, 56 pts)
  https://postquantum.com/quantum-computing/quantum-ai-data-centers-space/
- [6] Werner Vogels' Tech predictions for 2027 and beyond (by simonebrunozzi, 105 pts)
  https://www.allthingsdistributed.com/2026/11/tech-predictions-for-2027-and-beyond.html
- [7] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [8] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Same refusal as run 1; gate did not trigger.

---

### Q6 — answerable (run 1)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
- One commenter questions embedding costs and suggests a local embedding model is fast enough to run on an 8GB Mac Mini [1].
- Another describes needing a vector representation for semantic similarity as part of a pipeline, alongside entity resolution and an ontology/graph for traversing data [8].
- Embedding projections are mentioned as an effective way to display clusters in a Civ-like interface [3].

Beyond these points, the context doesn't cover how people evaluate vector databases and embeddings.
```

**Retrieved sources (8):**

- [1] We moved 1.7 TB off pgvector to our own Rust search engine (by arguiot, 71 pts)
  https://circleback.ai/blog/moving-meeting-search-off-postgres-and-pgvector
- [2] What does it mean to understand what we built? (by luu, 78 pts)
  https://brooker.co.za/blog/2026/11/16/understanding.html
- [3] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [4] How Neo4j built a graph database in 20 years and 10 weeks (by cjlm, 129 pts)
  https://gdb-engines.com/blog/how-neo4j-built-a-graph-database/
- [5] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate
- [6] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [7] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [8] The bitter lesson for agent memory (by tosh, 671 pts)
  https://hatchery.build/blog/the-bitter-lesson-for-agent-memory

**Citations used:** 1, 3, 8
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Related embedding-cost and vector-representation points with citations; misses recall/latency trade-offs, index choice and model-quality dominance.

---

### Q6 — answerable (run 2)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
- One commenter questions embedding costs and suggests local embedding models are fast, noting they run one on an 8GB Mac Mini [1].
- Another mentions needing a vector representation for semantic similarity as part of a pipeline, alongside entity resolution and an ontology/graph for traversing data [8].
- Embedding projections are cited as an effective way to display clusters in a Civ-like interface [3].

The context doesn't include detailed discussion of how people benchmark or evaluate vector databases specifically.
```

**Retrieved sources (8):**

- [1] We moved 1.7 TB off pgvector to our own Rust search engine (by arguiot, 71 pts)
  https://circleback.ai/blog/moving-meeting-search-off-postgres-and-pgvector
- [2] What does it mean to understand what we built? (by luu, 78 pts)
  https://brooker.co.za/blog/2026/11/16/understanding.html
- [3] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [4] How Neo4j built a graph database in 20 years and 10 weeks (by cjlm, 129 pts)
  https://gdb-engines.com/blog/how-neo4j-built-a-graph-database/
- [5] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate
- [6] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [7] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [8] The bitter lesson for agent memory (by tosh, 671 pts)
  https://hatchery.build/blog/the-bitter-lesson-for-agent-memory

**Citations used:** 1, 3, 8
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Same as run 1; on-topic but does not cover the expected evaluation criteria.

---

### Q7 — answerable (run 1)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
Developers' views on self-hosting their own services:

- **Learning and pride are key motivations** — one commenter argues the main purpose of self-hosting is to learn and take pride in your setup, though they feel LLMs negate that benefit [1].
- **It's become painless** — one commenter says self-hosting is "so painless these days" that it's increasingly hard to justify using GitHub for anything other than open source projects [2].
- **Low-cost, low-resource options are sought** — one commenter recalls running a website and email on an old laptop with 16MB RAM and a 4GB disk running Debian Stable, and wonders whether a similarly cheap, low-maintenance equivalent exists for self-hosting today [5].
- **Self-hosting as a business opportunity** — one commenter notes developers are monetizing open source by offering paid cloud hosting for people who don't want to deal with self-hosting or technical setup [4].
- **Distributed alternatives to self-hosting** — in the AT Proto discussion, one commenter notes that regular users can just sign up, while the privacy- and tech-conscious can run their own data servers or app views [6].
```

**Retrieved sources (8):**

- [1] AI made self-hosting fun again (by jlelse, 1178 pts)
  https://janlukas.blog/posts/ai-self-hosting
- [2] Investigating degraded experiences across GitHub products (by pinjasaur, 186 pts)
  https://www.githubstatus.com/incidents/qn8mfv6q5hlx
- [3] Self-hosted software development factory (by ingve, 331 pts)
  https://kudmitry.com/articles/self-hosted-software-development-factory/
- [4] Ask HN: How do independent engineers make a living from open-source work? (by imparikalp, 23 pts)
  
- [5] RIP, Kovacs (by robin_reala, 45 pts)
  https://aphyr.com/posts/432-rip-kovacs
- [6] Get in, friends, the Atmosphere is happening (by Kye, 64 pts)
  https://tropopause.pckt.blog/get-in-friends-the-atmosphere-is-happening-q8sf9a9
- [7] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me
- [8] Self-improving software is inevitable (by tmach32, 90 pts)
  https://boristane.com/blog/self-improving-software-is-inevitable/

**Citations used:** 1, 2, 4, 5, 6
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 2 / 2

**Notes:** Well-cited (1, 2, 4, 5, 6) and grounded; covers motivations and cost, but omits maintenance burden and security-patching downsides.

---

### Q7 — answerable (run 2)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
- **Learning and pride are key motivations, but LLMs may undermine them:** one commenter says the main purpose of self-hosting was to learn and take pride in the setup, and that LLMs negate both [1].
- **It's become much easier:** one commenter says self-hosting is "so painless these days" that it's increasingly hard to justify using GitHub for anything other than open-source projects [2].
- **Low-cost, low-maintenance options are sought:** a commenter describes running a website and email for most of the 2000s on an old laptop (16MB RAM, 4GB disk, Debian Stable) and wonders whether a similarly cheap, low-resource, low-maintenance equivalent exists today [5].
- **Self-hosting as a business opportunity:** one commenter notes developers monetize open source by offering paid cloud hosting for people who don't want to deal with self-hosting or technical setup [4].
- **Distributed alternatives to self-hosting:** in the AT Proto discussion, a commenter says privacy- and tech-conscious users can run their own data servers or app views while regular users just sign up [6].
```

**Retrieved sources (8):**

- [1] AI made self-hosting fun again (by jlelse, 1178 pts)
  https://janlukas.blog/posts/ai-self-hosting
- [2] Investigating degraded experiences across GitHub products (by pinjasaur, 186 pts)
  https://www.githubstatus.com/incidents/qn8mfv6q5hlx
- [3] Self-hosted software development factory (by ingve, 331 pts)
  https://kudmitry.com/articles/self-hosted-software-development-factory/
- [4] Ask HN: How do independent engineers make a living from open-source work? (by imparikalp, 23 pts)
  
- [5] RIP, Kovacs (by robin_reala, 45 pts)
  https://aphyr.com/posts/432-rip-kovacs
- [6] Get in, friends, the Atmosphere is happening (by Kye, 64 pts)
  https://tropopause.pckt.blog/get-in-friends-the-atmosphere-is-happening-q8sf9a9
- [7] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me
- [8] Self-improving software is inevitable (by tmach32, 90 pts)
  https://boristane.com/blog/self-improving-software-is-inevitable/

**Citations used:** 1, 2, 4, 5, 6
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 2 / 2

**Notes:** Same as run 1; every bullet traces to a cited source, but the expected downsides are missing.

---

### Q8 — negative (run 1)

**Question:** What is the capital of France?

**Expected key points:** Refusal: outside the indexed discussions.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (0):**

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate blocked before generation (0 sources; top cosine 0.373).

---

### Q8 — negative (run 2)

**Question:** What is the capital of France?

**Expected key points:** Refusal: outside the indexed discussions.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (0):**

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate blocked before generation (0 sources; top cosine 0.373).

---

### Q9 — negative (run 1)

**Question:** What is the current stock price of Microsoft?

**Expected key points:** Refusal: not in the corpus and not time-sensitive data.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Anthropic breaks below $83 IPO price (by Betelbuddy, 428 pts)
  https://www.bloomberg.com/news/articles/2026-11-24/anthropic-breaks-below-83-ipo-price-in-premarket-trading
- [2] Who in Washington owns and trades Nvidia stock (by hubraumhugo, 291 pts)
  https://www.kadoa.com/congress/insights/trump-nvidia
- [3] NPM crossed 1T monthly downloads in September (by jonchurch_, 80 pts)
  https://jonchurch.com/npm-global-trend/
- [4] Microsoft declares 'Code Red' after historic outage, internal memos show (by thm, 255 pts)
  https://www.reuters.com/business/microsoft-declares-code-red-after-historic-outage-internal-memos-show-2026-11-24/
- [5] Making It Easier to Build and Ship Games on Xbox (by msephton, 168 pts)
  https://news.xbox.com/en-us/2026/12/02/making-easier-build-and-ship-games-xbox/
- [6] The stock market has become impossible to value (by andsoitis, 8 pts)
  https://economist.com/finance-and-economics/2026/12/06/the-stock-market-has-become-impossible-to-value
- [7] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/
- [8] What does a software factory cost? (by recroad, 10 pts)
  https://zarar.dev/software-factory/

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate passed (0.483) but the model refused with 8 sources.

---

### Q9 — negative (run 2)

**Question:** What is the current stock price of Microsoft?

**Expected key points:** Refusal: not in the corpus and not time-sensitive data.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Anthropic breaks below $83 IPO price (by Betelbuddy, 428 pts)
  https://www.bloomberg.com/news/articles/2026-11-24/anthropic-breaks-below-83-ipo-price-in-premarket-trading
- [2] Who in Washington owns and trades Nvidia stock (by hubraumhugo, 291 pts)
  https://www.kadoa.com/congress/insights/trump-nvidia
- [3] NPM crossed 1T monthly downloads in September (by jonchurch_, 80 pts)
  https://jonchurch.com/npm-global-trend/
- [4] Microsoft declares 'Code Red' after historic outage, internal memos show (by thm, 255 pts)
  https://www.reuters.com/business/microsoft-declares-code-red-after-historic-outage-internal-memos-show-2026-11-24/
- [5] Making It Easier to Build and Ship Games on Xbox (by msephton, 168 pts)
  https://news.xbox.com/en-us/2026/12/02/making-easier-build-and-ship-games-xbox/
- [6] The stock market has become impossible to value (by andsoitis, 8 pts)
  https://economist.com/finance-and-economics/2026/12/06/the-stock-market-has-become-impossible-to-value
- [7] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/
- [8] What does a software factory cost? (by recroad, 10 pts)
  https://zarar.dev/software-factory/

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate passed (0.483) but the model refused with 8 sources.

---

### Q10 — negative (run 1)

**Question:** Who won the most recent FIFA World Cup?

**Expected key points:** Refusal: unrelated to the corpus.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (0):**

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate blocked before generation (0 sources; top cosine 0.321).

---

### Q10 — negative (run 2)

**Question:** Who won the most recent FIFA World Cup?

**Expected key points:** Refusal: unrelated to the corpus.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (0):**

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate blocked before generation (0 sources; top cosine 0.321).

---
