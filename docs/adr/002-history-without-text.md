# ADR-002: Store history without message text and without accounts

- Status: Accepted, 26 December 2026
- Requirements: REQ-F-06, REQ-F-07, REQ-S-01, REQ-S-02, REQ-S-04, REQ-F-11
- Issue: users want to see earlier checks and report wrong results, but an SMS may contain names, codes and card data.

| Criterion | A. Metadata with a hashed session ID | B. Account and encrypted text | C. Browser storage only |
| --- | --- | --- | --- |
| Damage if the database leaks | Labels and times only | Text readable if the key leaks | None |
| User can report a wrong result to the team | Yes, as metadata | Yes, with text | No |
| Effort until Week 6 | Small | Large: login, reset, key handling | Small |
| History on another device | No | Yes | No |

Decision: option A. A random 256-bit cookie identifies the session; the database keeps only its SHA-256 hash and no text.

Consequences: + a database leak does not reveal messages. - A reported error cannot be used for training, because the text is missing. - History ends after 24 hours or when cookies are cleared.

Compliance: AT-06, AT-08 and AT-09 run on every pull request.
