# ADR-001: Explain results with exact model contributions

- Status: Accepted, 26 December 2026
- Requirements: REQ-F-03, REQ-F-04, REQ-N-02
- Issue: users must see why a message was flagged. The explanation must describe the real decision and fit into 300 ms.

| Criterion | A. Exact contributions of the linear model | B. LIME or SHAP sampling | C. Fixed list of "spam words" |
| --- | --- | --- | --- |
| Faithful to the decision | Yes, the sum equals the score | Approximate | No, separate logic |
| Extra time per request | None, values already computed | Many extra model calls | None |
| Works with other model types | Linear models only | Any model | Any model |
| New dependency | No | Yes | No |

Decision: option A. Contribution = TF-IDF value x coefficient. The API returns the five largest and their position in the text.

Consequences: + measured error 4.4e-15, no extra library. - The model must stay linear; a transformer would need a new ADR. - Placeholders such as `<num>` are technical and need a plain-language label (PB-09).

Compliance: AT-03 and AT-04 run on every pull request.
