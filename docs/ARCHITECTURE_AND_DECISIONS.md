# FinEdge — Architecture and Decisions

**Version:** 1.2
**Baseline date:** 2 December 2026
**Purpose:** Record the enduring architecture, boundaries, rationale, and engineering principles for FinEdge.

Architecture decision IDs identify durable decisions; they are not day numbers or delivery dates. Delivery timing is tracked in `ROADMAP.md`. Decisions are classified as **Accepted** or **Proposed** so intent is not confused with implementation evidence.

## 1. System context

FinEdge is an agentic digital experience intelligence demonstrator for a financial-services personal-loan journey. It investigates conversion decline, analyses journey friction, recommends content changes, checks content against compliance rules, evaluates evidence quality, obtains human approval, and publishes an approved version through a controlled CMS adapter.

The solution consists of two independent application codebases:

- **Python AI service:** OpenAI Agents SDK, specialist agents, tools, orchestration, Pydantic contracts, and FastAPI.
- **.NET enterprise service:** ASP.NET Core business APIs, approval boundary, and CMS adapters.

They communicate through documented HTTP APIs and are maintained in separate Git repositories. Both services will apply pragmatic Clean Architecture and TDD, each adapted to its responsibilities and technology stack. This does not require identical folder structures, project counts, or abstractions. D-011 governs the Python service; D-013 governs the .NET service; D-012 establishes the TDD approach across both services.

## 2. Context diagram

```mermaid
flowchart LR
    BU[Business user] --> PY[Python AI service]
    PY --> JSON[(Synthetic JSON fixtures)]
    PY <--> MCP[Local read-only MCP server]
    PY <-->|HTTP API| NET[ASP.NET Core service]
    NET --> AP[Approval / authorisation]
    NET --> CMS[Mock CMS adapter]
    CMS -. future adapter .-> SITE[Sitecore]
    PY --> OBS[Traces / audit events]
    NET --> OBS
```

## 3. Component responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Master Orchestrator | Plan and coordinate workflow; manage application workflow state | Make authorisation decisions based only on model text |
| Analytics Investigator | Interpret validated analytics results and explain trends | Invent metrics or replace deterministic calculations |
| Journey Analyst | Analyse supplied journey events and describe friction hypotheses | Claim causation without evidence |
| Content Strategist | Produce evidence-backed brief | Introduce unsupported product or policy claims |
| Content Generator | Draft alternatives within brief and brand rules | Publish content or alter approved policy |
| Compliance Reviewer | Review copy against approved policy and return structured findings | Be the sole enforcement point for publication permissions |
| Quality Evaluator | Check completeness, consistency, and evidence traceability | Substitute a score for required human approval |
| Python tools/adapters | Read fixtures, calculate metrics, validate data, expose narrow capabilities | Expose unrestricted filesystem, secrets, or production writes |
| MCP server | Expose constrained read-only dataset profile and quality tools | Perform write operations or arbitrary path access |
| .NET service | Enforce enterprise API, approval, authorisation, CMS boundary, and audit | Trust a model response as authorisation |
| CMS adapter | Write an approved content version to mock CMS initially | Accept direct unauthorised agent writes |

## 4. Key architecture patterns

### 4.1 Manager-led multi-agent workflow

The Master Orchestrator owns the workflow. Analytics Investigator and Journey Analyst can run in parallel when inputs are independent. Their results are validated and aggregated before content work proceeds. Content strategy and generation are sequential. Compliance review may route a draft back for revision within a strict retry limit. Quality review follows a compliance pass. A human approval step precedes the publishing service.

The precise use of Agents SDK agent-as-tool, handoffs, and explicit workflow code will be selected through prototypes and tests. Durable business state, retry limits, approval state, and side effects remain in application code.

### 4.2 Deterministic analytics + LLM interpretation

Python performs arithmetic, aggregation, data validation, and metric calculation. The LLM chooses which tool to call, interprets the returned evidence, communicates findings, and distinguishes facts from hypotheses. LLM-generated prose is not a system of record for numeric truth.

### 4.3 Two-service, two-repository boundary

Python owns agent execution and workflow analysis. .NET owns enterprise-facing APIs, approval endpoints, and CMS integration. HTTP contracts are documented and versioned when needed. The codebases remain separately deployable and separately version-controlled.

