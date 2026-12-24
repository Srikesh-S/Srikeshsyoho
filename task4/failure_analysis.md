# Failure analysis

For every incorrect answer, complete one row.

| Question | Expected evidence/page | Retrieved chunks relevant? | Failure type (retrieval/generation) | Root cause | One fix applied | Retest result |
|---|---|---|---|---|---|---|
| | | | | | | |

Guidance:
- Retrieval failure: the needed fact was absent from the top-3 retrieved chunks. Possible fix: improve chunk boundaries, add metadata filtering, rewrite query, or increase retrieval depth then rerank.
- Generation failure: the evidence was present in retrieved chunks but the model answered incorrectly or added unsupported claims. Possible fix: tighten the system prompt, require direct evidence, lower temperature, or shorten the context.
