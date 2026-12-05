<div align="center">

<img src="assets/portfolio/repo-card.svg" width="520" alt="safe-to-send-05-presend-qa bespoke project visual">

**SAFE TO SEND · GOVERNED AI ENGINEERING SERIES · SAFE TO SEND 05 PRESEND QA**

[GitHub Profile](https://github.com/sghatge) · [Portfolio](https://sghatge.github.io/adobe-campaign-v8-governance/)

</div>

---

# safe-to-send-05 · Pre-Send QA

![Safe to Send, Episode 05](docs/episode.png)

**Safe to Send · Episode 05** — a 28-day learn-in-public series on governing AI in CRM operations.

> Four defects a tired team ships at 23:00, and the nine checks that catch them first.

## The real-world scenario

Four markets, four classic mistakes. Slovenia goes out with no unsubscribe link. Austria has no proof sign-off. Greece shows prices in English format and sends at 23:30. Hungary forgot the marketing-consent filter. In real operations, a customer, a complaint or a regulator usually finds these first.

## Run the deterministic CLI

```bash
python presend_qa.py examples/deliveries.json
```

## Run the interactive Streamlit showcase

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app supports:
- Synthetic multi-market assessment pack.
- Single-scenario inspection.
- Custom synthetic test scenario.
- PASS/BLOCK and warning classification.
- Downloadable JSON and CSV assessment evidence.

## Deploy the public demo

See [Streamlit Community Cloud deployment and verification steps](docs/streamlit-deployment.md). Deployment requires the repository owner to authorize the app in their Streamlit account.

## Real example output

```
HR  BF-HR-01   PASS  all 9 checks passed
SI  BF-SI-01   BLOCK no unsubscribe link
AT  BF-AT-01   BLOCK no proof sign-off
GR  BF-GR-01   BLOCK English price format in a local-format market; 23:30 local is outside 08:00-21:00
HU  BF-HU-01   BLOCK no marketing-consent filter; subject 67 chars (over 50: warning)
```

Exit code is 1 when anything blocks, so it drops into CI or a scheduled job.

## The nine checks

| Check | Level | Why it matters |
|---|---|---|
| Unsubscribe link | error | Legal requirement for marketing email |
| Market legal footer | error | Company and legal details per market |
| Price and currency locale | error | "€1,299.00" reads wrong in most EU markets |
| Marketing-consent filter | error | The audience must exclude non-opted-in recipients |
| Proof sign-off | error | A named person approved the final proof |
| Local quiet hours | error | No 23:30 sends in the recipient's time zone |
| Marketing typology | error | Business rules (pressure, fatigue) are applied |
| Seed list | error | You can see what actually landed |
| Subject 50 characters or less | warning | Long subjects truncate on mobile |

Adapt `MARKET_RULES` for your own send windows and formats.

## Architecture and governance

- [Architecture and decision semantics](docs/architecture.md)
- [Runtime applicability and performance plan](docs/runtime-decision-and-performance-plan.md)
- [Leadership brief and proposed pilot gates](docs/leadership-brief.md)
- [LinkedIn launch draft](docs/linkedin-launch-post.md)

The Streamlit UI is a presentation layer over the existing deterministic rules engine. A PASS means only that configured blocking checks passed. **It is not send authorization.** Human review, approved SOPs, local-market controls and authorized change governance remain mandatory.

## Automated regression tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the regression suite, dependency smoke test and Python compilation on pushes and pull requests to `main`.

## Where this fits

The same checks run inside [ACC Agent Gate](https://github.com/sghatge/acc-agent-gate) before any agent-initiated send.

Independent project, not affiliated with Adobe. Synthetic data only. MIT · [Sangram Ghatge](https://www.linkedin.com/in/sangram-g-2369705b) · #SafeToSend

---

## Portfolio integration & safe use

This repository is part of the **Safe to Send** 28-episode engineering series on governed AI for CRM and marketing operations.

- [Series index and episode map](https://github.com/sghatge/safe-to-send-21-series-map)
- [Complete portfolio](https://github.com/sghatge/sghatge)
- [OPSFORGE Build Lab](https://sghatge.streamlit.app/) — portfolio overview; this repository remains independently usable without the Build Lab.

**Safe-use boundary:** use the supplied examples and synthetic data for evaluation. Review the implementation, dependencies and tests before adapting it. Do not connect it to a production CRM, customer dataset or activation endpoint without a separate security, privacy and change-control review. No production integration or deployment is implied by this repository.
