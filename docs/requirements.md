# Requirements and acceptance tests (SRS, version 1.0-pa2)

## Requirements

| ID | Requirement | Priority | Acceptance criterion | Origin | Components | Tests | Backlog | State |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-F-01 | The user can submit one SMS of 1–1,000 characters. | Must | 1 and 1,000 characters are accepted; empty, spaces-only and 1,001 characters return HTTP 422 with a field and a code. | M1, M7 | UI, C1 | AT-05 | PB-04, PB-06 | Done |
| REQ-F-02 | The system returns a label, spam probability, threshold, model version and preprocessing version. | Must | All fields are present in 100% of valid English requests; the label is “spam” only when the score reaches the threshold. | M2 | C1, C2, C4 | AT-01, AT-02 | PB-03, PB-04 | Done |
| REQ-F-03 | The system shows up to five words that influenced the result most, with their direction. | Must | For 50 of 50 messages, all contributions plus the intercept equal the model score within 1e-6. | M3, SC-08 | C4, C2, UI | AT-03 | PB-03 | Done |
| REQ-F-04 | The interface highlights those words inside the original message. | Must | Every returned span cuts out exactly the original word, including links and numbers. | M3 | C3, UI | AT-04, AT-10 | PB-03, PB-06 | Done |
| REQ-F-05 | The system gives no verdict when the language is not evaluated or fewer than half of the words are known. | Must | 100% of Russian, Kazakh and unknown-word test inputs return “not_evaluated”, no probability and a visible note. | SC-10, changed | C2, C3, UI | AT-07, AT-10 | PB-04, PB-06 | Done |
| REQ-F-06 | The user sees the results of the current session: time, label, probability. | Must | A second session sees 0 records of the first session. | M5 | C5, UI | AT-09 | PB-05, PB-06 | Done |
| REQ-F-07 | The user can mark a result as wrong. | Must | The mark is saved for an own record; a foreign or unknown ID returns HTTP 404. | M5 | C5, UI | AT-09, AT-10 | PB-05, PB-06 | Done |
| REQ-F-08 | The interface is available in English, Russian and Kazakh. | Must | All interface strings exist in three languages; the Kazakh text is approved by a native speaker. | M4 | UI | AT-10 | PB-06, PB-09 | Partly |
| REQ-F-09 | The pipeline removes near-duplicates, splits the data and saves the split. | Must | The three parts share 0 messages; the manifest stores row numbers, seed and SHA-256. | M6 | Pipeline, C3 | AT-12 | PB-01 | Done |
| REQ-F-10 | The pipeline compares B0, B1, Logistic Regression and Linear SVM on the same split. | Must | One command creates a results file with metrics, parameters and environment for all four models. | M6 | Pipeline | AT-12, AT-13 | PB-02, PB-13 | Partly |
| REQ-F-11 | The user can delete the history of the current session. | Must | After deletion the list is empty and the database holds 0 records of the session. | New | C5, UI | AT-16 | PB-08, PB-09 | Planned |
| REQ-F-12 | The user sees simple statistics of own checks. | Should | Counts by label equal the session history. | S2 | C5, UI | AT-19 | PB-21 | Planned |
| REQ-N-01 | Model quality on the frozen English test set. | Must | Spam F1 ≥ 0.90 and above B1; FPR ≤ 1.0%; recall ≥ 0.85. | SC-01–03 | Pipeline, C4 | AT-13 | PB-12, PB-13 | Planned |
| REQ-N-02 | Response time. | Must | p95 ≤ 300 ms over 200 sequential warm requests in Docker on a declared laptop. | SC-04 | C2, C4 | AT-11 | PB-17 | Partly |
| REQ-N-03 | Usability. | Must | At least 4 of 5 participants finish a check alone in ≤ 60 s and explain the result correctly. | SC-09 | UI | AT-14 | PB-20 | Planned |
| REQ-N-04 | Accessibility and mobile use. | Must | The core task works by keyboard only and at 360 px width without sideways scrolling; text contrast ≥ 4.5:1. | M4 | UI | AT-10 | PB-09, PB-10 | Partly |
| REQ-N-05 | Regression protection. | Must | CI runs all automated tests on every pull request; 100% of tests for Must requirements pass before a merge. | M8, SC-05 | CI | CI report | PB-10, PB-11 | Partly |
| REQ-N-06 | Simple start. | Must | `docker compose up` gives a working system in ≤ 10 min on a clean machine. | M8, SC-07 | Deployment | AT-15 | PB-07, PB-25 | Planned |
| REQ-N-07 | Every result can be traced to the software that produced it. | Must | Each stored result has a model version; the service refuses to start if model and code use different preprocessing versions. | M6 | C2, C3, C4 | AT-02 | PB-03, PB-04 | Done |
| REQ-N-08 | Reproducible training. | Must | Retraining from the pinned data and seed gives test F1 within ±0.005. | SC-07 | Pipeline | AT-12, AT-15 | PB-01, PB-25 | Partly |
| REQ-S-01 | Message text is never written to the database, logs or error answers. | Must | 0 of 20 unique marker messages are found. | SC-06 | C1, C2, C5 | AT-06, AT-08 | PB-04, PB-05 | Done |
| REQ-S-02 | Session isolation. | Must | Random 256-bit cookie, HttpOnly and SameSite=Strict; the database keeps only its SHA-256 hash. | M5 | C2, C5 | AT-09 | PB-04, PB-05 | Done |
| REQ-S-03 | Abuse protection. | Must | More than 30 checks per minute from one address return HTTP 429; body size is limited before parsing. | M7 | C2 | AT-17 | PB-08 | Planned |
| REQ-S-04 | Short retention. | Must | Records older than 24 hours are deleted by an hourly job. | New | C5 | AT-16 | PB-08 | Planned |
| REQ-S-05 | Known vulnerabilities. | Must | Dependency scan reports 0 open high or critical findings at each release. | New | CI | AT-18 | PB-18 | Planned |

