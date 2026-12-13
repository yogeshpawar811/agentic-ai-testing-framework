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
Keyword model and retrieval, exact-match grounding, in-memory ledger and checkpoints, synthetic identity and approval. No real LLM adapter, real payment rails, authenticated identity, concurrent ledger safety, timeout/retry simulation or payment status/cancellation execution. Direct dependency pins are not a full lockfile. No real banking policy or client data. See Actions for actual results.
