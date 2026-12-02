# FinEdge — Agentic Digital Experience Intelligence System

**Documentation baseline:** 1.3 (engineering approach and TDD test layout clarified)
**Baseline date:** 2 December 2026
**Project status:** Design and environment setup are established; the first analytics vertical slice is partially implemented. End-to-end agent workflow and business outcomes have not yet been demonstrated.

FinEdge is an enterprise-style, agentic digital experience intelligence demonstrator for a financial-services organisation. It investigates a decline in personal-loan application conversion, examines digital-journey friction, recommends content improvements, checks proposed content against compliance rules, and routes approved content through a controlled CMS publishing service.

The first implementation uses synthetic JSON fixtures and a mock CMS. It is a learning and portfolio project—not a production banking system. Real analytics, customer-journey evidence, compliance repositories, and Sitecore are future adapters, not assumptions about the initial build.

> **Core governance principle:** Agents analyse, reason, draft, and recommend. Deterministic application code enforces validation, permissions, workflow state, human approval, audit records, and publication access. A model response alone must never authorise a production publishing action.

## Business problem

A financial institution has observed lower personal-loan application conversion in October 2026 than in September 2026. FinEdge is intended to connect funnel metrics with device-level and journey-friction evidence, develop evidence-backed content changes, review them against approved policy, and prepare authorised changes for controlled publication.

The supplied dataset is synthetic. It suggests that mobile deserves further investigation: mobile page-load time and form-error rate deteriorate in October while mobile completion per application start falls. These are observed associations in test data, not proof of causation.

## Target architecture

FinEdge has two independent application codebases and Git repositories:

1. **Python AI service:** OpenAI Agents SDK, specialist agents, orchestration, tools, Pydantic contracts, and FastAPI.
2. **.NET enterprise service:** ASP.NET Core APIs, approval endpoints, business integration, and a CMS adapter.

The services communicate over HTTP APIs. The initial content platform is a mock CMS; a Sitecore adapter is a later integration. Synthetic JSON fixtures are used first; PostgreSQL or other enterprise data services may be considered later.

**Engineering approach:** Both services will follow pragmatic Clean Architecture, adapted to their own responsibilities rather than forced into identical structures. TDD applies to deterministic business and application behaviour in both codebases. AI-agent behaviour is evaluated separately with scenario-based evaluations. Implementation is incremental and deliberately avoids speculative abstractions. See D-011, D-012, and D-013 in `docs/ARCHITECTURE_AND_DECISIONS.md`.

```mermaid
flowchart TD
    U[Business investigation request] --> O[Master Orchestrator - Python]
    O --> A[Analytics Investigator]
    O --> J[Journey Analyst]
    A --> E[Evidence aggregation]
    J --> E
    E --> S[Content Strategist]
    S --> G[Content Generator]
    G --> C[Compliance Reviewer]
    C -->|Revision required - bounded loop| G
    C -->|Pass| Q[Quality Evaluator]
    Q --> H[Human approval]
    H -->|Approve| N[.NET approval / business API]
    N --> P[Mock CMS adapter]
    P --> T[Audit and execution report]
```

A small, read-only local MCP server is an approved learning extension. It will expose dataset profiling and data-quality capabilities to the agent runtime. It supplements—not replaces—the existing Python function tools and enterprise HTTP APIs.

## Agent and service responsibilities

| Component | Responsibility |
|---|---|
| Master Orchestrator | Plans the investigation, delegates work, manages workflow state, aggregates outputs, and routes stages. |
| Analytics Investigator | Quantifies funnel trends, conversion changes, and device-segment differences. |
| Journey Analyst | Examines journey events, funnel steps, and abandonment/friction evidence. |
| Content Strategist | Turns validated evidence into a content-improvement brief. |
| Content Generator | Drafts content variants from an approved brief and brand constraints. |
| Compliance Reviewer | Reviews copy against versioned rules and identifies required remediation. |
| Quality Evaluator | Checks evidence traceability, completeness, consistency, and acceptance criteria. |
| CMS Publishing Service | Deterministically publishes an approved content version and records the result. It is not an AI agent. |

## Technology direction

| Area | Initial technology |
|---|---|
| Agent runtime | Python + OpenAI Agents SDK |
| HTTP service | FastAPI + Uvicorn |
| Contracts and validation | Pydantic |
| Enterprise API | ASP.NET Core / C# in a separate repository |
| Data | Synthetic JSON fixtures first |
| MCP learning slice | Local stdio MCP server; read-only tools |
| Initial CMS | Mock CMS adapter |
| Later CMS | Sitecore adapter behind a stable interface |
| Testing | pytest, API/integration tests, and Postman as useful |
| Later operations | Docker, persistent storage, deployment, and monitoring |

The model ID must be configurable through `OPENAI_MODEL` and verified against the API project before use. Do not assume ChatGPT subscription access includes API credits.