## Business rules

| ID | Rule | Reason | Check |
| --- | --- | --- | --- |
| BR-01 | The decision threshold is chosen on training data only; validation confirms it and the test set is scored once. | Prevents an over-optimistic result | Protocol, AT-12 |
| BR-02 | A language gets a verdict only after its own evaluation is recorded. | An unknown language otherwise looks like safe “ham” (Section 4.3) | AT-07 |
| BR-03 | The result is advice, not a guarantee; the interface says so for every verdict. | Users may act on a wrong label | AT-10 |
| BR-04 | A “wrong result” mark never changes the model automatically. | Prevents poisoning of the model | Design review |
| BR-05 | If two models have the same F1 at the FPR limit, the one with simpler exact explanations is used. | Rule set in PA1, Section 9 | PoC report |

## Acceptance tests

| ID | Scenario | Input and conditions | Expected result | State |
| --- | --- | --- | --- | --- |
| AT-01 | Check a valid message | “You have won a £1000 cash prize” | HTTP 201 with label, probability, threshold and versions | Passed |
| AT-02 | Label follows the threshold; versions match | Score above and below the threshold; model with another preprocessing version | Label agrees with the score; the service refuses the wrong model | Passed |
| AT-03 | Explanation is faithful | 50 messages | Contributions + intercept = score within 1e-6; at most 5 words, all present in the message | Passed |
| AT-04 | Preprocessing and spans | Link, e-mail, numbers, mixed case | Correct placeholders; each span returns the original word | Passed |
| AT-05 | Input limits (boundary values) | 0, 1, 1,000, 1,001 characters; spaces; missing field | 201 for 1 and 1,000; 422 for the rest | Passed |
| AT-06 | Safe error | 1,001-character text with a marker | 422; the marker is not in the answer | Passed |
| AT-07 | No verdict without evaluation | Russian, Kazakh, English letters with unknown words | “not_evaluated”, probability empty, no explanation | Passed |
| AT-08 | No text is stored | 20 unique marker messages | 0 markers in the database file and logs | Passed |
| AT-09 | Session isolation | Two sessions; flag a foreign ID | Each sees only its own records; 404 for the foreign ID | Passed |
| AT-10 | Core scenario in a browser | Check a spam SMS, flag it, switch to RU, check a Russian SMS, 360 px width | Verdict with highlights; “Reported”; “no verdict” note; no sideways scroll | Passed; keyboard and contrast part in PB-10 |
| AT-11 | Response time | 200 sequential warm requests after 10 warm-up requests | p95 ≤ 300 ms | Rehearsed; official run in PB-17 |
| AT-12 | Split integrity | Saved manifest | No common rows; test part marked as never scored | Passed |
| AT-13 | Final model quality | Frozen test set, one run | Targets of REQ-N-01 with 95% intervals | Planned, Week 5 |
| AT-14 | Usability pilot | 5 adults, one spam and one normal SMS each | ≥ 4 of 5 finish in ≤ 60 s | Planned, Week 7 |
| AT-15 | Clean-machine start and retraining | Laptop without the project; README only | Start ≤ 10 min; F1 difference ≤ 0.005 | Planned, Week 9 |
| AT-16 | Deletion and retention | Delete a session; record aged 25 h | 0 records remain | Planned, Week 6 |
| AT-17 | Rate limit | 31 requests in one minute | The 31st returns 429 | Planned, Week 6 |
| AT-18 | Dependency scan | pip-audit and npm audit | 0 high or critical findings | Planned, Week 7 |
| AT-19 | Statistics | Session with 3 spam, 2 normal, 1 no verdict | Counts 3, 2, 1 | Planned, Week 9 |
