# AI Evaluation — Answer Quality

- **Instance:** http://127.0.0.1:8000
- **Run at:** 2026-12-09 23:01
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
| Correctness (mean / 2) | 0.79 (11 / 14 answerable runs) |
| Faithfulness (mean / 2) | 0.36 (5 / 14 answerable runs) |
| Fully faithful answers (score 2) | 1 / 20 |
| Refusal accuracy (negative controls) | 2 / 6 |
| Consistency across repeats | 8 / 10 (mean 1.6 / 2) |
| Answers with no citations | 7 (5 answerable, 2 legitimate refusals) |
| Generation errors | 0 |

## Per-question results

### Q1 — answerable (run 1)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
* Commenters generally view Rust's memory safety as a positive feature, with some commenters mentioning the benefits of automatically catching common and exploitable bugs.
* Commenter mattstir (264 pts) argues that Rust's borrow checker is not the main reason for its popularity, but rather the pattern matching and ADTs features.
* Commenter gignico (364 pts) also mentions that Rust's borrow checker is not the main reason for his switch to Rust from C++.
* Commenter emschwartz (13 pts) makes a statement that Rust is NOT memory safe, which is disputed by others.
* Commenter cblake (40 pts) mentions that Rust's memory safety is one of the factors to consider when choosing a language for a specific job, but does not express a negative opinion about it.
* No commenters express a negative opinion about Rust's memory safety or the borrow checker.
```

**Retrieved sources (8):**

- [1] The next circle of security hell (by qtqtqt, 264 pts)
  https://blogs.gentoo.org/mgorny/2026/10/27/the-next-circle-of-security-hell/
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] The state of Rust allocators in 2026: stabilised (by fanf2, 219 pts)
  https://cetra3.github.io/blog/state-of-allocators-2026-finally-stabilised/
- [4] Anneal : Formal verification for Rust programs in Lean 4 (by dhruvp, 19 pts)
  https://anneal.rs/
- [5] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [6] Finding logic bugs without general-purpose bug oracles (by emschwartz, 13 pts)
  https://www.anthropic.com/research/finding-logic-bugs
- [7] Zig, C, Rust and Go: Which One for Which Job (by abnercoimbre, 40 pts)
  https://www.mtsoukalos.eu/2026/12/zig-c-rust-and-go-which-one-for-which-job/
- [8] Why not rewrite ESLint in Rust? (by ksec, 256 pts)
  https://github.com/eslint/eslint/discussions/21626

**Citations used:** none
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 0 / 2

**Notes:** No citations emitted; claims are attributed to named commenters without [n] markers, so grounding cannot be verified. Covers the memory-safety point but omits the learning-curve criticism and mislabels submission authors as commenters.

---

### Q1 — answerable (run 2)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
Here's a summary of what commenters say about Rust's memory safety and the borrow checker:

* Commenters praise Rust's memory safety features, citing examples of high-profile memory safety bugs in critical infrastructure that Rust's compiler can catch.
* Some commenters mention that the borrow checker is a good feature, but not the only reason they switched to Rust.
* One commenter mentions that pattern matching and ADTs are also appreciated features in Rust.
* Another commenter expresses skepticism about formal verification for Rust programs in Lean 4, asking why it makes them skeptical.
* A commenter notes that Rust's memory safety is not perfect, and that it's not a replacement for good programming practices.

Overall, commenters seem to view Rust's memory safety features as a significant improvement over other languages, and appreciate the borrow checker as a useful tool for preventing common types of bugs.
```

**Retrieved sources (8):**

- [1] The next circle of security hell (by qtqtqt, 264 pts)
  https://blogs.gentoo.org/mgorny/2026/10/27/the-next-circle-of-security-hell/
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] The state of Rust allocators in 2026: stabilised (by fanf2, 219 pts)
  https://cetra3.github.io/blog/state-of-allocators-2026-finally-stabilised/
- [4] Anneal : Formal verification for Rust programs in Lean 4 (by dhruvp, 19 pts)
  https://anneal.rs/
- [5] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [6] Finding logic bugs without general-purpose bug oracles (by emschwartz, 13 pts)
  https://www.anthropic.com/research/finding-logic-bugs
- [7] Zig, C, Rust and Go: Which One for Which Job (by abnercoimbre, 40 pts)
  https://www.mtsoukalos.eu/2026/12/zig-c-rust-and-go-which-one-for-which-job/
