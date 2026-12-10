# JEV Knowledge Graph QA

This research repository explores multi-hop question answering on Freebase using JEV-style decision models. Given a natural-language question and starting entities, the model chooses which graph edge to follow next or when to stop. After traversal, a separate model call selects an answer from the visited entities.

Experiments on ComplexWebQuestions compare candidate selection, traversal budgets, and stopping criteria. In a comparison on 1,115 development questions with a 15-transition limit, requiring the traversed edges to support a complete answer raised accuracy from 33.18% to 33.99%. The improvement was not statistically significant.

- [Project overview and hypotheses](koi-structure/project.md)
- [Experiment report index](koi-structure/reports/index.json) and [scripts, saved runs, and metrics](koi-structure/reports/assets/)

## Check a saved run

From the repository root, use Python 3 to recompute the answer-selection metrics from a bundled artifact. This check runs offline.

```sh
python3 koi-structure/reports/assets/c-0494a28b/verify.py koi-structure/reports/assets/c-0494a28b/run.json.gz
```
