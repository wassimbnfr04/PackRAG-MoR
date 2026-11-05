# Retrieval results on the frozen benchmark

The retriever ran on all 80 questions using the French Labour Code pack. This article-level calculation uses the 73 supported or partial questions with frozen source labels. It excludes seven unsupported items. Recall is the mean fraction of required articles represented per question. The all-required column counts whole questions where every labeled article is represented.

| Retrieval stage | Article recall | All required articles |
| --- | ---: | ---: |
| Top 1 | 65.53% | 42/73 |
| Top 4 | 85.62% | 59/73 |
| Top 6 | 87.90% | 61/73 |
| Top 16 | 91.10% | 64/73 |
| Final matched prompt | 87.90% | 61/73 |

| Question | Missing article and rank in the candidate pool |
| --- | --- |
| DEV-002-fr | 6 at rank 12 |
| DEV-004-fr | 11 at rank 11 |
| DEV-008-fr | 16 absent from top 16 |
| DEV-014-fr | 24 absent from top 16 |
| DEV-050-fr | 62 absent from top 16 |
| DEV-055-fr | 231 and 232 absent from top 16 |
| GPU-NEW-01-fr | 52 absent from top 16 |
| GPU-NEW-03-fr | 62 absent from top 16 |
| GPU-NEW-06-fr | 278 at rank 13 |
| GPU-NEW-10-fr | 52 absent from top 16 |
| GPU-NEW-13-en | 13 absent from top 16 |
| GPU-NEW-17-en | 350 absent from top 16 |

For nine questions, widening the prompt within the captured pool cannot recover all required articles. For the other three, the pool contains the missing article below rank ten. The benchmark has matched evidence in every arm so these deficits are shared. Article representation is separate from whether the supplied spans cover every required clause and whether the model uses those clauses correctly.
