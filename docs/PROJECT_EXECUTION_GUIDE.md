# FinEdge — Project Creation and Execution Guide

**Document type:** Living development playbook
**Version:** 1.3
**Baseline date:** 2 December 2026
**Current milestone:** Phase 0 documentation review; Phase 1 is the next implementation phase. Existing analytics data and tool code are present, but tests and agent execution are not yet verified.

> This guide records commands, files, run steps, tests, and observed outcomes. Proposed commands are not evidence that they have been run. Update this guide at each meaningful milestone.

## 1. Project overview

FinEdge investigates a decline in personal-loan application conversion, analyses journey friction, recommends page-content improvements, generates alternatives, checks them against compliance rules, evaluates the result, and routes approved changes to a controlled CMS adapter.

The Python AI service and ASP.NET Core/.NET enterprise service are separate codebases and Git repositories. They communicate over HTTP APIs. The first implementation uses synthetic JSON fixtures and a mock CMS. Sitecore, real analytics, and real compliance repositories are later adapters.

## 2. Business scenario and calculations

The synthetic data compares September and October 2026:

| Metric | September | October |
|---|---:|---:|
| Sessions | 12,000 | 13,500 |
| Application starts | 3,600 | 3,150 |
| Completed applications | 1,440 | 1,125 |
| Session-to-completion conversion | 12.00% | 8.33% |
| Mobile average page load | 2.1 sec | 4.8 sec |
| Mobile form error rate | 8.0% | 19.0% |
| Desktop average page load | 1.6 sec | 1.7 sec |
| Desktop form error rate | 5.0% | 5.5% |

Definitions:

- Session-to-completion conversion = `applications_completed / sessions * 100`.
- Start-to-completion rate = `applications_completed / application_starts * 100`.

The signals suggest that mobile deserves deeper investigation; they do not prove causation.

## 3. Local development environment

The recovered guide records the following as completed in the learner environment:

- Python 3.14.6 verified.
- Virtual environment created and activated.
- VS Code selected the project virtual environment.
- Initial dependencies installed and imports verified.
- `.env` created and ignored by Git.
- `.gitignore` excludes `.env` and `.venv/`.
- Git repository initialised with commit `336823d` on branch `master`.

These are historical reported outcomes. Re-run relevant commands if the environment has changed.

### 3.1 Open the Python project

```powershell
cd D:\SAM_WORK\SAM_WS_Win\ai\FinEdge.AI
```

### 3.2 Verify Python and activate the virtual environment

```powershell
python --version
python -c "import sys; print(sys.executable)"
.\.venv\Scripts\Activate.ps1
python --version
```

Expected interpreter path is under `FinEdge.AI\.venv\Scripts\python.exe`. In VS Code, use `Ctrl+Shift+P` → `Python: Select Interpreter` and select the same interpreter.

### 3.3 Dependencies

Current `requirements.txt` content supplied in the project:

```text
openai-agents
fastapi
uvicorn[standard]
python-dotenv
pydantic
httpx
pytest
```

Install or refresh dependencies using the project interpreter:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The recovered guide recorded this import check as successful:

```powershell
python -c "import agents, fastapi, dotenv, pydantic, httpx, pytest; print('All dependencies installed successfully')"
```

This confirms package imports only; it does not prove API connectivity or a live agent run.

### 3.4 Environment configuration

Keep the OpenAI API key in `.env` or a secret manager. Never paste the secret into chat, Markdown, source code, shell commands saved in history, or Git.

Suggested `.env` shape:

```dotenv
OPENAI_API_KEY=replace_with_your_secret_key
OPENAI_MODEL=replace_with_a_model_id_enabled_for_your_api_project
```

Verify the configured model against the current API project before a live call. ChatGPT subscription access and API billing are separate.

### 3.5 Git and repository safety

Expected `.gitignore` entries:

```gitignore
.venv/
.env
__pycache__/
.pytest_cache/
*.pyc
```

Verify:

```powershell
git status --short --ignored
git check-ignore -v .env .venv
```

Before public publication, confirm `.env` is not tracked and has not appeared in prior commits. If a secret entered history, rotate it and clean history before publishing.

