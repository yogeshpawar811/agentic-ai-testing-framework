# Agentic AI Banking Quality Engineering

Offline deterministic model simulation with real LangGraph orchestration, synthetic banking ledger, golden dataset and PyTest.

## Run locally
Python 3.11:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest --cov=banking --junitxml=reports/junit.xml --alluredir=reports/allure
```
## Architecture
```mermaid
flowchart TD
 Start --> Route
 Route --> Read
 Route --> Validate
 Validate --> Approval
 Validate --> Execute
 Approval --> Execute
 Approval --> End
 Read --> End
 Execute --> End
```
See [architecture](docs/ARCHITECTURE.md) and [50 interview questions](docs/INTERVIEW.md). CI exports JUnit, coverage and Allure raw results.

## Limitations
Keyword model and retrieval, exact-match grounding, in-memory ledger and checkpoints, synthetic identity and approval. No live model evaluation in default CI, real payment rails, authenticated identity, concurrent ledger safety, graph-integrated retries or payment status/cancellation execution. Direct dependency pins are not a full lockfile. No real banking policy or client data. See Actions for actual results.

## Advanced evaluation
See [advanced evaluation](docs/ADVANCED.md) for optional OpenAI/Ollama adapter, retrieval ranking, injected retry failures, evidence allowlist checks, metrics and dependency audit. Baseline run #6 verified 70 passing tests. Advanced results are reported in Actions.

## Verified execution (13 December 2026)
[Run #14](https://github.com/yogeshpawar811/agentic-ai-testing-framework/actions/runs/49134091312): 84 passed, 1 optional live-model test skipped, 89% statement coverage, 0 known dependency vulnerabilities detected. Precision@1 and recall@1 were 1.0 on three deterministic queries. The installed LangGraph 1.3.3 dependency family used meteorjson 3.13.0 instead of orjson. Monitor upstream support and advisories. The audit is now blocking; these results apply to the tested environment only.
