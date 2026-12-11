# Which models are used to find answers in a graph? How do they differ from our approach? Which three methods rank highest on the evaluation metrics, and what strengths contribute to their performance?

102159587d72927d · 2026-12-11T11:50:05Z · 4 workers · 5 papers · RW critic score 88/100

## Clusters

### Executable logical forms

Generate a symbolic query and execute it on Freebase. Candidate linking occurs before or after parsing.

#### ChatKBQA: A Generate-then-Retrieve Framework for Knowledge Base Question Answering with Fine-tuned Large Language Models

2024 · Haoran Luo, Haihong E, Zichen Tang, Shiyao Peng, Yikai Guo, Wentai Zhang, Chenghao Ma, Guanting Dong, Meina Song, Wei Lin, Yifan Zhu, Anh Tuan Luu · [Primary source](https://aclanthology.org/2024.findings-acl.122.pdf)

**TLDR.** A fine-tuned Llama 2 parser generates a logical form, then SimCSE retrieval grounds it in Freebase.

**Answer to the question.** ChatKBQA uses Llama-2-7B on WebQSP and Llama-2-13B on CWQ. It retrieves entities and relations after generating the logical form, converts the grounded form to SPARQL and uses the query results as answers. It has the highest mean published F1 among the selected methods.

**Evidence.**

> first generating the logical form with fine-tuned LLMs
>
> — Establishes that logical-form generation precedes graph grounding.

#### Logical Form Generation via Multi-task Learning for Complex Question Answering over Knowledge Bases

2022 · Xixin Hu, Xuan Wu, Yiheng Shu, Yuzhong Qu · [Primary source](https://aclanthology.org/2022.coling-1.145.pdf)

**TLDR.** BERT retrieval and a multitask T5-base parser produce an executable Freebase query.

**Answer to the question.** GMT-KBQA retrieves candidates before parsing and trains on entity disambiguation, relation classification and logical-form generation together. It runs candidate SPARQL queries until one returns results. The joint approach ranks second on mean published F1.

**Evidence.**

> they are executed in turn until a non-empty query result is returned
>
> — Explains how the system chooses among executable query candidates.

### Graph paths for answer generation

Retrieve concrete graph paths and use them as evidence for an LLM. Node scoring, relation planning and semantic path matching give different ways of selecting evidence.

#### GNN-RAG: Graph Neural Retrieval for Efficient Large Language Model Reasoning on Knowledge Graphs

2025 · Costas Mavromatis, George Karypis · [Primary source](https://aclanthology.org/2025.findings-acl.856.pdf)

**TLDR.** A GNN scores graph nodes and passes shortest paths to a tuned Llama2-Chat-7B answer generator.

**Answer to the question.** GNN-RAG selects candidates from a question-specific subgraph and retrieves shortest paths from question entities to those candidates. Its +RA variant combines GNN and RoG paths, improving CWQ F1 from 59.4 to 60.4.

**Evidence.**

> the shortest paths connecting the question entities to the candidate answers
>
> — Identifies the paths that become evidence for the answer model.

#### Reasoning on Graphs: Faithful and Interpretable Large Language Model Reasoning

2024 · Linhao Luo, Yuan-Fang Li, Gholamreza Haffari, Shirui Pan · [Primary source](https://arxiv.org/html/2310.01061v2)

**TLDR.** Llama2-Chat-7B plans relation sequences and answers from graph paths that instantiate them.

**Answer to the question.** RoG generates three relation plans and uses constrained breadth-first search to retrieve corresponding paths. Its planning and answer reasoning both improve F1 in the paper’s ablations.

**Evidence.**

> We adopt a constrained breadth-first search to retrieve the reasoning paths
>
> — Identifies the graph search algorithm that executes the generated relation plans.

#### RPO-RAG: Aligning Small LLMs with Relation-aware Preference Optimization for Knowledge Graph Question Answering

2026 · Kaehyun Um, KyuHwan Yeom, Haerim Yang, Minyoung Choi, Hyeongjun Yang, Kyong-Ho Lee · [Primary source](https://arxiv.org/html/2601.19225v1)

**TLDR.** Sentence-BERT retrieves paths and a relation-aware Llama model answers from evidence grouped by candidate.

**Answer to the question.** RPO-RAG uses semantic scoring and dynamic beam search for paths. Relation-level preference training and candidate-centered evidence help the LLM use those paths. The Llama 3.1 8B setting leads published WebQSP F1 among the five methods.

**Evidence.**

> paths are grouped by their end entities
>
> — Explains how the prompt combines evidence for each candidate answer.

## Paper assignments

| Method | Primary cluster |
|---|---|
| ChatKBQA | Executable logical forms |
| GMT-KBQA | Executable logical forms |
| GNN-RAG | Graph paths for answer generation |
| RoG | Graph paths for answer generation |
| RPO-RAG | Graph paths for answer generation |

## Related Work

ChatKBQA and GMT-KBQA answer questions by generating executable logical forms [1, 2]. ChatKBQA fine-tunes Llama 2 to generate a logical form, then retrieves and substitutes knowledge-base entity and relation identifiers before execution. GMT-KBQA retrieves candidate entities and relations before generation and trains T5-base jointly on entity disambiguation, relation classification, and logical-form generation.

GNN-RAG, RoG, and RPO-RAG use graph paths as evidence for answer generation [3–5]. GNN-RAG uses a graph neural network to score candidate answer nodes and extracts shortest paths from question entities to those candidates for a fine-tuned Llama2-Chat-7B. Its +RA variant adds paths retrieved by RoG. RoG uses Llama2-Chat-7B to predict relation sequences, retrieves graph paths that follow those sequences, and generates answers from the retrieved evidence. RPO-RAG uses question–path similarity to sample training evidence, retrieves paths with Sentence-BERT and dynamic beam search, applies relation-aware preference optimization, and groups retrieved paths by candidate answer in the reasoner's prompt.

The project materials leave our approach's graph search, answer representation, and training unspecified, so a direct comparison remains open. If our system executes logical forms, the comparison with [1] and [2] turns on when it grounds entities and relations and whether it supervises grounding jointly with parsing. If it generates answers from graph evidence, the comparison with [3–5] turns on what selects that evidence, whether it groups paths by candidate answer, and whether training supervises node scores, relation sequences, or path preferences. If it returns graph nodes directly, compare the node ranking with GNN-RAG's candidate scorer and evaluate the effect of the downstream generation step separately.

Using the unweighted mean of published WebQSP and CWQ answer F1 percentages, the descriptive cross-paper ranking is ChatKBQA without gold entity links (79.8 and 77.8, mean 78.8), GMT-KBQA with T5-base (76.6 and 77.0, mean 76.8), RPO-RAG with Llama 3.1 8B (81.3 and 64.5, mean 72.9), GNN-RAG+RA (73.5 and 60.4, mean 67.0), and RoG (70.8 and 56.2, mean 63.5). RPO-RAG leads on WebQSP, while ChatKBQA leads on CWQ. The papers use different supervision, entity-linking assumptions, backbones, and scoring protocols. ChatKBQA, for example, uses Llama-2-7B on WebQSP and Llama-2-13B on CWQ. [1–5]

GNN-RAG's answer Hit credits an exact match to any gold answer in the generated response. Table 1 reports 90.7% and 68.7% for GNN-RAG+RA on WebQSP and CWQ, respectively. Its H@1 checks the first predicted answer, and Table 4 reports 80.6% and 61.7% for the base iterative GNN. Retrieval Hit@k checks whether any gold answer appears among the top k retrieved nodes before generation. GNN-RAG's Table 1 also reproduces RoG's 85.7% and 62.6% under Hit, while RoG's original Table 1 labels those same values Hits@1. RPO-RAG reports answer Hit of 89.9% and 72.3% for its Llama 3.1 8B configuration, crediting a correct answer anywhere in the prediction. The evaluation table uses the labels from each method’s own paper. [3–5]

Within-paper ablations identify which components helped under each study's evaluation. In ChatKBQA's Llama-2-7B ablation, removing post-generation entity retrieval cost about 15 F1 points on average across beam sizes, showing the contribution of grounding generated entities. Removing both auxiliary tasks from GMT-KBQA reduced WebQSP F1 from 76.6 to 74.7 and CWQ F1 from 77.0 to 74.0, supporting joint training for disambiguation and relation classification. Adding RoG paths to base GNN-RAG raised F1 from 71.3 to 73.5 on WebQSP and from 59.4 to 60.4 on CWQ. Removing RoG’s relation planning reduced F1 from 70.81 to 49.69 on WebQSP and from 56.17 to 33.76 on CWQ. In RPO-RAG's Llama2-7B ablation, removing relation-aware optimization reduced WebQSP and CWQ F1 from 77.8 and 59.2 to 66.5 and 54.2. Replacing the answer-centered prompt with flat paths reduced them to 65.7 and 47.5. These RPO-RAG ablations use a different backbone from the ranked Llama 3.1 8B configuration. [1–5]

[1] [ChatKBQA](https://aclanthology.org/2024.findings-acl.122.pdf)  
[2] [GMT-KBQA](https://aclanthology.org/2022.coling-1.145.pdf)  
[3] [GNN-RAG](https://aclanthology.org/2025.findings-acl.856.pdf)  
[4] [Reasoning on Graphs](https://arxiv.org/html/2310.01061v2)  
[5] [RPO-RAG](https://arxiv.org/html/2601.19225v1)

### Published evaluation results

Percentages from the five selected papers. The F1 rank uses the unweighted arithmetic mean of WebQSP and CWQ answer F1, with one row per method. For this comparison GNN-RAG uses the +RA variant, which has published F1 on both datasets. ChatKBQA uses the runs without gold entity links. Each paper uses its own test protocol, training data and model configuration.

| F1 rank | Method and reported configuration | WebQSP F1 | CWQ F1 | Mean F1 | WebQSP / CWQ Hits@1 | WebQSP / CWQ Hit | WebQSP / CWQ Acc. |
|---:|---|---:|---:|---:|---|---|---|
| 1 | ChatKBQA, Llama-2-7B / 13B | 79.8 | 77.8 | **78.8** | 83.2 / 82.7 | — | 73.8 / 73.3 |
| 2 | GMT-KBQA, T5-base | 76.6 | 77.0 | **76.8** | — | — | 73.1 / 72.2 |
| 3 | RPO-RAG, Llama 3.1 8B | 81.3 | 64.5 | **72.9** | — | 89.9 / 72.3 | — |
| 4 | GNN-RAG+RA, Llama2-Chat-7B | 73.5 | 60.4 | 67.0 | — | 90.7 / 68.7 | — |
| 5 | RoG, Llama2-Chat-7B | 70.8 | 56.2 | 63.5 | 85.7 / 62.6 | — | — |

Sources: [ChatKBQA Table 1](https://aclanthology.org/2024.findings-acl.122.pdf#page=6), [GMT-KBQA Table 1](https://aclanthology.org/2022.coling-1.145.pdf#page=6), [RPO-RAG Table 1](https://arxiv.org/html/2601.19225v1#S3.T1), [GNN-RAG Table 1](https://aclanthology.org/2025.findings-acl.856.pdf#page=7), [RoG Table 1](https://arxiv.org/html/2310.01061v2#S5.T1).

WebQSP F1 ranks **RPO-RAG → ChatKBQA → GMT-KBQA**. CWQ F1 ranks **ChatKBQA → GMT-KBQA → RPO-RAG**. This is a descriptive cross-paper ranking. Differences in supervision, entity linking, answer format, model size and scoring code limit what can be inferred about performance under a common evaluation. ChatKBQA's gold-linking variant reaches 83.5/81.3 F1, which illustrates how the linking assumption can change the ranking. Its main configurations also use a larger backbone on CWQ. [ChatKBQA §5.1–5.2](https://aclanthology.org/2024.findings-acl.122.pdf#page=6)

Among the primary rows with answer Hit, GNN-RAG+RA leads on WebQSP (90.7) and RPO-RAG 8B leads on CWQ (72.3). ChatKBQA has the higher published Acc. value on both datasets among the two rows that report it. Only two primary rows report each of Hit, Hits@1 and Acc. Hit credits any correct answer in the generated set. Hits@1 credits a correct top-ranked answer. Among the reported rows with Hits@1, RoG leads on WebQSP and ChatKBQA on CWQ. GNN-RAG additionally reports 80.6/61.7 Hits@1 for its base retriever configuration in Table 4. Its long-context +RA+Route variant reaches 91.0/73.3 **Hit**, under a different configuration with no paired F1 reported. Acc. is reported here as labeled in each source, and ChatKBQA explicitly defines it as exact match of the answer set. [RPO-RAG §4.1](https://arxiv.org/html/2601.19225v1#S4.SS1), [GNN-RAG Tables 1 and 4](https://aclanthology.org/2025.findings-acl.856.pdf#page=7), [RoG §5.1](https://arxiv.org/html/2310.01061v2#S5.SS1)

| Leading method by mean F1 | Strength supported by its own experiments |
|---|---|
| ChatKBQA | Fine-tuning gives the parser a useful query structure. Retrieving entity and relation IDs after generation grounds that structure. Removing entity retrieval cost about 15 F1 points on average over beam sizes in the reported ablation. [§5.3 and Fig. 4](https://aclanthology.org/2024.findings-acl.122.pdf#page=7) |
| GMT-KBQA | Jointly learning entity disambiguation, relation classification and logical-form generation helps the model use noisy retrieval candidates. Removing both auxiliary tasks lowered CWQ F1 from 77.0 to 74.0 and WebQSP F1 from 76.6 to 74.7. [Tables 3–4](https://aclanthology.org/2022.coling-1.145.pdf#page=7) |
| RPO-RAG | Relation-aware training and grouping paths by candidate answer both help. With Llama2-7B, dropping relation-aware optimization lowered WebQSP/CWQ F1 from 77.8/59.2 to 66.5/54.2. Feeding flat paths lowered it to 65.7/47.5. These drops come from the 7B ablation and the ranked row uses 8B. [Table 4](https://arxiv.org/html/2601.19225v1#S4.T4) |

In the three-way path-based comparison reproduced in RPO-RAG Table 1, the strongest listed configuration per family ranks **RPO-RAG 8B → GNN-RAG 7B → RoG 7B** by F1 on both benchmarks. At 7B only, GNN-RAG narrowly leads RPO-RAG on CWQ F1 (59.4 versus 59.2), and RPO-RAG leads on WebQSP F1 (77.8 versus 71.3). The table reproduces RoG's original Hits@1 scores under Hit, so those values do not establish a like-for-like Hit comparison. [RPO-RAG Table 1](https://arxiv.org/html/2601.19225v1#S3.T1), [RoG Table 1](https://arxiv.org/html/2310.01061v2#S5.T1)

## Similarity evidence

- ChatKBQA / GMT-KBQA. 2 similarity votes, 0 dissimilarity votes, mean confidence 0.99.

- ChatKBQA / RoG. 2 similarity votes, 0 dissimilarity votes, mean confidence 0.92.

- GNN-RAG / RPO-RAG. 2 similarity votes, 0 dissimilarity votes, mean confidence 0.98.

- GNN-RAG / RoG. 2 similarity votes, 0 dissimilarity votes, mean confidence 0.99.

- GMT-KBQA / RPO-RAG. 1 similarity votes, 0 dissimilarity votes, mean confidence 0.89.

- RPO-RAG / RoG. 2 similarity votes, 0 dissimilarity votes, mean confidence 0.99.

Mean confidence uses numeric votes. One worker supplied qualitative confidence for four votes, which remain in the vote counts and worker record.

The primary assignments use the final answer mechanism. Workers also found overlaps across groups, including generation before graph lookup in ChatKBQA and RoG, and relation scoring in GMT-KBQA and RPO-RAG.

## RW critique

88/100. The revised survey explains the five selected methods in continuous prose and correctly identifies ChatKBQA, GMT-KBQA, and RPO-RAG as the leaders by unweighted mean answer F1 across WebQSP and CWQ. It supports their strengths with within-paper ablations, identifies the evaluated configurations, and distinguishes answer Hit, Hits@1, and retrieval Hit@k. Both supplied glossary paths were checked and no glossary entries apply. The direct comparison with the project’s approach remains unanswered.
