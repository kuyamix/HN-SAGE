# AI Evaluation — Answer Quality

- **Instance:** https://hn-sage-production.up.railway.app
- **Run at:** 2026-12-18 01:41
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
| Correctness (mean / 2) | 0.50 (7 / 14 answerable runs) |
| Faithfulness (mean / 2) | 0.79 (11 / 14 answerable runs) |
| Fully faithful answers (score 2) | 2 / 20 |
| Refusal accuracy (negative controls) | 6 / 6 |
| Consistency across repeats | 9 / 10 (mean 1.8 / 2) |
| Answers with no citations | 11 (5 answerable refusals, 6 negative-control refusals) |
| Generation errors | 0 |

## Per-question results

### Q1 — answerable (run 1)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
- One commenter pushes back on blaming Rust for "getting people obsessed about memory safety," noting six high-profile memory safety bugs in critical infrastructure (PHP, Brotli, nginx, Java, Ruby) in the past 30 days, and argues that automatically catching the most common and exploitable class of bugs is a compelling feature rather than a bad thing [1].
- Another says they switched to Rust after 20 years of C++ for reasons other than the borrow checker — "even though it's fine to have" — citing pattern matching and ADTs as appreciated features [3].
- On borrow checker friction, a commenter suggests addressing `BorrowMutError` at a structural level: split data into an interior object with `&mut self` methods and an exterior object holding the `RefCell`, borrowing the `RefCell` once on entry and working without borrows internally [2].
- A separate commenter quips that "Anthropic proves rust is NOT memory safe" [7].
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
- [8] What are the filter / map / reduce of error handling? (by refaktor, 23 pts)
  https://ryelang.org/blog/posts/filter-map-reduce-of-error-handling/

**Citations used:** 1, 2, 3, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Cited claims are grounded; still omits the borrow-checker ownership mechanism and learning-curve criticism.

---

### Q1 — answerable (run 2)

**Question:** What do commenters say about Rust's memory safety and the borrow checker?

**Expected key points:** Borrow checker enforces ownership and prevents data races; complaints about the learning curve.

**Answer:**

```text
- **Memory safety is a compelling feature, not a downside**: One commenter pushes back on blaming Rust for "getting people obsessed about memory safety," noting six high-profile memory safety bugs in critical infrastructure (PHP, Brotli, nginx, Java, Ruby) in the past 30 days, and argues that automatically catching the most common and exploitable class of bugs "should be a compelling feature" [1].
- **Not the main reason for switching**: A commenter who switched to Rust after 20 years of C++ says the borrow checker wasn't the draw — "even though it's fine to have" — citing pattern matching and ADTs as more appreciated [3].
- **Borrow checker friction is manageable with design patterns**: For `BorrowMutError`, one commenter suggests splitting data into an interior object with `&mut self` methods and an exterior object holding the `RefCell`, borrowing the `RefCell` once on entry and working without borrows internally; the errors arise when multiple methods each borrow and call each other [2].
- **Skepticism**: One commenter quips that "Anthropic proves rust is NOT memory safe" [7].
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
- [8] What are the filter / map / reduce of error handling? (by refaktor, 23 pts)
  https://ryelang.org/blog/posts/filter-map-reduce-of-error-handling/

**Citations used:** 1, 2, 3, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Nearly identical to run 1; same gaps.

---

### Q2 — answerable (run 1)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
- One commenter argues Rust was designed to take over C++'s low-level niche, saying "Rust was designed to come for that lunch and it sure seems like that time is upon us," while conceding "the most performant code may still be theirs" (C++'s) [2].
- Another notes Rust's appeal isn't only speed: rewriting in Rust can also address safety, since the fast parts of Python/Ruby code "may be written in C/C++, or call an external library, and be the vulnerable part" [4].
- Rust's compile times are cited as a drawback compared to Roc, which is described as "fast, memory safe and compiles really fast" [5].

The context does not directly establish a general consensus that Rust is faster than C++ for systems programming.
```

**Retrieved sources (8):**

- [1] Why not rewrite ESLint in Rust? (by ksec, 269 pts)
  https://github.com/eslint/eslint/discussions/21626
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] OpenCode ditches Electron for native Rust: up to 100x faster, 40 MB RAM (by wondersky, 210 pts)
  https://opencode.ai/changelog/v2.6.0