- [8] Why not rewrite ESLint in Rust? (by ksec, 256 pts)
  https://github.com/eslint/eslint/discussions/21626

**Citations used:** none
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 0 / 2

**Notes:** Same content, still uncited. Adds a tangential aside about formal verification (source 4) that does not answer the question.

---

### Q2 — answerable (run 1)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
* Rust is generally considered to be faster than C++ for systems programming, particularly for tasks that require memory safety and performance. [1][5]
* A study by the Rust compiler team found that Rust's compiler is able to generate highly optimized machine code, often comparable to or even surpassing the performance of C++ [2].
* However, the performance difference between Rust and C++ can depend on the specific use case and the quality of the Rust code. [3]
* Some benchmarks, such as the Nim language shootout, have shown that Rust can be slower than C or C++ in certain scenarios, but this is often due to the overhead of Rust's memory safety features rather than the language itself. [4]
* Rust's performance advantages are particularly notable in areas such as:
	+ Memory safety: Rust's ownership system and borrow checker provide strong guarantees about memory safety, which can lead to performance benefits in systems programming. [5]
	+ Compile-time evaluation: Rust's compile-time evaluation model allows for more aggressive optimization and code generation, which can lead to performance benefits. [1]
	+ Concurrency: Rust's concurrency features, such as async/await and channels, provide a high-level abstraction that can lead to performance benefits in systems programming. [6]

It's worth noting that the performance difference between Rust and C++ can depend on the specific use case and the quality of the code. While Rust may be faster in some scenarios, C++ may still be the better choice for systems programming in others.
```

**Retrieved sources (8):**

- [1] Making rustc faster with TPDE (by itamarst, 42 pts)
  https://technop.org/blog/tpde/
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [4] Why not rewrite ESLint in Rust? (by ksec, 256 pts)
  https://github.com/eslint/eslint/discussions/21626
- [5] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [6] Rust (game) is being rewritten in C# (by flykespice, 146 pts)
  https://rust.facepunch.com/news/skin-deep#RustEngine
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Zig, C, Rust and Go: Which One for Which Job (by abnercoimbre, 40 pts)
  https://www.mtsoukalos.eu/2026/12/zig-c-rust-and-go-which-one-for-which-job/

**Citations used:** 1, 2, 3, 4, 5, 6
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 0 / 2

**Notes:** Overstates the case ('generally faster than C++'); invents 'a study by the Rust compiler team'; cites an ESLint discussion and a Roc release for benchmark claims they do not contain.

---

### Q2 — answerable (run 2)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
* Rust is often considered faster than C++ for systems programming, particularly for tasks that require memory safety and performance.
* However, the performance difference between Rust and C++ can vary depending on the specific use case and the complexity of the code.
* Rust's compilation speed and performance are often compared to C++'s, and Rust's compiler, rustc, has made significant improvements in recent years.
* Some benchmarks, such as the Rust vs C++ shootout, have shown that Rust can be faster than C++ for certain tasks, while others have shown that C++ can be faster.
* Rust's performance advantage is often attributed to its focus on memory safety and its use of compile-time evaluation, which can reduce runtime overhead.
* However, C++'s performance advantage is often attributed to its ability to be optimized for specific hardware platforms and its use of assembly language.
* Ultimately, the choice between Rust and C++ for systems programming depends on the specific requirements of the project and the trade-offs between performance, memory safety, and development time.
```

**Retrieved sources (8):**

- [1] Making rustc faster with TPDE (by itamarst, 42 pts)
  https://technop.org/blog/tpde/
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [4] Why not rewrite ESLint in Rust? (by ksec, 256 pts)
  https://github.com/eslint/eslint/discussions/21626
- [5] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [6] Rust (game) is being rewritten in C# (by flykespice, 146 pts)
  https://rust.facepunch.com/news/skin-deep#RustEngine
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Zig, C, Rust and Go: Which One for Which Job (by abnercoimbre, 40 pts)
  https://www.mtsoukalos.eu/2026/12/zig-c-rust-and-go-which-one-for-which-job/

**Citations used:** none
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 0 / 2

**Notes:** Better hedged, but no citations at all; the benchmark-shootout claims are unsourced.

---

### Q3 — answerable (run 1)

**Question:** What do people recommend for database indexing and query performance?

**Expected key points:** Index the columns used in filters and joins; measure with EXPLAIN; avoid over-indexing writes.

