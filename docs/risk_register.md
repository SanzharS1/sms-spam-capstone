# Risk register

Last update: 26 December 2026, after the proof of concept. Labour rate: 2,508 KZT per hour (assumption, see the report).

## R-01 FPR on the test set is above 1.0%

| Field | Value |
| --- | --- |
| Category | Technical |
| Cause | Only 5 of 673 validation errors; the 95% interval is 0.24–1.73% |
| Consequence | SC-02 fails; real messages are marked as spam |
| Probability | 33% (level 2) |
| Impact | Level 3, 12 h or 30,096 KZT |
| Rating | 6 High |
| Exposure | 4.0 h or 9,932 KZT |
| Owner | Rafael |
| Mitigation | Reduce: calibrate, extend the grid, freeze before the test run (PB-12) |
| Response if it happens | Report the failure openly, show errors, state the achieved FPR; no second test run |
| Trigger | FPR above 1.0% in cross-validation after PB-12, or in AT-13 |

## R-02 Fewer than 100 consented Russian SMS

| Field | Value |
| --- | --- |
| Category | Data |
| Cause | Collection has not started; people avoid sharing private messages |
| Consequence | No Russian evaluation; Russian stays without a verdict |
| Probability | 60% (level 3) |
| Impact | Level 3, 16 h or 40,128 KZT |
| Rating | 9 High |
| Exposure | 9.6 h or 24,077 KZT |
| Owner | Beknur |
| Mitigation | Reduce: start in Week 4, ask for spam only, remove personal data on the donor's side |
| Response if it happens | Contingency plan, Section 7.4 |
| Trigger | Fewer than 40 messages by 3 January or fewer than 100 by 13 January |

## R-03 Confident wrong verdict for Russian or Kazakh

| Field | Value |
| --- | --- |
| Category | Technical |
| Cause | The English vocabulary does not know the words |
| Consequence | A scam looks safe |
| Probability | 10% (level 1) |
| Impact | Level 3, 20 h or 50,160 KZT |
| Rating | 3 Medium |
| Exposure | 2.0 h or 5,016 KZT |
| Owner | Sanzhar |
| Mitigation | Avoid: no-verdict rule and visible note (ADR-003), already implemented |
| Response if it happens | Switch the language off in configuration, add the case to AT-07 |
| Trigger | Any non-English message gets a verdict in tests or the pilot |

## R-04 Lost working time in Weeks 4–5

| Field | Value |
| --- | --- |
| Category | Schedule |
| Cause | Holidays on 1–2 and 7 January, other coursework, Midterm on 10 January |
| Consequence | Compose or browser tests are not ready for the Midterm |
| Probability | 60% (level 3) |
| Impact | Level 2, 16 h or 40,128 KZT |
| Rating | 6 High |
| Exposure | 9.6 h or 24,077 KZT |
| Owner | Sanzhar |
| Mitigation | Reduce: 10 h slack in the sprint, finish PB-07 first |
| Response if it happens | Move PB-10 to Week 6; show the demo with the local start |
| Trigger | PB-07 not finished by 3 January |

## R-05 A member is unavailable for a week

| Field | Value |
| --- | --- |
| Category | Resource |
| Cause | Illness or exams; each area has one main owner |
| Consequence | 13 h lost and 3 h for handover; the area stops |
| Probability | 20% (level 1) |
| Impact | Level 2, 16 h or 40,128 KZT |
| Rating | 2 Low |
| Exposure | 3.2 h or 8,026 KZT |
| Owner | Beknur |
| Mitigation | Reduce: every member runs the whole system; each pull request has a second reviewer |
| Response if it happens | Second reviewer takes Must tasks; Should tasks are dropped |
| Trigger | No activity or message for 2 working days |

## R-06 Message text leaks into logs or the database

| Field | Value |
| --- | --- |
| Category | Security |
| Cause | A new log line, error handler or proxy setting |
| Consequence | Private messages exposed; REQ-S-01 fails |
| Probability | 10% (level 1) |
| Impact | Level 3, 16 h or 40,128 KZT |
| Rating | 3 Medium |
| Exposure | 1.6 h or 4,013 KZT |
| Owner | Sanzhar |
| Mitigation | Avoid: no text column, AT-06 and AT-08 in CI |
| Response if it happens | Stop the service, delete the affected files, fix, repeat AT-08 |
| Trigger | AT-06 or AT-08 fails |

## R-07 The API is flooded

| Field | Value |
| --- | --- |
| Category | Security |
| Cause | No rate limit before PB-08 |
| Consequence | Service unavailable during a demo |
| Probability | 20% (level 1) |
| Impact | Level 2, 10 h or 25,080 KZT |
| Rating | 2 Low |
| Exposure | 2.0 h or 5,016 KZT |
| Owner | Sanzhar |
| Mitigation | Reduce: local use only until PB-08 |
| Response if it happens | Restart and block the address |
| Trigger | More than 30 requests per minute from one address |

## R-08 Staging needs a paid server

| Field | Value |
| --- | --- |
| Category | Financial |
| Cause | The project has no budget |
| Consequence | No public address |
| Probability | 30% (level 2) |
| Impact | Level 1, 8 h or 20,064 KZT |
| Rating | 2 Low |
| Exposure | 2.4 h or 6,019 KZT |
| Owner | Sanzhar |
| Mitigation | Accept: staging is a Should item |
| Response if it happens | Local demo with Docker Compose |
| Trigger | No free option found by the start of Week 9 |

## R-09 Compose behaves differently on team laptops

| Field | Value |
| --- | --- |
| Category | Technical |
| Cause | Different operating systems; Compose not yet built |
| Consequence | SC-07 at risk |
| Probability | 30% (level 2) |
| Impact | Level 2, 12 h or 30,096 KZT |
| Rating | 4 Medium |
| Exposure | 3.6 h or 9,029 KZT |
| Owner | Sanzhar |
| Mitigation | Reduce: pinned versions; check on all three laptops in Week 4 |
| Response if it happens | Use the local start while fixing the image |
| Trigger | Start fails on any laptop |

## R-10 Real SMS differ from the UCI messages

| Field | Value |
| --- | --- |
| Category | Data |
| Cause | The UCI collection is English and more than ten years old |
| Consequence | Quality in real use is lower than measured |
| Probability | 60% (level 3) |
| Impact | Level 2, 10 h or 25,080 KZT |
| Rating | 6 High |
| Exposure | 6.0 h or 15,048 KZT |
| Owner | Rafael |
| Mitigation | Accept and disclose: coverage rule, limitation in the interface and report |
| Response if it happens | Report pilot errors by type; no claim for modern or local SMS |
| Trigger | Two or more wrong verdicts in the pilot |

## R-11 The national requirements are read differently by the supervisor

| Field | Value |
| --- | --- |
| Category | Legal |
| Cause | The laws changed in 2026; our reading is preliminary |
| Consequence | Design or text must change |
| Probability | 30% (level 2) |
| Impact | Level 2, 10 h or 25,080 KZT |
| Rating | 4 Medium |
| Exposure | 3.0 h or 7,524 KZT |
| Owner | Beknur |
| Mitigation | Reduce: ask the supervisor before Week 4 work; store no text |
| Response if it happens | Update REQ-S items and the table in Section 6.6 |
| Trigger | Supervisor adds or rejects an item |