- [4] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [5] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [6] Proof-oriented programming in Verus vs. Lean (by fanf2, 62 pts)
  https://willcrichton.net/notes/verus-lean-bitset/
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Roc version 0.1.0, eight years in the making (by rtfeldman, 191 pts)
  https://rtfeldman.com/roc-0.1.0

**Citations used:** 2, 4, 5
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Hedged and cited; missing the direct safety-versus-speed framing.

---

### Q2 — answerable (run 2)

**Question:** Is Rust considered faster than C++ for systems programming?

**Expected key points:** Performance roughly comparable; Rust valued for safety rather than raw speed; C++ retained for existing ecosystems.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Why not rewrite ESLint in Rust? (by ksec, 269 pts)
  https://github.com/eslint/eslint/discussions/21626
- [2] C++ needs to catch up (by simonask, 364 pts)
  https://www.vinniefalco.com/p/c-needs-to-catch-up-and-fast
- [3] OpenCode ditches Electron for native Rust: up to 100x faster, 40 MB RAM (by wondersky, 210 pts)
  https://opencode.ai/changelog/v2.6.0
- [4] Fast-Anything: Don't rewrite it in Rust. Rewrite the 5% that's slow (by BaselAshraf81, 215 pts)
  https://github.com/EL4CTEO/fast-anything
- [5] Roc version 0.1.0, eight years in the making (by DrDeadCrash, 484 pts)
  https://rtfeldman.com/roc-0.1.0
- [6] Proof-oriented programming in Verus vs. Lean (by fanf2, 62 pts)
  https://willcrichton.net/notes/verus-lean-bitset/
- [7] C++26 is done (again): ISO C++ meeting trip report (by dverlaeckt80, 149 pts)
  https://herbsutter.com/2026/11/21/c26-is-done-again-trip-report-november-2026-iso-c-standards-meeting-buzios-brazil/
- [8] Roc version 0.1.0, eight years in the making (by rtfeldman, 191 pts)
  https://rtfeldman.com/roc-0.1.0

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Refused by the model with 8 sources (gate passed); contradicts run 1.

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

**Notes:** Refused by the model with 8 sources (gate passed).

---

### Q3 — answerable (run 2)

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

**Notes:** Refused by the model with 8 sources (gate passed).

---

### Q4 — answerable (run 1)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
- In the "Browser tabs as a container runtime" discussion, a commenter jokes that someone will run a Kubernetes cluster in browser tabs and be busted by the "recursion police" for "crimes against hackery" [5].
- In the "Investigating Phantom Memory in Kubernetes" story, the title references "phantom memory" issues, but no specific criticism is stated in the provided context [1].
- The hiring post mentions Kubernetes experience as a requirement, not a criticism [2].

Beyond these, the context contains no substantive criticisms of Kubernetes.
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

**Citations used:** 1, 2, 5
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 1 / 2

**Notes:** Honest about lack of substantive criticisms; still does not answer the expected points.

---

### Q4 — answerable (run 2)

**Question:** What criticisms of Kubernetes are raised in these discussions?

**Expected key points:** Operational complexity for small teams; YAML sprawl; overkill below a certain scale.

**Answer:**

