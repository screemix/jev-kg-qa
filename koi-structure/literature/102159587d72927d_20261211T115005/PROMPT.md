Use the skill `literature-cluster-orchestrator` (.cursor/skills/literature-cluster-orchestrator/SKILL.md).

Run the full multi-agent protocol (partition → worker findings → cross-judgments → orchestrator clusters + Related Work) for this staged literature job.

## Research question
Which models are used to find answers in a graph? How do they differ from our approach? Which three methods rank highest on the evaluation metrics, and what strengths contribute to their performance?

## Staged inputs (already selected by the user)
- Papers JSON: `/Users/alla/Documents/tree/jev-kg-qa/koi-structure/literature/102159587d72927d_20261211T115005/input.json`
- Output directory: `/Users/alla/Documents/tree/jev-kg-qa/koi-structure/literature/102159587d72927d_20261211T115005/`
- run_id: `102159587d72927d_20261211T115005`
- query_hash: `102159587d72927d` (question fingerprint only — not the directory name)

## Selected papers (5)
1. REASONING ON GRAPHS: FAITHFUL AND INTER- PRETABLE LARGE LANGUAGE MODEL REASONING
   2024 · Linhao Luo, Yuan-Fang Li, Gholamreza Haffari, Shirui Pan
   https://www.zotero.org/users/19886726/items/GKMQWHB4
2. ChatKBQA: A Generate-then-Retrieve Framework for Knowledge Base Question Answering with Fine-tuned Large Language Models
   2024 · Haoran Luo, Haihong E, Zichen Tang, Shiyao Peng, Yikai Guo, Wentai Zhang, Chenghao Ma, Guanting Dong, Meina Song, Wei Lin, Yifan Zhu, Anh Tuan Luu, Lun-Wei Ku, Andre Martins, Vivek Srikumar
   https://doi.org/10.18653/v1/2024.findings-acl.122
3. GNN-RAG: Graph Neural Retrieval for Efficient Large Language Model Reasoning on Knowledge Graphs
   2025 · Costas Mavromatis, George Karypis, Wanxiang Che, Joyce Nabende, Ekaterina Shutova, Mohammad Taher Pilehvar
   https://doi.org/10.18653/v1/2025.findings-acl.856
4. RPO-RAG: Aligning Small LLMs with Relation-aware Preference Optimization for Knowledge Graph Question Answering
   2026 · Kaehyun Um, KyuHwan Yeom, Haerim Yang, Minyoung Choi, Hyeongjun Yang, Kyong-Ho Lee
   https://arxiv.org/abs/2601.19225
5. Logical Form Generation via Multi-task Learning for Complex Question Answering over Knowledge Bases
   2022 · Xixin Hu, Xuan Wu, Yiheng Shu, Yuzhong Qu, Nicoletta Calzolari, Chu-Ren Huang, Hansaem Kim, James Pustejovsky, Leo Wanner, Key-Sun Choi, Pum-Mo Ryu, Hsin-Hsi Chen, Lucia Donatelli, Heng Ji, Sadao Kurohashi, Patrizia Paggio, Nianwen Xue, Seokhwan Kim, Younggyun Hahm, Zhong He, Tony Kyungil Lee, Enrico Santus, Francis Bond, Seung-Hoon Na
   https://aclanthology.org/2022.coling-1.145/

## Required outputs (write under the output directory)
Follow the skill storage contract exactly:
- `input.json` is already written — read papers + abstracts from it (fetch PDF/HTML text when useful)
- `workers/wXX_findings.json`, `workers/wXX_judgments.json`
- `findings.json`, `similarity.json`
- `related_work.draft.md`, then critic→revise → `related_work.md`, `rw_critique.json`, `report.md`
- In `report.md` / cluster UI: each paper under a cluster must show **TLDR**, **answer to the question**, and **quotes** (from findings)
- `index.json` (machine-readable manifest for the UI; include both `run_id` and `query_hash`)
- Upsert this run into `../index.json` keyed by **`run_id` only** (never replace other history rows that share the same question / query_hash)

Do not invent paper titles. Every selected paper must land in a primary cluster.
Related Work must be continuous survey prose with contrast across groups
(`[1, 2, 3]` vs `[4, 5]`), never one paragraph/heading per cluster.
After the draft Related Work, run the RW Critic (does it answer the research question?)
and revise from the comments (up to 2 rounds) before finalizing `report.md`.
When finished, leave `report.md` ready for the Literature page to poll and render.
