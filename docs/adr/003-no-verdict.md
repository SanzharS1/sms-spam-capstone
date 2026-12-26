# ADR-003: Give no verdict when the model was not evaluated

- Status: Accepted, 26 December 2026
- Requirements: REQ-F-05, BR-02
- Issue: the interface supports Russian and Kazakh, but the model learned from English messages. In the PoC, 16 of 18 synthetic Russian and Kazakh messages had no known word and all 16 were labelled "ham" with the same probability of 1.3 %.

| Criterion | A. No verdict | B. Result with a warning | C. Machine translation, then classify |
| --- | --- | --- | --- |
| A scam can look safe | No | Yes, the word "normal" is still shown | Possible, after translation errors |
| Privacy | Text stays on the server | Text stays on the server | Text goes to a third party or a large local model |
| Effort | Small | Small | Large, needs its own evaluation |
| Useful answer for Russian or Kazakh | No | Misleading | Unknown quality |

Decision: option A. The service returns `not_evaluated` when the detected language is not on the evaluated list or fewer than 50 % of the words are known.

Consequences: + no false feeling of safety. - Russian and Kazakh users get no classification until an evaluation is recorded. - 6 of 752 English validation messages (0.8 %, none of them spam) also get no verdict.

Compliance: AT-07 and AT-10. A language is added only by a new ADR with evaluation results.