### 4.4 Adapter-first external integration

Initial JSON fixtures and mock CMS adapters keep the first build small and testable. Real analytics sources, compliance repositories, PostgreSQL, and Sitecore are later adapters. The application-facing contracts should remain stable where practical.

### 4.5 Pragmatic Clean Architecture for the Python service

**Accepted approach:** Keep core business rules independent of delivery frameworks and external technologies. Apply the separation incrementally, starting with the analytics vertical slice. The following is the target dependency view, not a requirement to create every folder immediately.

```mermaid
flowchart TB
    subgraph outer[Presentation and infrastructure adapters]
        API[FastAPI routes - later phase]
        AGENT[OpenAI Agents SDK adapter and agent composition]
        JSON[JSON analytics repository adapter]
        MCP[MCP server adapter - later phase]
        NET[HTTP adapter to .NET service - later phase]
    end
    subgraph app[Application layer]
        UC[Analytics investigation use case]
        PORT[Analytics repository port]
        PUB[Approved publishing use case - later phase]
        PUBPORT[Publishing gateway port - later phase]
    end
    subgraph domain[Domain layer]
        RULES[Analytics rules and conversion calculations]
        TYPES[Small domain types where useful]
    end
    API --> UC
    AGENT --> UC
    UC --> RULES
    UC --> TYPES
    UC --> PORT
    JSON -. implements .-> PORT
    MCP -. inbound adapter .-> UC
    PUB --> PUBPORT
    NET -. implements publishing gateway .-> PUBPORT
```

**Dependency rule:** presentation and infrastructure depend inward on application/domain contracts. Application depends on domain. Domain does not import FastAPI, OpenAI Agents SDK, MCP SDK, filesystem code, or .NET clients.

**How this applies now:**

- `domain`: pure analytics calculations and business definitions. No file access, network calls, model calls, or framework imports.
- `application`: the use case that requests filtered metrics and coordinates domain calculations. It defines only the repository port needed to obtain records.
- `infrastructure`: the JSON file adapter and the OpenAI tool adapter. Later it can contain MCP and .NET HTTP adapters when those milestones begin.
- `agents`: the Analytics Investigator's SDK-specific definition/composition. It calls the application capability through a narrow tool adapter.
- `presentation`: FastAPI routes are added in the API phase, not now.

We will not create generic repositories, factories, service locators, plugin registries, or an extra abstraction layer without a concrete requirement. A small `Protocol`/interface for the analytics source is justified because it lets application tests use a fake source and allows JSON to be replaced later without changing business rules. Reassess if it adds no practical value.

### 4.6 Pragmatic Clean Architecture for the .NET enterprise service

**Accepted approach (D-013):** Apply the same dependency principle to the ASP.NET Core service, but shape the boundaries around approval, authorisation, business APIs, and CMS publishing. Implement this when the .NET service work begins; accepting the decision now does not mean the .NET code has already been created or refactored.

```mermaid
flowchart TB
    subgraph outer[Presentation and infrastructure adapters]
        API[ASP.NET Core controllers / endpoints]
        PY[HTTP client for Python AI service]
        CMS[Mock CMS adapter - later Sitecore adapter]
        STORE[Persistence adapter - only if required]
    end
    subgraph application[Application layer]
        APPROVE[Approval and authorisation use cases]
        PUBLISH[Publish approved content use case]
        PORTS[CMS gateway and Python service client contracts]
    end
    subgraph domain[Domain layer]
        RULES[Approval, publication, and content-version rules]
        TYPES[Small domain types where useful]
    end
    API --> APPROVE
    API --> PUBLISH
    APPROVE --> RULES
    PUBLISH --> RULES
    APPROVE --> PORTS
    PUBLISH --> PORTS
    CMS -. implements .-> PORTS
    PY -. implements .-> PORTS
    STORE -. implements .-> PORTS
```

**Dependency rule:** ASP.NET Core endpoints and infrastructure adapters depend inward on application/domain contracts. Application use cases depend on domain rules and the interfaces they need. Domain code does not import ASP.NET Core, an ORM, the Python client, or a CMS SDK.

**Practical implementation boundaries:**