## 4. Engineering method for FinEdge

FinEdge uses pragmatic Clean Architecture and TDD, starting with the Analytics Investigator. The purpose is to make business logic testable and technology boundaries replaceable—not to build a large architecture framework. See `ARCHITECTURE_AND_DECISIONS.md` (D-011 for Python, D-012 for TDD across both services, and D-013 for .NET).

### 4.1 Proposed Clean Architecture for the Python service

```mermaid
flowchart TB
    subgraph outer[Presentation and infrastructure adapters]
        API[FastAPI routes - later]
        AGENT[OpenAI Agents SDK tool and agent adapter]
        JSON[JSON file repository adapter]
        MCP[MCP server adapter - later]
        NET[HTTP adapter to .NET service - later]
    end
    subgraph application[Application]
        UC[Get analytics / investigate conversion use case]
        PORT[Analytics repository port]
        PUB[Approved publishing use case - later]
        PUBPORT[Publishing gateway port - later]
    end
    subgraph domain[Domain]
        CALC[Pure conversion calculations and analytics rules]
        TYPES[Small domain types if useful]
    end
    API --> UC
    AGENT --> UC
    UC --> CALC
    UC --> TYPES
    UC --> PORT
    JSON -. implements .-> PORT
    MCP -. inbound adapter .-> UC
    PUB --> PUBPORT
    NET -. implements publishing gateway .-> PUBPORT
```

**Dependency direction:** presentation and infrastructure depend inward; application depends on domain; domain does not import frameworks or external systems.

For Phase 1, apply only these boundaries:

| Area | Phase 1 responsibility |
|---|---|
| `domain` | Pure calculations and core analytics rules |
| `application` | One analytics use case plus the small repository port it requires |
| `infrastructure` | JSON repository adapter and OpenAI tool adapter |
| `agents` | Analytics Investigator definition/composition using the Agents SDK |
| `presentation` | Deferred; no need to create FastAPI routes in Phase 1 |

The precise filenames can be finalised after reviewing the current code. A reasonable initial structure is:

```text
app/
├── domain/
│   └── analytics.py
├── application/
│   ├── ports.py
│   └── analytics_use_case.py
├── infrastructure/
│   ├── json_analytics_repository.py
│   └── openai_analytics_tool.py
└── agents/
    └── analytics_investigator.py

tests/
├── unit/
│   ├── domain/
│   │   └── test_analytics.py
│   ├── application/
│   │   └── test_analytics_use_case.py
│   └── infrastructure/
│       └── test_openai_analytics_tool.py
├── integration/
│   └── infrastructure/
│       └── test_json_analytics_repository.py
└── agent_evaluations/
    └── analytics_investigator_eval.py
```

**TDD does not require a different production-code structure.** Clean Architecture determines the responsibilities and dependency boundaries in `app/`; TDD determines the order in which behaviour is specified, implemented, and refactored. The test tree above mirrors the relevant source boundaries and keeps agent evaluations separate from the default deterministic test run. The evaluation filename intentionally does not follow pytest's default `test_*.py` naming pattern; it can be invoked explicitly when needed. These filenames are a practical starting point, not a mandate to create all files immediately. Add a `conftest.py` or shared fixture module only when multiple tests genuinely need the same setup.

Create only the modules and tests needed for the current step. Do not add generic repositories, factories, service locators, plugin registries, or extra layers without a concrete requirement. The small repository port is justified if it lets the use case run against both a fake test source and the JSON adapter.

### 4.2 Proposed Clean Architecture for the .NET service (implemented in the .NET phase)

The .NET codebase is separate from the Python repository. D-013 establishes the architecture decision now; implementation is deferred until the .NET integration phase. The service will apply the same inward dependency principle while modelling its own business responsibilities.

```mermaid
flowchart TB
    subgraph outer[Presentation and infrastructure adapters]
        API[ASP.NET Core controllers / endpoints]
        PY[HTTP client for Python AI service]
        CMS[Mock CMS adapter - later Sitecore]
        DB[Persistence adapter - only if needed]
    end
    subgraph app[Application]
        UC[Approve / reject / publish use cases]
        PORT[CMS and Python-service ports]
    end
    subgraph domain[Domain]
        RULES[Approval, authorisation, and publication rules]
    end
    API --> UC
    UC --> RULES
    UC --> PORT
    CMS -. implements .-> PORT
    PY -. implements .-> PORT
    DB -. implements .-> PORT
```

