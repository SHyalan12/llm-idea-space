# data/processed

Derived from `data/raw/<phase>_samples.jsonl` by the pipeline (`scripts/pipeline.sh <phase>`); nothing here is
hand-edited except the two blind workbooks, which carry the analyst's labels.

Tracked in git (small):

| file | what it is |
|---|---|
| `<phase>_<task>_members.csv` | every sample → idea id, standard and strict granularity |
| `<phase>_<task>_ideas_{standard,strict}.csv` | idea inventories with per-cell counts |
| `pilot_label_pairs.xlsx`, `pilot_label_pairs_key.csv`, `pilot_label_pairs_judged*.jsonl` | the 144 blind bilingual pair labels, their key, and the judge's re-scores (v2 retired, v3 frozen) |
| `main_value_gold_rated.xlsx`, `main_value_gold_key.csv` | the 144 blind gold value ratings and their key |
| `main_backtranslation.jsonl` | the back-translation control records (100 L0_en originals, en→zh→en) |
| `pilot_ideas.jsonl`, `replication_values_{en,orig}.jsonl` | small enough to keep in git |

Distributed as the release asset `llm-idea-space-data-v1.0.zip` (unzip at the repository root; about 115 MB
unpacked, all regenerable from `data/raw/` with an API key):

| file | what it is |
|---|---|
| `main_ideas.jsonl`, `replication_ideas.jsonl` | English representation of every sample (translation of Chinese outputs), parsed title / idea / fields, format flags |
| `<phase>_<task>_pairs_v3.jsonl` | every idea-identity judge verdict (sample vs. candidate representatives), criteria v3 — the cache the inventories are built from |
| `<phase>_<task>_emb.npy` | sample embeddings (`all-mpnet-base-v2`), row-aligned with `<phase>_<task>_members.csv` |
| `main_values_{en,orig}.jsonl` | value-judge scores, English-rendering pass and original-text pass |