- **Domain:** approval decisions, publication eligibility, content-version rules, and other genuine business invariants.
- **Application:** use cases such as approve/reject content and publish an approved version; define only the ports required by those use cases.
- **Infrastructure:** mock CMS and later Sitecore adapter, persistence if required, and the HTTP client that calls the Python service.
- **Presentation:** ASP.NET Core controllers/endpoints, request validation, authentication/authorization middleware, and dependency composition.

Do not create a project/assembly for every layer by default. Use a small number of projects or folders based on actual solution size and dependency needs. Avoid generic repositories, CQRS/mediator frameworks, factories, service locators, or elaborate dependency-injection wrappers unless a concrete requirement justifies them. The .NET service must independently enforce authorisation and approval before CMS writes; it must never trust a Python agent's statement that approval has been granted.

### 4.7 Test-Driven Development (TDD)

**Accepted approach (D-012):** Use TDD for deterministic business logic and application behaviour in both the Python AI service and the .NET enterprise service. Use characterization tests before refactoring existing code, then Red → Green → Refactor for new behaviour and defects. Use scenario-based evaluations—not exact-output unit tests—for non-deterministic LLM behaviour.

```mermaid
flowchart LR
    A[Write a focused test for expected behaviour] --> B[Run the test]
    B --> C{Test result}
    C -->|RED - expected failure| D[Write the smallest implementation]
    D --> E[Run targeted test]
    E --> F{Pass?}
    F -->|No| D
    F -->|Yes - GREEN| G[Refactor for clarity and design]
    G --> H[Run targeted and full relevant test suite]
    H --> I{All tests pass?}
    I -->|No| G
    I -->|Yes| J[Record evidence and commit]
```

For existing behaviour, first add **characterization tests** around known correct outputs (for example, the supplied September/October totals) before moving code. These tests may pass immediately; their purpose is to protect current behaviour during refactoring. For a new requirement such as product filtering, write the test first and observe the expected RED result before implementation.

Test strategy by boundary:

| Area | Test approach |
|---|---|
| Domain calculations | Fast unit tests; no file, network, SDK, or model calls |
| Application use case | Unit tests with a small fake analytics repository |
| JSON repository | Integration-style tests using fixture files and temporary files |
| OpenAI tool adapter | Test argument mapping and returned contract without a live model call |
| Agent behaviour | Scenario-based evaluations; optional controlled live API runs |
| MCP and HTTP adapters | Protocol/contract and integration tests when those phases begin |
| .NET domain rules | Unit tests for approval, eligibility, and publication invariants | None |
| .NET application use cases | Unit tests with fake CMS/Python-service ports | Small fakes/stubs |
| .NET infrastructure and API | Adapter integration and HTTP contract tests | Mock CMS, test host, or controlled test fixtures |
| Approval and CMS side effects | Negative tests proving publication is blocked without valid approval |

Live LLM calls are not part of the default unit-test suite. Model responses are evaluated for evidence use, schema conformance, and unsupported claims, not exact wording.

## 5. Architecture decisions (ADRs)

### D-001 — Use the OpenAI Agents SDK for the Python agent runtime

**Status:** Accepted
**Decision:** Use the OpenAI Agents SDK for agent definitions, tool calls, orchestration capabilities, and tracing.
**Rationale:** It provides the intended Python agent runtime for this learning project.
**Consequences:** SDK package/API compatibility must be checked and recorded. Keep SDK-specific integration behind clear agent/workflow modules where practical.

### D-002 — Keep numeric calculations and business-rule enforcement deterministic

**Status:** Accepted
**Decision:** Perform KPI calculations, aggregation, input validation, permission checks, approval-state checks, and publication gating in deterministic application code.
**Rationale:** Numeric and policy-critical behaviour must be reproducible and testable.
**Consequences:** LLMs interpret and explain validated outputs; they do not become the source of numeric truth or authorisation.

### D-003 — Start with synthetic JSON fixtures

**Status:** Accepted
**Decision:** Use local synthetic JSON datasets for analytics, journey events, CMS content, and compliance examples during the initial build.
**Rationale:** This avoids real customer data and unnecessary infrastructure while the vertical slice is being validated.
**Consequences:** Fixtures must be clearly labelled synthetic. Data access later moves behind adapters; PostgreSQL is optional and evidence-driven.

### D-004 — Use manager-led orchestration with explicit workflow control

