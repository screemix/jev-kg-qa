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