## Current implementation snapshot

The following has been reported or shown in the recovered project files:

- Python 3.14.6 environment and initial dependency imports were recorded as completed in the original execution guide.
- Git was initialised; the Python repository is on `master` with initial commit `336823d`.
- `.env` and `.venv/` are ignored by Git and were reported as untracked neither staged nor committed.
- `data/analytics.json` exists and contains four synthetic device/period records.
- `app/tools/analytics.tools.py` contains deterministic filtering and conversion calculations plus an Agents SDK function-tool wrapper.
- A validator was previously reported as successfully executed; the exact validator source and test evidence still need to be captured in the repository.
- A working Analytics Investigator agent, MCP server, multi-agent workflow, FastAPI endpoint, .NET integration, approval flow, mock CMS, and end-to-end tests are not yet verified as implemented.

See [Implementation Status](docs/IMPLEMENTATION_STATUS.md) for details and evidence labels.

## Repository layout

```text
FinEdge.AI/                         # Python repository
├── README.md
├── requirements.txt
├── .gitignore
├── .env                            # local secret; never commit
├── .venv/                          # local virtual environment; never commit
├── app/
│   ├── agents/
│   ├── models/
│   ├── tools/
│   └── workflows/                  # planned
├── data/
├── tests/
└── docs/
    ├── PROJECT_CASE_STUDY.md
    ├── PROJECT_EXECUTION_GUIDE.md
    ├── ROADMAP.md
    ├── ARCHITECTURE_AND_DECISIONS.md
    ├── IMPLEMENTATION_STATUS.md
    ├── BASIC_MCP_INTEGRATION_PLAN.md
    ├── DEVELOPMENT_JOURNAL.md
    ├── PROJECT_RECONCILIATION_NOTES.md
    └── REPOSITORY_PUBLISHING.md
```

The .NET application has its own repository and root directory; its local path and repository URL have not yet been confirmed in this documentation baseline.

## Start here

1. Read [the case study](docs/PROJECT_CASE_STUDY.md) for the business context and target outcome.
2. Read [the architecture decisions](docs/ARCHITECTURE_AND_DECISIONS.md) for the architectural guardrails.
3. Read [the roadmap](docs/ROADMAP.md) for delivery sequence and phase exit criteria.
4. Follow [the execution guide](docs/PROJECT_EXECUTION_GUIDE.md) for local commands and implementation steps.
5. Check [implementation status](docs/IMPLEMENTATION_STATUS.md) before assuming any step is complete.
6. Record milestones, blockers, resolutions, and learnings in [the development journal](docs/DEVELOPMENT_JOURNAL.md).

## Engineering approach: fit-for-purpose architecture, Clean Architecture, and TDD

FinEdge adopts pragmatic Clean Architecture and Test-Driven Development (TDD), introduced incrementally during the first Analytics Investigator vertical slice. The goal is clear separation of business rules from frameworks and external systems—not a large framework or unnecessary abstraction.

- **Clean Architecture:** keep analytics business rules independent of JSON files, the OpenAI Agents SDK, FastAPI, MCP, and the .NET service. Use a small application use case and only the interfaces/adapters needed by current requirements.
- **TDD:** use a Red → Green → Refactor cycle for new deterministic behaviour. For existing functionality, first add characterization tests that capture known correct behaviour before refactoring.
- **Layer-appropriate tests:** unit-test domain rules; test application use cases with a small fake repository; integration-test JSON and service adapters; evaluate agent behaviour with scenario-based tests. Keep live model calls out of the normal unit-test suite.
- **Avoid overengineering:** no generic repository framework, factory layer, plugin system, service locator, or extra agent unless a concrete requirement justifies it. Add complexity only when it improves business value, safety, testability, or a real integration seam.

See [Architecture and Decisions](docs/ARCHITECTURE_AND_DECISIONS.md) for the proposed dependency diagram and ADRs D-011/D-012, and [Project Execution Guide](docs/PROJECT_EXECUTION_GUIDE.md) for the project-specific TDD workflow.

## Development principles

- Build one tested vertical slice at a time.
- Use deterministic Python code for numeric calculations and business-rule enforcement.
- Use agents to interpret evidence, plan work, draft, and communicate—not to invent measurements.
- Distinguish observed facts from hypotheses; correlation does not prove causation.
- Start with synthetic data and least-privilege tools.
- Keep human approval and application-enforced authorisation ahead of publication.
- Keep Python and .NET codebases/repositories separate, joined by documented HTTP contracts.
- Record actual implementation evidence; do not mark proposed work as completed.

## Scope boundaries

FinEdge is a decision-support and controlled-content-workflow demonstrator. It does not approve loans, determine creditworthiness, make lending decisions, or autonomously publish production content. No real customer personal or financial data is used in the initial build.
