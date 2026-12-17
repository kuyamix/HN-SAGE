# Warehouse Analytics

Source: `data\hn.db` · 1115 stories · 880 distinct authors · date keys 20261121–20261209

## 1. Source comparison

| Source | Stories | Share | Mean score | Median score | Mean comments | Median comments |
|---|---:|---:|---:|---:|---:|---:|
| hn | 991 | 88.9% | 192.3 | 78.0 | 101.7 | 27.0 |
| lobsters | 124 | 11.1% | 32.2 | 17.0 | 10.4 | 3.5 |

## 2. Engagement concentration

- Total comments across the corpus: 102,053
- Stories with zero comments: 131 (11.7%)
- Share of all comments held by the top 10% of stories: **56.9%**
- Median comments per story: 20.0, maximum: 3,837

## 3. Author concentration

| Author | Stories | Total score |
|---|---:|---:|
| DeepLogin | 12 | 5413 |
| surprisetalk | 12 | 3075 |
| zdw | 11 | 3027 |
| jaz | 1 | 2871 |
| intunderflow | 1 | 2774 |
| janvdberg | 1 | 2485 |
| United857 | 1 | 2084 |
| MrBuddyCasino | 1 | 2014 |
| gmays | 10 | 2009 |
| tosh | 7 | 1915 |

Top 10 authors hold **14.2%** of all points across 1.1% of the author dimension.

## 4. Temporal distribution

| Date | Stories | Mean score |
|---|---:|---:|
| 2026-11-21 | 9 | 375.0 |
| 2026-11-22 | 35 | 332.6 |
| 2026-11-23 | 55 | 338.7 |
| 2026-11-24 | 90 | 149.3 |
| 2026-11-25 | 115 | 144.7 |
| 2026-11-26 | 56 | 71.9 |
| 2026-11-27 | 12 | 306.0 |
| 2026-11-28 | 31 | 314.4 |
| 2026-11-29 | 51 | 234.0 |
| 2026-11-30 | 81 | 210.7 |
| 2026-12-01 | 93 | 200.8 |
| 2026-12-02 | 164 | 120.4 |
| 2026-12-03 | 84 | 172.8 |
| 2026-12-04 | 61 | 252.8 |
| 2026-12-05 | 124 | 111.4 |
| 2026-12-06 | 44 | 46.0 |
| 2026-12-08 | 5 | 30.4 |
| 2026-12-09 | 5 | 8.4 |

Weekday distribution: Wednesday 284, Tuesday 188, Saturday 164, Thursday 140, Monday 136, Sunday 130, Friday 73

## 5. Interpretation

### Finding 1 — Source mix and engagement

Hacker News supplies 991 of 1,115 stories (88.9%) and dominates engagement as
well: mean score 192.3 against Lobsters' 32.2, and mean comments 101.7 against
10.4. Lobsters contributes roughly one ninth of both volume and discussion.
The corpus is therefore effectively HN-dominated and can support only a
supplementary, not a comparative, role for Lobsters; any "cross-source" claim is
in practice a claim about Hacker News with a small appended sample.

**Decision:** ingest Lobsters at comparable depth before drawing cross-source
conclusions, or state the finding explicitly as HN-centric and use Lobsters as a
validation sample.

### Finding 2 — Skew and the choice of summary statistic

Both sources are strongly right-skewed. On Hacker News the mean score (192.3) is
2.5× the median (78.0) and mean comments (101.7) is **3.8×** the median (27.0);
Lobsters shows the same shape (32.2 vs 17.0 and 10.4 vs 3.5). Across the corpus
the maximum of 3,837 comments is **192×** the median of 20, the top 10% of
stories hold **56.9%** of all 102,053 comments, and 11.7% of stories have none.

The mean is therefore driven by a small number of viral threads and describes no
typical story. This is the analytical decision the project makes:

**Decision:** report medians and the zero-comment share rather than means, and
never compare sources or authors by mean score without stating the skew.

### Finding 3 — Author concentration

Concentration by points is moderate — the top ten authors (1.1% of 880) hold
14.2% of all points — but the composition of that list matters more than its
size. Five of the ten reached it with a **single** story (jaz 2,871; intunderflow
2,774; janvdberg 2,485; United857 2,084; MrBuddyCasino 2,014), while DeepLogin
reached it with twelve and gmays with ten.

Total score therefore mixes sustained output with single viral submissions and is
not a measure of contributor productivity or quality.

**Decision:** normalize per-author comparisons per story (mean or median score
per submission), or label the ranking explicitly as "most points accumulated"
rather than an author quality metric.

### Finding 4 — Temporal distribution

The corpus spans 18 distinct dates (2026-11-21 to 2026-12-09) with one gap
(12-07) and highly uneven daily volume: 5 to 164 stories per day, with mean score
ranging from 8.4 to 375.0. The two smallest days (12-08 and 12-09, five stories
each) correspond to a single ingestion run rather than to a genuine fall in
community activity, and the weekday totals (Wednesday 284, Friday 73) are
confounded with the sampling schedule — top stories were collected on particular
days.

**Decision:** exclude partial-ingestion days from any time-series or trend claim,
and do not present weekday aggregates without stating the sampling method.

### Decision supported

Taken together the measurements support four concrete decisions: **report medians
rather than means**; **treat Lobsters as supplementary until ingested at
comparable depth**; **normalize author comparisons per story**; and **exclude
partial-ingestion days from trend analysis**. Each follows from a measured
distribution rather than from assumption. The dashboard implements the first
three: it shows median and mean values side by side and ranks authors by median
score per story (requiring at least two stories per author), rather than by total
accumulated points.
