# AI use log, Assignment 2

| Part | How the tool was used |
| --- | --- |
| Requirements, backlog, estimates, risks | Drafted from the Assignment 1 report and the team's answers |
| Report text | Drafted and formatted |

The Russian and Kazakh messages in `poc/synthetic_ru_kk.json` are invented by the tool and marked as synthetic.
They are not used as evidence of quality for these languages.

## Checks by the team

Each member adds a line here after running the project.

| Member | Date | Commands run | Result |
| --- | --- | --- | --- |
| Sanzhar Sabyrov | 26 Dec 2026 | python -m ml.poc; python -m pytest; web interface | All criteria true, F1 0.950; 31 passed, 1 skipped; interface works |
| Beknur Serikkali | 26 Dec 2026 | web interface (on Sanzhar's laptop) | Spam verdict and no-verdict message work in the interface |
| Rafael Shaekhov | 26 Dec 2026 | python -m ml.poc; python -m pytest (on Sanzhar's laptop) | All criteria true, F1 0.950; 31 passed, 1 skipped |