**Status:** Accepted
**Decision:** Use a Master Orchestrator to coordinate specialist agents. Run independent analysis in parallel, content steps sequentially, and compliance revisions through a bounded loop.
**Rationale:** This makes state, routing, retries, and approval boundaries easier to reason about than open-ended agent conversations.
**Consequences:** Application workflow code owns durable state and side-effect sequencing. The exact Agents SDK combination of agent-as-tool and handoffs is validated through prototypes.

### D-005 — Expose Python workflows through FastAPI

**Status:** Accepted (implementation planned)
**Decision:** Use FastAPI and Uvicorn as the Python service boundary for workflow requests and structured responses.
**Rationale:** The .NET service and other clients need an HTTP contract to invoke the AI workflow.
**Consequences:** Define Pydantic request/response schemas, health endpoint, error mapping, and service-to-service controls before integration.

### D-006 — Require human approval and application-enforced publication controls

**Status:** Accepted
**Decision:** Initial publishing is mock-only. A valid approval record and deterministic permission checks are required before any CMS write.
**Rationale:** A model's content review or final response must never itself authorise a production side effect.
**Consequences:** Approval identity, decision, timestamp, content version, comments, and audit event are explicit data. FinEdge does not make credit or loan-eligibility decisions.

### D-007 — Include a small local read-only MCP server as a learning extension

**Status:** Accepted (implementation planned)
**Decision:** Add one separate local MCP server with read-only dataset-profile and data-quality-summary tools. The proposed initial transport is stdio.
**Rationale:** It teaches agent-to-MCP client/server integration without introducing network deployment or broad permissions.
**Consequences:** Verify MCP SDK compatibility with the chosen Python/Agents SDK versions. Restrict the server to the known fixture; do not expose arbitrary paths or writes.

### D-008 — Keep native business function tools distinct from MCP capabilities

**Status:** Accepted
**Decision:** Retain the existing `get_analytics_metrics` Python function tool for deterministic KPI retrieval. Use MCP for reusable dataset profiling and data-quality inspection.
**Rationale:** MCP is an interoperability protocol, not a reason to move every function into a separate server.
**Consequences:** Avoid duplicating the same operation through both interfaces unless a demonstrated use case requires it.

### D-009 — Maintain Python and .NET as independent repositories and services

**Status:** Accepted
**Decision:** Keep Python AI and ASP.NET Core enterprise integration in separate codebases and Git repositories connected through documented HTTP APIs.
**Rationale:** The services have distinct responsibilities, technology stacks, and release lifecycles.
**Consequences:** Record API contracts and integration tests. The .NET repository path and remote URL remain to be added when confirmed.

### D-010 — Use a mock CMS before a Sitecore adapter

**Status:** Accepted
**Decision:** Implement a mock CMS adapter first; keep a stable interface for later Sitecore integration.
**Rationale:** It validates approval and publishing workflow without requiring CMS credentials or a live content platform.
**Consequences:** Initial publishing tests must prove that approval is required. No real Sitecore publishing occurs in the first release.

### D-011 — Apply pragmatic Clean Architecture to the Python AI service

**Status:** Accepted
**Decision:** Separate domain rules, application use cases, and technology adapters incrementally, starting with the Analytics Investigator vertical slice. Frameworks and external systems depend on inward-facing application/domain contracts; domain code remains independent of them.
**Rationale:** This makes business logic easier to test and allows data/model/API adapters to change without rewriting business rules.
**Consequences:** Start with only the domain calculation module, one analytics use case/port, a JSON adapter, and an OpenAI tool adapter. Do not create speculative layers or mirror the entire target architecture before needed. This decision governs the Python service; the separate .NET architecture is governed by D-013.

### D-012 — Use TDD for deterministic behaviour, with evaluations for agent behaviour

**Status:** Accepted
**Decision:** For new deterministic features, write a focused failing test first, implement the smallest change to pass, then refactor while keeping tests green. Before refactoring existing functionality, add characterization tests around known correct behaviour. Use scenario-based evaluations for non-deterministic agent behaviour.
**Rationale:** It protects business correctness during refactoring and prevents LLM variability from being confused with deterministic software correctness.
**Consequences:** In Python, use pytest for domain rules, use-case tests with fakes, and adapter integration tests. In .NET, use the selected .NET test framework for domain rules, use-case tests with fakes, and infrastructure/API integration tests. Keep live model calls out of default unit-test suites and evaluate agent behaviour separately. TDD is a design feedback loop, not a target for arbitrary test coverage percentages.

