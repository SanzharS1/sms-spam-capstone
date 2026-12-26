# Evaluation protocol, version 1.0

The targets come from Assignment 1 (SC-01 to SC-10). The rules below are fixed before the test part is scored.

## Data and provenance

- Source: UCI SMS Spam Collection, DOI 10.24432/C5CC84, CC BY 4.0. SHA-256 of the file is checked in `ml/data.py`.
- 5,574 messages, 747 spam. Language: English.
- Near-duplicates (character 3-5-gram TF-IDF cosine similarity of 0.90 or more) form one group; one message per group stays. 5,016 messages remain, 526 spam.
- Stratified split 70/15/15 with seed 2026: 3,511 train, 752 validation, 753 test. Row numbers: `poc/results/split_manifest.json`.

## Leakage prevention

1. Duplicates are removed before the split.
2. The vectorizer is fitted inside each cross-validation fold.
3. Hyperparameters and threshold use training data only (out-of-fold scores).
4. The validation part is used to confirm the choice and to calibrate decisions about the design.
5. The test part is scored once, after the model version is tagged (PB-13). A second run is not allowed, even if a target is missed.

## Models and rule of choice

B0 always "ham"; B1 Multinomial Naive Bayes; Logistic Regression; Linear SVM. The candidate with the higher validation F1 at a false-positive rate of 1 % or less is chosen. In a tie Logistic Regression is chosen.

## Experiments

| ID | Question | Data | Measure and threshold | Evidence |
| --- | --- | --- | --- | --- |
| EV-1 | Is a linear model good enough? (PoC) | Validation, 752 messages | F1 >= 0.90 and above B1; FPR <= 1.0 % | `poc/results/poc_results.json` |
| EV-2 | Does the final model reach the targets? | Test, 753 messages, one run | F1 >= 0.90 and above B1; FPR <= 1.0 %; recall >= 0.85; 95 % intervals | test report, tag |
| EV-3 | May Russian get a verdict? | 100 or more consented messages, two labels each | Reported per language with intervals; decision as an ADR | table, agreement value |
| EV-4 | Is the service fast enough? | 200 sequential warm requests, Docker, declared laptop | p95 <= 300 ms | JSON output with hardware |
| EV-5 | Can users finish the task? | 5 adults, 1 spam and 1 normal message | 4 of 5 in 60 s or less | observation sheet |
| EV-6 | Is text stored anywhere? | 20 marker messages | 0 markers in database and logs | AT-08 |

## Uncertainty

Proportions: 95 % Clopper-Pearson interval. F1 difference to B1: paired bootstrap, 2,000 samples. Small samples (EV-3, EV-5) are reported as counts, without claims about all users.