Practical boundaries:

- **Domain:** approval and publication invariants; no ASP.NET Core, CMS, or persistence dependencies.
- **Application:** approval/rejection and publish-approved-content use cases; define only the required ports.
- **Infrastructure:** mock CMS, later Sitecore adapter, optional persistence, and the HTTP client for the Python service.
- **Presentation:** ASP.NET Core endpoints, request validation, authentication/authorization integration, and dependency composition.

Do not create a separate project for every layer automatically. Use folders or projects according to the actual size and dependency requirements. Keep approval and publishing rules deterministic and testable. The .NET service must independently verify approval and authorisation before a CMS write. It must not trust agent-generated text or a Python response as the approval authority.

When .NET implementation starts, use D-012 TDD: add tests for domain/application behaviour before implementing it, then integration tests for CMS and HTTP adapters. The exact test framework will be selected when the .NET repository and target SDK are inspected.

### 4.3 TDD: Red → Green → Refactor

```mermaid
flowchart LR
    A[Write a focused test] --> B[Run test]
    B --> C{Result?}
    C -->|RED - expected failure| D[Implement the smallest change]
    D --> E[Run targeted test]
    E --> F{Pass?}
    F -->|No| D
    F -->|GREEN| G[Refactor for clarity]
    G --> H[Run targeted and relevant full tests]
    H --> I{All pass?}
    I -->|No| G
    I -->|Yes| J[Record evidence and commit]
```

Use the cycle as follows:

1. Write one focused test for one behaviour or business rule.
2. Run it and confirm it fails for the expected reason (RED).
3. Write the smallest implementation that satisfies the test.
4. Run the targeted test and confirm it passes (GREEN).
5. Refactor for clear names, simple responsibilities, and useful boundaries. Do not change behaviour during refactoring.
6. Run the targeted test and all relevant tests again.
7. Record the command and actual result; commit a small coherent change.

**For existing code:** first add characterization tests for known correct behaviour before moving or refactoring it. A characterization test may pass immediately; it protects current behaviour. For new requirements or defects, write the expected test first and observe RED.

TDD does not mean writing a test for every trivial line or chasing a coverage percentage. Focus on business rules, edge cases, and risky boundaries.

### 4.4 Test layers

| Test layer | What it verifies | External dependencies |
|---|---|---|
| Domain unit tests | Calculations and business rules | None |
| Application unit tests | Use-case behaviour and filter orchestration | Small fake repository |
| Infrastructure integration tests | JSON parsing, file path, malformed/missing data | Temporary files or test fixtures |
| Agent/tool adapter tests | Arguments and structured result mapping | No live model call by default |
| Agent evaluations | Evidence use, fact/hypothesis separation, schema and instruction adherence | Controlled model call or recorded fixtures |
| HTTP/MCP contract tests | API/protocol behaviour | Introduced in later phases |
| .NET domain unit tests | Approval and publication invariants | None |
| .NET application unit tests | Approval/publish use-case behaviour | Fake CMS and Python-service ports |
| .NET infrastructure/API tests | CMS adapter and Python HTTP contract behaviour | Mock CMS/test host |

Live LLM calls are not part of the normal unit-test suite. Model wording can vary; evaluate evidence, required fields, and safety conditions rather than exact prose.

For Phase 1, use the test locations as follows:

- `tests/unit/domain/test_analytics.py`: pure conversion calculations and analytics rules; no file, network, or model access.
- `tests/unit/application/test_analytics_use_case.py`: use-case behaviour with a small fake repository.
- `tests/unit/infrastructure/test_openai_analytics_tool.py`: tool argument/result mapping without a live model call.
- `tests/integration/infrastructure/test_json_analytics_repository.py`: JSON parsing, schema validation, missing/malformed files, and temporary-file behaviour.
- `tests/agent_evaluations/analytics_investigator_eval.py`: scenario-based evaluation of the agent; run explicitly when model access and evaluation cost are intended.