### D-013 — Apply pragmatic Clean Architecture to the ASP.NET Core enterprise service

**Status:** Accepted
**Decision:** Apply pragmatic Clean Architecture to the separate .NET service, separating domain rules, application use cases/ports, infrastructure adapters, and ASP.NET Core presentation endpoints where the boundaries have practical value.
**Rationale:** Approval, publication, and CMS integration rules should remain testable and independent of ASP.NET Core, persistence technology, and a specific CMS. The service is a separate enterprise boundary and must enforce its own publication permissions.
**Consequences:** When .NET implementation begins, start with only the approval/publishing domain rules, the use cases and ports they need, a mock CMS adapter, and the ASP.NET Core endpoints. Keep the Python service integration behind a narrow HTTP client contract. Use folders or separate projects according to actual solution size; do not mechanically duplicate the Python structure or add speculative patterns. Apply D-012 TDD to deterministic .NET behaviour. This decision is accepted but its code-level implementation is deferred to the .NET phase.

## 6. Engineering philosophy — fit-for-purpose architecture

> Solve the enterprise problem with the best possible approach; do not add complexity to demonstrate engineering capability.

FinEdge favours the simplest reliable design that satisfies current business, security, testability, and operational requirements. Architecture should improve delivery and enable change—not delay value through speculative abstractions.

Practical rules:

1. Start with the business outcome and acceptance criteria.
2. Choose the minimum sufficient architecture for the current slice.
3. Add an abstraction only when it removes a real dependency, supports a required adapter, or materially improves testability.
4. Avoid generic frameworks, factories, service locators, plugin systems, and extra agents without demonstrated need.
5. Deliver a working vertical slice before expanding scope.
6. Test business rules and high-risk boundaries; do not optimise for a coverage number alone.
7. Reassess complexity when requirements change; do not preserve a pattern merely because it already exists.
8. Prefer measurable business value, maintainability, safety, and return on investment over architectural novelty.

## 7. Security and trust boundaries

- `.env` contains local secrets and must never be committed.
- `.venv/`, caches, and generated artifacts must be excluded from Git.
- Synthetic fixtures contain no real personal or financial customer information.
- Tools use least privilege and return bounded structured data.
- MCP server tools are read-only and restricted to the intended fixture.
- No agent has direct production CMS credentials or unrestricted publishing access.
- Application code validates approval and permission before a CMS write.
- Timeouts, invalid outputs, missing data, and service failures stop safely.
- Audit events identify run, agent/tool, output references, approval, content version, and CMS result.

## 8. Open decisions to resolve during implementation

| Topic | Current position | Resolution point |
|---|---|---|
| Exact module and port shape | Minimal analytics port/use case accepted; file layout may be adjusted to keep it simple | Phase 1 implementation review |
| Agent orchestration mechanics | Manager-led; exact agent-as-tool/handoff split open | Phase 4 prototype |
| MCP SDK and transport versions | Local stdio proposed; package compatibility not tested | Phase 2 |
| Analytics data schema validation | Current function has basic period/device validation; needs stronger schema checks | Phase 1 |
| Product filter | Intended in original tool contract but absent from current function | Phase 1 |
| Recommendation persistence | Local file/simple store first; PostgreSQL only if justified | Phase 5 |
| .NET API contract | HTTP integration accepted; exact schema open | Phase 7 |
| Sitecore adapter | Future only | After mock CMS acceptance |
| Model identifier | Configurable via `OPENAI_MODEL`; enabled model must be checked in API project | Before live agent execution |

## 9. Decision maintenance

A decision ID represents a durable architectural choice; it is not a day, sprint, or task number. Add a new ID for a materially new decision. If a decision changes, mark the earlier decision as superseded and record the replacement and reason. Track delivery timing in `ROADMAP.md`, implementation details in `PROJECT_EXECUTION_GUIDE.md`, and actual progress in `IMPLEMENTATION_STATUS.md` and `DEVELOPMENT_JOURNAL.md`.
