# Related work

[Explore the full reading list](REFERENCES.md).

[Wadden and colleagues](https://arxiv.org/abs/2004.14974) study scientific claim verification with evidence from scientific abstracts. The distinction between locating a rationale and deciding support motivates page-level evidence review here. This project adds a separate measurement path. No SciFact benchmark score is claimed.

[Lewis and colleagues](https://arxiv.org/abs/2005.11401) combine retrieval with generation for knowledge-intensive tasks. ReplicAI instead evaluates search results and answer behavior separately. A model can mention a requested fact without presenting the right source, so those outcomes have distinct metrics.

[Thakur and colleagues](https://arxiv.org/abs/2104.08663) examine heterogeneous information retrieval in BEIR. Their emphasis on different tasks motivates comparing lexical and dense baselines under common judgments. Our use of evaluation utilities on two artificial papers cannot establish out-of-domain transfer.

[Edge and colleagues](https://arxiv.org/abs/2404.16130) describe graph-based summarization for global questions. Here graph context comes from bounded, typed paths linked to evidence. The algorithms and evaluation questions differ. The observed graph result concerns the local implementation.

[Akiba and colleagues](https://arxiv.org/abs/1907.10902) present Optuna for hyperparameter optimization. Our study limits its choices to a reviewed finite set and records validation separately from the exploratory final measurement. Its three trials do not evaluate long-run optimizer performance.