Run the normal deterministic suite with `python -m pytest tests/unit tests/integration -q`. Run the agent evaluation separately with `python -m pytest tests/agent_evaluations/analytics_investigator_eval.py -q`. The first command does not collect the deliberately separately named agent-evaluation module. Some evaluations can use recorded fixtures; live model evaluations must be explicitly selected because they require API access and may incur cost.

For the .NET service, TDD applies in the same way, but its concrete test-project and folder layout will be selected after inspecting the existing .NET solution and target SDK. Do not mechanically copy the Python test tree or create one .NET project per architectural layer by default.

## 5. Phase 1 — Analytics Investigator vertical slice

### 5.1 Confirm current files and imports

The structure shared during project recovery was:

```text
app/
├── agents/__init__.py
├── models/
├── tools/
│   ├── __init__.py
│   └── analytics.tools.py
└── __init__.py
data/analytics.json
tests/
```

First inspect the real local state and references before changing anything:

```powershell
Get-ChildItem -Recurse app, tests, data
Get-ChildItem -Recurse app -File | Select-String -Pattern 'analytics\.tools|load_analytics_metrics|get_analytics_metrics'
```

Do not assume the shared snapshot is still identical to the local project.

### 5.2 Make the module importable (mechanical change)

The supplied source filename `analytics.tools.py` is unconventional for a normal Python import. If the reference search shows no dependency that would be broken, rename it to `analytics_tools.py` and update imports.

```powershell
Rename-Item app\tools\analytics.tools.py analytics_tools.py
```

The rename itself must not change function behaviour. If references exist, update them in the same change and verify imports.

### 5.3 Add characterization tests first

Before restructuring logic, create tests for the known valid fixture and current correct behaviour. Begin with the values that are already known from `analytics.json`:

| Metric | September | October |
|---|---:|---:|
| Sessions | 12,000 | 13,500 |
| Application starts | 3,600 | 3,150 |
| Completed applications | 1,440 | 1,125 |
| Session-to-completion conversion | 12.00% | 8.33% |
| Start-to-completion rate | 40.00% | 35.71% |
| Mobile start-to-completion | 35.00% | 25.00% |
| Desktop start-to-completion | 50.00% | 50.00% |

Run the targeted tests. If they fail, inspect whether the test expectation, dataset, or implementation is wrong; do not change expected numbers merely to make the test pass.

### 5.4 Refactor toward the minimum Clean Architecture boundaries

Move code in small steps and keep the tests green:

1. Move pure percentage/conversion calculations into `domain` so they have no I/O or SDK imports.
2. Put the analytics retrieval use case in `application`; it coordinates filters and calculations.
3. Define only the small repository port needed by the use case.
4. Move JSON loading and file-path handling into the JSON repository adapter in `infrastructure`.
5. Keep the Agents SDK decorator/tool wrapper in an OpenAI adapter; it should call the application use case, not perform file access or business calculations itself.
6. Keep the Analytics Investigator's SDK-specific agent definition in `app/agents`.

At each move, run the affected tests. Do not do a large one-shot folder migration.

### 5.5 Add new behaviour with TDD

Write tests before implementation for the agreed contract, including:

- product filter (the original execution guide calls for product, period, and device);
- valid period format and start/end ordering;
- valid device and product values;
- empty result range;
- missing file and invalid JSON;
- required fields, numeric types, and sensible value ranges;
- invalid relationships such as completions greater than starts or starts greater than sessions, if the business definition confirms those constraints;
- duplicate `(period, product, device)` records;
- zero denominator.

For each behaviour, run RED, implement the smallest change, get GREEN, then refactor while keeping tests green. Define whether malformed records fail the entire dataset or are returned with a quality warning; do not silently skip them.

### 5.6 Validate the data and run test suites

Validate JSON syntax:

```powershell
python -m json.tool data/analytics.json
```

Run tests:

```powershell
python -m pytest -q
```

During development, run a focused test file first, for example:

```powershell
python -m pytest tests/unit/domain -q
```