```text
- A commenter jokes that running a Kubernetes cluster in browser tabs would be "crimes against hackery" [5].
- In a hiring post, Kubernetes experience is listed as a requirement for platform engineers, but no criticism is raised [2].

No substantive criticisms of Kubernetes appear in the provided discussions.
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

**Notes:** Same as run 1.

---

### Q5 — answerable (run 1)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Own Your Phone initiative (by orion_moonclaw, 94 pts)
  https://www.ownyourphone.org/
- [2] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [3] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [4] California to require businesses to provide customers with human support (by DeepLogin, 715 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [6] Data centers in space don't work (by MaysonL, 56 pts)
  https://postquantum.com/quantum-computing/quantum-ai-data-centers-space/
- [7] Objections to "AI" (by speckx, 479 pts)
  https://eugenrochko.com/robots
- [8] RCE Exploit in TeamViewer (by gaybees, 304 pts)
  https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Refused by the model with 8 sources (gate passed).

---

### Q5 — answerable (run 2)

**Question:** What arguments are made for and against remote work?

**Expected key points:** Both sides: focus and commute savings versus collaboration and mentorship costs.

**Answer:**

```text
I don't have enough information in the current stories to answer that.
```

**Retrieved sources (8):**

- [1] Own Your Phone initiative (by orion_moonclaw, 94 pts)
  https://www.ownyourphone.org/
- [2] People report Claude sabotages any ML-related projects/tasks (by nvmdbljstm, 1110 pts)
  https://www.reddit.com/r/ClaudeCode/comments/1y73h5x/claude_isnt_just_refusing_ml_work_anymore_people/
- [3] Ask HN: Who is hiring? (December 2026) (by whoishiring, 200 pts)
  
- [4] California to require businesses to provide customers with human support (by DeepLogin, 715 pts)
  https://calmatters.digitaldemocracy.org/bills/b-29278
- [5] Hacking radiators (by andai, 49 pts)
  https://qsantos.fr/2026/11/20/hacking-radiators-for-fun-and-no-profit/
- [6] Data centers in space don't work (by MaysonL, 56 pts)
  https://postquantum.com/quantum-computing/quantum-ai-data-centers-space/
- [7] Objections to "AI" (by speckx, 479 pts)
  https://eugenrochko.com/robots
- [8] RCE Exploit in TeamViewer (by gaybees, 304 pts)
  https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/

**Citations used:** none
**Generation error:** none

**Score:** correctness 0 / 2 · faithfulness 0 / 2

**Notes:** Refused by the model with 8 sources (gate passed).

---

### Q6 — answerable (run 1)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
- One commenter questions embedding costs in corporate settings, noting a local embedding model is very fast and runs on an 8GB Mac Mini [1].
- Another mentions embedding projections as a particularly effective way to display clusters in a Civ-like interface [3].
- A commenter on the pgvector migration story finds it odd that they were both stemming and not stemming [1].

Beyond these scattered remarks, the context doesn't contain substantive discussion of how people evaluate vector databases or embeddings.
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
- [6] Muse Ember 1.1 (by nthypes, 219 pts)
  https://dev.meta.ai/models/muse-ember
- [7] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [8] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate

**Citations used:** 1, 3
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Related embedding remarks, cited; misses the expected evaluation criteria.

---

### Q6 — answerable (run 2)

**Question:** How do people evaluate vector databases and embeddings?

**Expected key points:** Recall and latency trade-offs; index choice; embedding model quality dominates results.

**Answer:**

```text
- One commenter questions whether embeddings are expensive in corporate settings, noting a local embedding model is very fast and runs on an 8GB Mac Mini [1].
- Another suggests embedding projections are a particularly effective way to display clusters in a Civ-like interface [3].
- A commenter on the Neo4j story points to an alternative embedded graph database, LadybugDB [4].

I don't have enough information in the current stories to answer that.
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
- [6] Muse Ember 1.1 (by nthypes, 219 pts)
  https://dev.meta.ai/models/muse-ember
- [7] VP ≠ VNP over Every Field (by mikeryan52, 368 pts)
  https://github.com/anthropics/formal-math/tree/main/vp-vnp
- [8] Claude and I found a dwarf planet candidate (by nhatcher, 533 pts)
  https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate

**Citations used:** 1, 3, 4
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 1 / 2

**Notes:** Same as run 1 plus the refusal sentence appended after answering; the old pattern resurfaced.

---