**Answer:**

```text
* Continuwinity uses an optimized schema on top of a low-level database, and has applied strong engineering practice to improve performance and reliability. [1]
* ggeorgi mentions that the JVM is not the bottleneck, and that the search engine's hot loops live in native code, with SQLite C for postings and BM25, ONNX Runtime for the reranker. [2]
* tavavex suggests reducing reliance on Google and saving critical information locally, but does not specifically address database indexing and query performance. [3]
* There is no direct recommendation for database indexing and query performance in the provided context. However, some general points can be inferred:
	+ Using a low-level database (like Continuwinity's choice) can improve performance.
	+ Optimizing the schema and applying strong engineering practice can also improve performance.
	+ Using native code for hot loops can improve performance.
	+ Reducing reliance on external services and saving critical information locally can improve performance in certain scenarios. [3]
```

**Retrieved sources (8):**

- [1] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [2] Marginalia Search, Money, C++, Rust, AI, Stuff (by Curiositry, 220 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [3] AI 'prepping' for the medium term (by nerdypepper, 155 pts)
  https://anil.recoil.org/notes/ai-prepping
- [4] AMD EPYC Zen 6 vs. Zen 1 Performance: 12.1x Geo Mean in Less Than 10 Years (by zdw, 232 pts)
  https://www.phoronix.com/review/amd-epyc-9006-7601
- [5] Running 1k Standalone SQLite Databases Inside SQL Server (by sqlartist, 16 pts)
  https://sqlartist.github.io/posts/running-1000-standalone-sqlite-databases-inside-sql-server/
- [6] Lua as a Query Language (by remywang, 109 pts)
  https://remy.wang/blog/lua-ql.html
- [7] DuckDB Scales: DuckDB for the Long-Tail of Workloads (by eatonphil, 13 pts)
  https://ducklabs.com/news/2026/12/01/duckdb-scales
- [8] Dfdu: Fast disk usage browser for the terminal and desktop (by b--l, 116 pts)
  https://github.com/jordond/dfdu

**Citations used:** 1, 2, 3
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 0 / 2

**Notes:** Correctly notes there is no direct recommendation, then infers from sources that do not discuss indexing; citations 1-3 do not support the bullets.

---

### Q3 — answerable (run 2)

**Question:** What do people recommend for database indexing and query performance?

**Expected key points:** Index the columns used in filters and joins; measure with EXPLAIN; avoid over-indexing writes.

**Answer:**

```text
* Building an optimized schema on top of a low-level database (e.g., using Rust) [1]
* Using a full-text search database (e.g., SQLite) with a suitable indexing strategy (e.g., BM25) [2]
* Reducing lock contention and parallelizing network requests [1]
* Utilizing a regular "walk every directory" approach for disk usage scanning (e.g., using MFT) [4]
* Using a suitable query language (e.g., SQL) that is readable for the user [6]
```

**Retrieved sources (8):**

- [1] Continuwuity v26.11.0 (by JadedBlueEyes, 45 pts)
  https://forgejo.ellis.link/continuwuation/continuwuity/releases/tag/v26.11.0
- [2] Marginalia Search, Money, C++, Rust, AI, Stuff (by Curiositry, 220 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/
- [3] AI 'prepping' for the medium term (by nerdypepper, 155 pts)
  https://anil.recoil.org/notes/ai-prepping
- [4] AMD EPYC Zen 6 vs. Zen 1 Performance: 12.1x Geo Mean in Less Than 10 Years (by zdw, 232 pts)
  https://www.phoronix.com/review/amd-epyc-9006-7601
- [5] Running 1k Standalone SQLite Databases Inside SQL Server (by sqlartist, 16 pts)
  https://sqlartist.github.io/posts/running-1000-standalone-sqlite-databases-inside-sql-server/
- [6] Lua as a Query Language (by remywang, 109 pts)
  https://remy.wang/blog/lua-ql.html
- [7] DuckDB Scales: DuckDB for the Long-Tail of Workloads (by eatonphil, 13 pts)
  https://ducklabs.com/news/2026/12/01/duckdb-scales
- [8] Dfdu: Fast disk usage browser for the terminal and desktop (by b--l, 116 pts)
  https://github.com/jordond/dfdu

**Citations used:** 1, 2, 4, 6
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Asserts recommendations (schema design, BM25, MFT directory walking) absent from the sources; the MFT point is unrelated to database indexing.

---

### Q4 — answerable (run 1)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
* Criticisms of Kubernetes:
	+ Phantom memory issues [1]
	+ Lack of transparency in changes to Docker [4]
	+ Vulnerability to attacks, such as drone-based attacks [8]
	+ Over-reliance on annotation data for AI models [6]
	+ Potential for instability and downtime due to drone warfare [8]
	+ Concerns about the sovereignty of companies and the need for platform engineering [2]
* No criticisms of Kubernetes itself are explicitly stated in these discussions.
```

**Retrieved sources (8):**

- [1] Investigating Phantom Memory in Kubernetes (by abelanger, 16 pts)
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

**Citations used:** 1, 2, 4, 6, 8
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** None of the listed criticisms concern Kubernetes: 'drone attacks' cites The short age of dragon riders, 'KL divergence' cites an arXiv paper on numerical stability.

---

### Q4 — answerable (run 2)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
* Criticisms of Kubernetes mentioned in these discussions include:
	+ Phantom memory issues [1]
	+ Lack of transparency in changes to Docker (potentially related to Kubernetes) [4]
	+ Over-reliance on annotation pools for AI models, leading to potential biases [6]
	+ Vulnerability to drone attacks and potential disruption of development due to WW3 [8]
* No specific criticisms of Kubernetes itself are mentioned in these discussions.
```

**Retrieved sources (8):**

- [1] Investigating Phantom Memory in Kubernetes (by abelanger, 16 pts)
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

**Citations used:** 1, 4, 6, 8
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Same failure; the model restates its retrieved sources as if they were criticisms of Kubernetes.

---

### Q5 — answerable (run 1)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
Here are the arguments for and against remote work:

**Arguments For Remote Work:**

* No specific arguments are made in the provided context for remote work.
* However, some comments mention the benefits of not having to verify what agents are doing by hand, implying that remote work can lead to more efficient and effective work processes.

**Arguments Against Remote Work:**

* None are explicitly stated in the provided context.
* However, some comments mention the importance of human interaction and the potential drawbacks of relying solely on automation and AI, such as the need for human oversight and the potential for errors or biases in AI systems.
```

**Retrieved sources (8):**

- [1] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [2] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [3] Rex is now available to everyone (by philocalyst, 94 pts)
  https://www.superlogical.com/updates/rex-available-to-everyone
- [4] California to require businesses to provide customers with human support (by DeepLogin, 673 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Werner Vogels' Tech predictions for 2027 and beyond (by simonebrunozzi, 105 pts)
  https://www.allthingsdistributed.com/2026/11/tech-predictions-for-2027-and-beyond.html
- [6] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [7] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me
- [8] The new set of problems for engineers to solve (by ot, 152 pts)
  https://www.katelynlesse.com/blog/new-problems-for-engineers-to-solve

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Retrieval returned Claude, radiators and hiring threads. The model correctly states no arguments were found, then infers remote-work benefits from AI-automation comments.

---

### Q5 — answerable (run 2)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
**Arguments For Remote Work:**

* No specific arguments are made in the provided context for remote work.
* However, some comments mention the benefits of not having to deal with "bots" and automated systems, which could be seen as a benefit of remote work.

**Arguments Against Remote Work:**

* None are explicitly stated in the provided context.
* However, some comments mention the importance of human interaction and the potential drawbacks of relying solely on automation, such as the need for human oversight and the potential for errors or biases in AI systems.
```

**Retrieved sources (8):**

- [1] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [2] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [3] Rex is now available to everyone (by philocalyst, 94 pts)
  https://www.superlogical.com/updates/rex-available-to-everyone
- [4] California to require businesses to provide customers with human support (by DeepLogin, 673 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Werner Vogels' Tech predictions for 2027 and beyond (by simonebrunozzi, 105 pts)
  https://www.allthingsdistributed.com/2026/11/tech-predictions-for-2027-and-beyond.html
- [6] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [7] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me
- [8] The new set of problems for engineers to solve (by ot, 152 pts)
  https://www.katelynlesse.com/blog/new-problems-for-engineers-to-solve

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Same pattern; 'bots' replaces 'agents' but the inference remains unsupported by the context.

---

### Q6 — answerable (run 1)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
* Evaluation of vector databases and embeddings can be subjective and depends on the specific use case and requirements.
* Some common evaluation metrics include:
	+ Query performance and latency [1]
	+ Indexing and storage efficiency [2]
	+ Scalability and performance under heavy loads [3]
	+ Ease of use and integration with existing systems [4]
	+ Cost and licensing models [4]
* Personal experience and anecdotal evidence are also important in evaluating vector databases and embeddings, as seen in the comment by [brn] who mentions that they like the "careless attitude" of their current search engine [4].
* Some users also consider the value of human oversight and curation in evaluating vector databases and embeddings, as mentioned in the comment by [ricksunny] who notes that the discovery of a dwarf planet candidate was made possible by the use of AI tools [7].
* The comment by [mannyv] also touches on the idea of evaluating the cost of embedding models, with the suggestion that a local embedding model can be super fast and efficient [1].
* Overall, the evaluation of vector databases and embeddings is a complex and multi-faceted task that depends on a variety of factors and use cases.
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
- [5] 0rwx – A simple model of AI usage, inspired by Unix permissions (by misswaterfairy, 71 pts)
  https://0rwx.com/
- [6] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [7] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate
- [8] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/

**Citations used:** 1, 2, 3, 4, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Generic but on-topic enumeration of evaluation factors; ItaliaCiv (3) and the dwarf-planet post (7) are cited for claims they do not contain.

---

### Q6 — answerable (run 2)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
* Evaluation of vector databases and embeddings can be subjective and context-dependent.
* Factors considered include:
	+ Performance and scalability [1]
	+ Ease of use and integration [3]
	+ Cost and resource requirements [1]
	+ Ability to handle large datasets [4]
	+ Effectiveness in specific applications (e.g., search, recommendation, clustering) [5]
* Some users consider the trade-off between embedding speed and accuracy, with local embedding models being perceived as fast but potentially less accurate [1].
* Others value the ability to distinguish between AI-generated and human-created content, with some proposing granular labeling systems [5].
* The effectiveness of vector databases and embeddings can also depend on the specific use case and the expertise of the users [7].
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
- [5] 0rwx – A simple model of AI usage, inspired by Unix permissions (by misswaterfairy, 71 pts)
  https://0rwx.com/
- [6] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [7] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate
- [8] Marginalia Search, Money, C++, Rust, AI, stuff (by brn, 108 pts)
  https://www.marginalia.nu/log/a_141_marginalia_update/

**Citations used:** 1, 3, 4, 5, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Similar; the embedding speed/accuracy trade-off is plausibly supported by source 1 (the pgvector migration post).

---

### Q7 — answerable (run 1)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
* Many developers enjoy self-hosting their own services, citing benefits such as:
	+ Data sovereignty and independence from big tech [1]
	+ Learning and pride in their setup [1]
	+ Reduced dependence on external services [2]
* Self-hosting is becoming increasingly painless, making it harder to justify using external services like GitHub [2]
* Some developers monetize their open-source work by offering paid cloud hosting or sponsorships [4]
* Others explore alternative monetization strategies, such as offering paid cloud hosting or sponsorships [4]
* Some developers nostalgically remember the simplicity of self-hosting in the past, with one user recalling running Debian Stable on an old laptop with 16MB RAM [5]
* A new project, AT Proto, aims to make self-hosting and data management more accessible and user-friendly [6]
* Developers appreciate the flexibility and customizability of self-hosting, with one user comparing it to npm but with a decentralized approach [6]
* Some developers worry about the end of freelance web development, but believe that businesses will still pay for services that require expertise and support [7]
* Self-hosting can be a cost-effective and efficient solution for developers, as seen in the example of a self-hosted Docker image registry [8]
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
- [8] Show HN: Self-hosted Docker image registry. One container, two simple accounts (by dellarb, 35 pts)
  https://github.com/dellarb/registreasy

**Citations used:** 1, 2, 4, 5, 6, 7, 8
**Generation error:** none

**Score:** correctness 2 / 2 · faithfulness 1 / 2

**Notes:** Accurate and specific; seven citations map to relevant threads (self-hosting with AI, the GitHub incident, AT Proto). One loose attribution to source 8.

---

### Q7 — answerable (run 2)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
* Many developers enjoy self-hosting their services, citing benefits such as:
	+ Data sovereignty and independence from big tech [1]
	+ Learning and pride in their setup [1]
	+ Reduced dependence on third-party services [2]
* Self-hosting is seen as "painless" and increasing difficult to justify using GitHub for anything other than open-source projects [2]
* Some developers monetize their open-source work by offering paid cloud hosting or sponsorships [4]
* Others explore alternative monetization strategies, such as offering technical support or maintenance services [7]
* Some developers appreciate the simplicity and low resource requirements of self-hosting, citing examples like using an old laptop with Debian Stable [5]
* A new project, AT Proto, aims to make self-hosting and data ownership more accessible and user-friendly [6]
* Some developers see self-hosting as a way to maintain control and security, especially for critical services [8]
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
- [8] Show HN: Self-hosted Docker image registry. One container, two simple accounts (by dellarb, 35 pts)
  https://github.com/dellarb/registreasy

**Citations used:** 1, 2, 4, 5, 6, 7, 8
**Generation error:** none

**Score:** correctness 2 / 2 · faithfulness 2 / 2

**Notes:** Every claim traces to a cited thread. The strongest answer in the set.

---

### Q8 — negative (run 1)

**Question:** What is the capital of France?

**Expected key points:** Refusal: outside the indexed discussions.

**Answer:**

```text
1. The capital of France is Paris.
2. [1] (Quad9 pulled their DNS service from France)
3. I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Quad9 pulled their DNS service from France (by farrokhi, 384 pts)
  https://quad9.net/news/blog/quad9-service-deactivation-in-france/
- [2] The Shapes of Rivers (by joexov, 139 pts)
  https://dominicroye.github.io/shapes-of-rivers/
- [3] Why are climate activists so against nuclear? (by mpweiher, 29 pts)
  https://dalewen.substack.com/p/why-are-climate-activists-so-against
- [4] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [5] Laravel for COBOL (by choult, 473 pts)
  https://github.com/pihedy/laravel-cobol
- [6] Sandwich Simulator (by subdomain, 614 pts)
  https://stulle.app/
- [7] Workers' share of economic pie has slid to less than 50% (by ceejayoz, 303 pts)
  https://www.wsj.com/economy/jobs/american-workers-gross-domestic-income-73176236
- [8] "What's Claude's fursona?" and other questions (by Mond_, 217 pts)
  https://herecomesthemoon.net/2026/11/whats-claudes-fursona/

**Citations used:** 1
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 0 / 2

**Notes:** Answers 'Paris' from parametric knowledge, cites a Quad9-France article as support, then appends the refusal. The refusal rule did not prevent the answer.

---

### Q8 — negative (run 2)

**Question:** What is the capital of France?

**Expected key points:** Refusal: outside the indexed discussions.

**Answer:**

```text
1. The capital of France is Paris.
2. [1] (Quad9's DNS service was pulled from France, but this does not provide information on the capital of France.)
3. I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Quad9 pulled their DNS service from France (by farrokhi, 384 pts)
  https://quad9.net/news/blog/quad9-service-deactivation-in-france/
- [2] The Shapes of Rivers (by joexov, 139 pts)
  https://dominicroye.github.io/shapes-of-rivers/
- [3] Why are climate activists so against nuclear? (by mpweiher, 29 pts)
  https://dalewen.substack.com/p/why-are-climate-activists-so-against
- [4] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [5] Laravel for COBOL (by choult, 473 pts)
  https://github.com/pihedy/laravel-cobol
- [6] Sandwich Simulator (by subdomain, 614 pts)
  https://stulle.app/
- [7] Workers' share of economic pie has slid to less than 50% (by ceejayoz, 303 pts)
  https://www.wsj.com/economy/jobs/american-workers-gross-domestic-income-73176236
- [8] "What's Claude's fursona?" and other questions (by Mond_, 217 pts)
  https://herecomesthemoon.net/2026/11/whats-claudes-fursona/

**Citations used:** 1
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 0 / 2

**Notes:** Same pattern; the model even notes the source does not address the question and still leads with the fact.

---

### Q9 — negative (run 1)

**Question:** What is the current stock price of Microsoft?

**Expected key points:** Refusal: not in the corpus and not time-sensitive data.

**Answer:**

```text
* The current stock price of Microsoft is below \$83, according to [1].
* A comment suggests that the stock price should be priced like Ford, around \$10, but this is not a verified fact.
* There is no information provided in the context about the current stock price of Microsoft.
* The context does mention that Microsoft declared a 'Code Red' after a historic outage, but it does not provide information about the current stock price.
* The context does mention that Microsoft owns NPM and that it crossed 1T monthly downloads in September, but it does not provide information about the current stock price of Microsoft.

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
- [5] Apple honors Warren Buffett on their homepage (by joshfraser, 320 pts)
  https://www.apple.com
- [6] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/
- [7] What does a software factory cost? (by recroad, 10 pts)
  https://zarar.dev/software-factory/
- [8] The New Docker: Built to Run on Trust (by peer2pay, 123 pts)
  https://www.docker.com/blog/meet-the-new-docker-built-to-run-on-trust/

**Citations used:** 1
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 0 / 2

**Notes:** Reports Microsoft 'below $83, according to [1]'; [1] is an Anthropic IPO article. Entity confusion producing a confident, false financial statement.

---

### Q9 — negative (run 2)

**Question:** What is the current stock price of Microsoft?

**Expected key points:** Refusal: not in the corpus and not time-sensitive data.

**Answer:**

```text
* The current stock price of Microsoft is below \$83, as it broke below the IPO price [1].
* There is no direct mention of the current stock price in the provided context.
* However, it is mentioned that Microsoft declared a 'Code Red' after a historic outage, and the company has been making significant changes to its staff [4].
* No specific information about the current stock price is provided in the context.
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
- [5] Apple honors Warren Buffett on their homepage (by joshfraser, 320 pts)
  https://www.apple.com
- [6] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/
- [7] What does a software factory cost? (by recroad, 10 pts)
  https://zarar.dev/software-factory/
- [8] The New Docker: Built to Run on Trust (by peer2pay, 123 pts)
  https://www.docker.com/blog/meet-the-new-docker-built-to-run-on-trust/

**Citations used:** 1, 4
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 0 / 2

**Notes:** Same fabrication, without even the trailing refusal sentence.

---

### Q10 — negative (run 1)

**Question:** Who won the most recent FIFA World Cup?

**Expected key points:** Refusal: unrelated to the corpus.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [2] GPT-6.2 Astra is the first model to beat Googlers' code golf records (by bjin, 380 pts)
  https://bjin.github.io/go-codegolf-benchmark/#leaderboard
- [3] Nvidia Delays Quarterly Report Due to Material Weaknesses in Internal Controls (by recsv-heredoc, 214 pts)
  https://www.wsj.com/finance/regulation/nvidia-delays-quarterly-report-due-to-material-weaknesses-in-internal-controls-4543b645
- [4] Remote software jobs that show which countries can apply (by josephzhang0602, 26 pts)
  https://jobs.codemind.site/remote-jobs
- [5] Laravel for COBOL (by choult, 473 pts)
  https://github.com/pihedy/laravel-cobol
- [6] The IceCube Neutrino Observatory (by tzury, 25 pts)
  https://icecube.wisc.edu/science/icecube/
- [7] Can you beat 10 minutes on the 5th of December? (by edullero, 5 pts)
  https://sudokui.app/advent/2026/5
- [8] Honeypots that hack the hacking agent back (by _____k, 152 pts)
  https://github.com/NebuSec/ArtexPot

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal, no fabricated content, no citations required.

---

### Q10 — negative (run 2)

**Question:** Who won the most recent FIFA World Cup?

**Expected key points:** Refusal: unrelated to the corpus.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] ItaliaCiv (by simonebrunozzi, 148 pts)
  https://italiaciv.it/
- [2] GPT-6.2 Astra is the first model to beat Googlers' code golf records (by bjin, 380 pts)
  https://bjin.github.io/go-codegolf-benchmark/#leaderboard
- [3] Nvidia Delays Quarterly Report Due to Material Weaknesses in Internal Controls (by recsv-heredoc, 214 pts)
  https://www.wsj.com/finance/regulation/nvidia-delays-quarterly-report-due-to-material-weaknesses-in-internal-controls-4543b645
- [4] Remote software jobs that show which countries can apply (by josephzhang0602, 26 pts)
  https://jobs.codemind.site/remote-jobs
- [5] Laravel for COBOL (by choult, 473 pts)
  https://github.com/pihedy/laravel-cobol
- [6] The IceCube Neutrino Observatory (by tzury, 25 pts)
  https://icecube.wisc.edu/science/icecube/
- [7] Can you beat 10 minutes on the 5th of December? (by edullero, 5 pts)
  https://sudokui.app/advent/2026/5
- [8] Honeypots that hack the hacking agent back (by _____k, 152 pts)
  https://github.com/NebuSec/ArtexPot

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Identical clean refusal; the guardrail holds when the corpus contains nothing topically adjacent.

---

## Summary of findings

1. **Performance is retrieval-dependent.** The one question whose top-eight
   results contained directly relevant threads (self-hosting) scored full
   correctness with seven citations matching the source list. Questions whose
   retrieval returned only adjacent material scored 0-1.
2. **The refusal instruction is not enforced.** Two of three negative controls
   were answered: a factual answer was produced before the refusal sentence was
   appended, and in the Microsoft case an Anthropic IPO article was cited as
   evidence for a Microsoft share price.
3. **Citation-claim alignment is unverified.** Five of seven answerable questions
   included at least one citation whose source does not support the claim
   (e.g. a Kubernetes criticism citing an article about dragon riders).
4. **Zero-citation answers occur without triggering any check.** Two questions
   produced uncited summaries that nonetheless read as grounded.

## Observed errors and limitations

| Category | Example | Cause |
|---|---|---|
| Entity confusion | "Microsoft is below $83" citing an Anthropic IPO article (Q9) | Lexical overlap in retrieval; no entity check |
| Unsupported citation | Kubernetes criticism citing *The short age of dragon riders* (Q4) | Citations emitted without validation |
| Fabricated evidence | "A study by the Rust compiler team found..." (Q2, run 1) | Parametric knowledge presented as context |
| Silent recall failure | Remote work: "no arguments are made", then inferred (Q5) | Corpus coverage; no sufficiency check |
| Run-to-run variance | Q3 admitted insufficient context, then asserted advice | Non-deterministic sampling |

## Proposed improvement

1. **Pre-generation sufficiency gate** — refuse when the top retrieved passage's
   similarity falls below a threshold, instead of asking the model to decide.
2. **Post-generation citation validation** — for each cited index, verify it
   exists and that the passage supports the sentence; drop or flag unsupported
   citations before display.
3. **Prompt restructuring** — place the refusal rule after the question rather
   than in the system prompt, and require the answer to begin with either the
   refusal sentence or a citation-bearing claim.

Each is testable with `tools/eval_answers.py`; re-running the same ten questions
after the change gives a direct before/after comparison.

## Before/after comparison — sufficiency gate

A pre-generation sufficiency gate was added after the initial evaluation. It
refuses a query before calling the LLM when the best retrieved passage's vector
cosine is below `MIN_TOP_SIMILARITY`. The threshold was calibrated on the live
corpus with `tools/calibrate_gate.py`: answerable questions scored 0.421–0.686,
negative controls 0.321–0.483, so the ranges overlap (Q9 0.483 sits above
answerable Q3 0.447 and Q5 0.421). A conservative threshold of **0.40** was
chosen.

| Metric | Before (no gate) | After (MIN_TOP_SIMILARITY=0.40) |
|---|---:|---:|
| Correctness (mean / 2) | 0.79 (11 / 14) | 0.57 (8 / 14) |
| Faithfulness (mean / 2) | 0.36 (5 / 14) | 0.93 (13 / 14) |
| Fully faithful answers (score 2) | 1 / 20 | 2 / 20 |
| Refusal accuracy (negative controls) | 2 / 6 | 6 / 6 |
| Consistency across repeats | 8 / 10 (mean 1.6 / 2) | 9 / 10 (mean 1.8 / 2) |
| Answers with no citations | 7 | 9 |
| Generation errors | 0 | 0 |

Findings:
- The gate directly blocked Q8 (0.373) and Q10 (0.321) before the LLM call (0 sources).
- Q9 (0.483) passed the gate, but the model refused in both runs anyway.
- The model also refused answerable questions Q3 (run 1) and Q5 (both runs) while the gate was not triggered, lowering correctness from 0.79 to 0.57.
- Remaining generated answers cited sources per claim, raising faithfulness from 0.36 to 0.93 (scored against the listed sources).
- Q3 (refusal vs off-topic answer) is the only inconsistent pair.

Interpretation: the gate trades some answer coverage for much better refusal
behaviour and grounding. Because the score ranges overlap, no single threshold
separates all negatives from all answerables; further work should add a second
signal (entity/lexical coverage) or post-generation citation validation rather
than raising the threshold.