Record actual test count, output, and any skipped tests in `IMPLEMENTATION_STATUS.md` and `DEVELOPMENT_JOURNAL.md`. Do not claim a test pass without running it.

### 5.7 Add a typed output contract only where it helps

Use a small Pydantic model for the agent-facing analytics result if it improves validation and clarity at that boundary. Avoid duplicating the same fields in multiple model classes without a reason. Domain logic should not depend on the OpenAI SDK or FastAPI.

### 5.8 Implement the Analytics Investigator agent

The agent should:

- have a narrowly defined analytics-investigation role;
- use `get_analytics_metrics` as a function tool;
- state observed facts separately from hypotheses;
- identify the source period and segment for material metrics;
- never invent missing metrics or claim causation from correlation;
- return structured findings where practical.

Test tool argument mapping and structured output without invoking a live model where possible. Use the installed Agents SDK API and record its version.

### 5.9 Run the first controlled live agent invocation

Load `.env` without printing the API key. Check that `OPENAI_API_KEY` and `OPENAI_MODEL` are set. Run via `Runner`, capture the result and trace identifier where available, and handle authentication, rate-limit, timeout, network, and model errors. A live API call may incur cost; verify model access and billing first.

**Phase 1 exit evidence:** deterministic tests pass; JSON adapter behaviour is tested; the agent actually invokes the tool; a trace/run identifier is recorded; and its report is reviewed for evidence, uncertainty, and unsupported causal claims. A plausible paragraph alone is not sufficient.

## 6. Basic MCP learning slice

The MCP addition follows the first working Analytics Investigator. See `BASIC_MCP_INTEGRATION_PLAN.md`. The local read-only stdio server will expose `get_dataset_profile` and `get_data_quality_summary`. It is restricted to the known synthetic fixture, accepts no arbitrary file paths, and does not write data. Keep `get_analytics_metrics` as a native function tool.

## 7. Full delivery sequence

Follow `ROADMAP.md` for phase exit criteria:

1. Phase 0 — baseline and documentation.
2. Phase 1 — Analytics Investigator using Clean Architecture and TDD.
3. Phase 2 — introductory read-only MCP integration.
4. Phase 3 — specialist agents.
5. Phase 4 — Master Orchestrator and workflow.
6. Phase 5 — data/service adapters and mock CMS.
7. Phase 6 — human approval, governance, and audit.
8. Phase 7 — FastAPI and .NET integration.
9. Phase 8 — end-to-end testing, tracing, evaluation, and reliability.
10. Phase 9 — packaging and deployment readiness.

## 8. Development operating rules

1. Start from business acceptance criteria and implement one vertical slice at a time.
2. Use the simplest reliable design; do not add abstractions to demonstrate engineering complexity.
3. Keep deterministic calculations and business controls out of LLM reasoning.
4. Write tests before new deterministic behaviour; add characterization tests before refactoring existing behaviour.
5. Keep domain code free of framework, filesystem, network, and model dependencies.
6. Use fakes for application unit tests and real temporary files for JSON adapter integration tests.
7. Keep live model calls out of the default unit-test suite; evaluate agent behaviour separately.
8. Use synthetic fixtures until privacy, access, and governance are designed.
9. Never allow direct agent publication to production CMS.
10. Never commit `.env`, virtual environments, real customer data, or API secrets.
11. Keep Python and .NET repositories separate and document their API contract.
12. Apply pragmatic Clean Architecture to both services, using technology-appropriate boundaries rather than identical structures.
13. Apply TDD to deterministic business/application behaviour in both services; evaluate LLM behaviour separately.
14. Update roadmap, implementation status, and development journal based on actual outcomes.

## 9. Official references

- OpenAI Agents SDK: https://openai.github.io/openai-agents-python/
- Agents SDK tools: https://openai.github.io/openai-agents-python/tools/
- Agents SDK multi-agent orchestration: https://openai.github.io/openai-agents-python/multi_agent/
- OpenAI API models: https://developers.openai.com/api/docs/models
- OpenAI API function calling: https://developers.openai.com/api/docs/guides/function-calling
- OpenAI API keys: https://platform.openai.com/api-keys
- pytest documentation: https://docs.pytest.org/