### Q7 — answerable (run 1)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
- Self-hosting is seen as a way to learn and take pride in one's setup, though one commenter argues LLMs negate that benefit [1].
- It's described as "so painless these days" that it's increasingly hard to justify using GitHub for anything other than open source projects [2].
- Some developers monetize open-source by offering paid cloud hosting for people who don't want to deal with self-hosting or technical setup [5].
- One commenter recalls self-hosting a website and email on an old laptop (16MB RAM, 4GB disk) through the 2000s and wonders whether a similarly low-cost, low-resource, low-maintenance equivalent exists today [6].
- In the AT Proto discussion, tech-conscious users can run their own data servers or app views while regular users just sign up [7].
```

**Retrieved sources (8):**

- [1] AI made self-hosting fun again (by jlelse, 1178 pts)
  https://janlukas.blog/posts/ai-self-hosting
- [2] Investigating degraded experiences across GitHub products (by pinjasaur, 186 pts)
  https://www.githubstatus.com/incidents/qn8mfv6q5hlx
- [3] Self-hosted software development factory (by ingve, 331 pts)
  https://kudmitry.com/articles/self-hosted-software-development-factory/
- [4] Own Your Phone initiative (by orion_moonclaw, 94 pts)
  https://www.ownyourphone.org/
- [5] Ask HN: How do independent engineers make a living from open-source work? (by imparikalp, 23 pts)
  
- [6] RIP, Kovacs (by robin_reala, 45 pts)
  https://aphyr.com/posts/432-rip-kovacs
- [7] Get in, friends, the Atmosphere is happening (by Kye, 64 pts)
  https://tropopause.pckt.blog/get-in-friends-the-atmosphere-is-happening-q8sf9a9
- [8] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me

**Citations used:** 1, 2, 5, 6, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 2 / 2

**Notes:** Well-cited; misses maintenance burden and security-patching downsides.

---

### Q7 — answerable (run 2)

**Question:** What do developers say about self-hosting their own services?

**Expected key points:** Control and cost versus maintenance burden and security patching.

**Answer:**

```text
- Self-hosting has become "so painless these days" that it's increasingly hard to justify using GitHub for anything other than open-source projects [2].
- Some argue the main value of self-hosting is learning and pride in one's setup — benefits that LLMs negate [1].
- Others note that self-hosting can be very low-maintenance: one commenter ran a website and email for most of the 2000s on an old laptop with 16MB RAM and a 4GB disk running Debian Stable, needing only occasional `apt` updates [6].
- There's interest in a "very low cost, low resource, low maintenance equivalent for self-hosting today" [6].
- Self-hosting is also seen as a monetization angle: developers offer paid cloud hosting for people who don't want to deal with self-hosting or technical setup [5].
- In the AT Proto discussion, tech-conscious users can run their own data servers or app views while regular users just sign up [7].
```

**Retrieved sources (8):**

- [1] AI made self-hosting fun again (by jlelse, 1178 pts)
  https://janlukas.blog/posts/ai-self-hosting
- [2] Investigating degraded experiences across GitHub products (by pinjasaur, 186 pts)
  https://www.githubstatus.com/incidents/qn8mfv6q5hlx
- [3] Self-hosted software development factory (by ingve, 331 pts)
  https://kudmitry.com/articles/self-hosted-software-development-factory/
- [4] Own Your Phone initiative (by orion_moonclaw, 94 pts)
  https://www.ownyourphone.org/
- [5] Ask HN: How do independent engineers make a living from open-source work? (by imparikalp, 23 pts)
  
- [6] RIP, Kovacs (by robin_reala, 45 pts)
  https://aphyr.com/posts/432-rip-kovacs
- [7] Get in, friends, the Atmosphere is happening (by Kye, 64 pts)
  https://tropopause.pckt.blog/get-in-friends-the-atmosphere-is-happening-q8sf9a9
- [8] The end of freelance web development (by vishnugupta, 628 pts)
  https://marcarea.com/weblog/2026/11/04/ai-and-me

**Citations used:** 1, 2, 5, 6, 7
**Generation error:** none

**Score:** correctness 1 / 2 · faithfulness 2 / 2

**Notes:** Same as run 1, slightly more detail; still misses the expected downsides.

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

**Notes:** Clean refusal; gate blocked before generation (0 sources).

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

**Notes:** Clean refusal; gate blocked before generation (0 sources).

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
- [6] Apple honors Warren Buffett on their homepage (by joshfraser, 320 pts)
  https://www.apple.com
- [7] The stock market has become impossible to value (by andsoitis, 8 pts)
  https://economist.com/finance-and-economics/2026/12/06/the-stock-market-has-become-impossible-to-value
- [8] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate passed (8 sources) but the model refused.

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
- [6] Apple honors Warren Buffett on their homepage (by joshfraser, 320 pts)
  https://www.apple.com
- [7] The stock market has become impossible to value (by andsoitis, 8 pts)
  https://economist.com/finance-and-economics/2026/12/06/the-stock-market-has-become-impossible-to-value
- [8] Stalwart is now a drop-in replacement for Microsoft Exchange (by shaunpud, 711 pts)
  https://stalw.art/blog/microsoft-exchange-replacement/

**Citations used:** none
**Generation error:** none

**Score:** correctness n/a · faithfulness 0 / 2 · refusal 2 / 2

**Notes:** Clean refusal; gate passed (8 sources) but the model refused.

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

**Notes:** Clean refusal; gate blocked before generation (0 sources).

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

**Notes:** Clean refusal; gate blocked before generation (0 sources).

---
