# FinEdge — Delivery Roadmap

**Version:** 1.2
**Baseline date:** 2 December 2026
**Status convention:** Planned / In progress / Reported complete / Verified complete / Blocked

This roadmap reconciles the recovered FinEdge case study and execution guide with the implementation files shared in the conversation. It includes the approved introductory MCP learning slice and the subsequent decision to apply pragmatic Clean Architecture and TDD across both services, beginning with the Python analytics vertical slice and introducing the .NET boundaries when that service is implemented.

## Delivery principles

1. Solve the business problem with the simplest reliable approach; do not add complexity for its own sake.
2. Build and verify one vertical slice at a time.
3. Use Clean Architecture boundaries only where they separate real business rules from technology or enable a required adapter/test.
4. Use TDD for deterministic behaviour in both Python and .NET; use characterization tests before refactoring existing code.
5. Use scenario-based evaluations for non-deterministic agent behaviour.
6. Keep the original business journey intact: investigation → content brief → drafting → compliance → quality → human approval → controlled publication.
7. Use deterministic application code for calculations, validation, authorisation, workflow state, and side effects.
8. Keep Python and .NET services in separate repositories.
9. Do not mark a milestone complete without reproducible evidence.

## Phase 0 — Baseline, environment, and documentation

**Objective:** Establish the project baseline and reproducible local setup.

Scope:
- Recover and reconcile the original case study and execution guide.
- Maintain README, case study, roadmap, architecture decisions, execution guide, implementation status, MCP plan, and development journal.
- Record the fit-for-purpose architecture principle and accept D-011 (Python Clean Architecture), D-012 (TDD across both services), and D-013 (.NET Clean Architecture).
- Verify Python environment, dependencies, `.env` handling, `.gitignore`, and Git history.
- Keep Python and .NET repositories separate.

Exit criteria:
- Documentation reviewed and committed to the Python repository.
- `.env` and `.venv/` are ignored and not tracked; history is reviewed before public publication.
- Environment and installed package versions are recorded.

**Status:** Environment and initial Git setup were reported complete in the recovered guide. Reconciled documentation, including D-011/D-012/D-013, is prepared for local review and commit.

## Phase 1 — Analytics Investigator vertical slice (Clean Architecture + TDD)

**Objective:** Deliver one reliable, tested analytics capability and one working agent, using only the architectural separation needed for this slice.

### 1A. Protect existing behaviour before refactoring

- Inspect the current local files, imports, validator, and Git state.
- Standardise the unusual module filename `analytics.tools.py` to `analytics_tools.py` as a mechanical naming correction after checking references.
- Add characterization tests for the known valid fixture and current correct outputs before changing behaviour.
- Capture September/October totals and device-level conversion rates as regression expectations.

### 1B. Introduce the minimum useful Clean Architecture boundaries

- **Domain:** pure analytics calculations and business definitions; no filesystem, OpenAI, FastAPI, MCP, or HTTP imports.
- **Application:** one analytics retrieval/investigation use case and a small repository port/Protocol.
- **Infrastructure:** JSON repository adapter and OpenAI function-tool adapter.
- **Agent composition:** Analytics Investigator definition using the OpenAI Agents SDK; it calls the application capability through the tool adapter.
- **Presentation:** defer FastAPI routes until the API phase.

Do not create generic repository frameworks, factories, service locators, plugin registries, or speculative abstractions. The initial repository port exists only to let the use case be tested independently of JSON and to preserve a practical adapter seam. Reassess if this adds no value.

### 1C. Apply Red → Green → Refactor for new behaviour

- Write a focused failing test for product filtering and each agreed validation/error behaviour before implementing it.
- Implement the smallest change needed to pass the targeted test.
- Refactor only while the relevant test suite remains green.
- Run the full relevant suite after each refactoring step.

### 1D. Build and verify the agent

- Define a typed analytics finding/output contract where it improves clarity at the agent boundary.
- Implement the Analytics Investigator Agent using the native `get_analytics_metrics` function tool.
- Test tool argument mapping without a live model call.
- Run one controlled live agent invocation after model access and API billing are checked.

Exit criteria:
- Domain calculations have fast unit tests.
- Application use-case tests use a small fake analytics repository.
- JSON adapter tests cover valid, missing, malformed, and empty data behaviour.
- Product/period/device filters and known September/October results pass.
- Agent output distinguishes observed facts from hypotheses and does not claim causation.
- A live agent run completes with a tool invocation and trace/run evidence; model prose is evaluated, not treated as proof of numeric correctness.

**Status:** Dataset and analytics function/tool wrapper are present in the supplied project snapshot. Clean Architecture refactoring, characterization tests, TDD feature tests, and a working agent are not yet verified.

## Phase 2 — Introductory MCP integration

**Objective:** Learn a simple MCP client/server integration without complicating the core application.

Scope:
- Add a separate local read-only MCP server using the official Python MCP SDK.
- Proposed transport: stdio launched as a subprocess by the Agents SDK MCP client.
- Implement `get_dataset_profile` and `get_data_quality_summary`.
- Restrict access to the known synthetic fixture; do not accept arbitrary file paths.
- Keep existing `get_analytics_metrics` as a native Python function tool.
- Test tool discovery, invocation, malformed data, server startup/shutdown, and read-only boundaries.
- Record compatible SDK and MCP package versions.

Exit criteria:
- Agent can discover and invoke both MCP tools.
- MCP responses have bounded, validated schemas.
- MCP server cannot modify data or access arbitrary paths.
- Existing analytics tests continue to pass.

**Status:** Approved design addition; not implemented.

## Phase 3 — Specialist agents

**Objective:** Implement focused agents with bounded roles and typed outputs.

Scope: Journey Analyst, Content Strategist, Content Generator, Compliance Reviewer, and Quality Evaluator. Add synthetic journey events, CMS content, brand guidance, and compliance-rule fixtures as required. Define only the Pydantic contracts needed for inter-agent boundaries.

Exit criteria:
- Each agent can be tested independently with representative inputs.
- Each output is validated against a defined schema.
- Agents do not have broad file, database, or CMS privileges.

**Status:** Planned.

## Phase 4 — Master Orchestrator and workflow

**Objective:** Coordinate specialist agents through an explicit manager-led workflow.

Scope: run independent analytics and journey investigation in parallel; aggregate validated evidence; run content strategy and drafting sequentially; implement compliance review with structured feedback and bounded retries; run quality evaluation after compliance passes; maintain workflow state and failure states in application code.

Exit criteria:
- Success, failure, timeout, malformed output, and retry-limit paths are tested.
- Parallel tasks are used only where inputs are independent.
- Workflow can be reconstructed from run state and trace data.

**Status:** Planned.

## Phase 5 — Data and service adapters / mock CMS

**Objective:** Add narrow adapters for content, compliance, recommendation persistence, and mock publishing.

Scope: synthetic journey reader, mock CMS content reader, local compliance-rule retrieval, deterministic content validation plus reviewer analysis, simple recommendation persistence, and mock CMS write adapter behind the approval-gated application service.

Exit criteria:
- Adapter contracts and error conditions are tested.
- CMS writes are restricted to mock content and approved versions.
- No model can directly invoke an unrestricted publishing operation.

**Status:** Planned.

## Phase 6 — Human approval, governance, and audit

**Objective:** Make approval and publication permissions deterministic and auditable.

Scope: approval record schema; application-enforced role/permission checks; explicit pause/resume or workflow continuation; audit events for runs, tools, content versions, approvals, and CMS responses; bounded retries and safe stop states.

Exit criteria:
- Publication fails without a valid approval record.
- Rejected and revision-requested cases are handled explicitly.
- Audit record can reconstruct who approved what and which content version was published.

**Status:** Planned.

## Phase 7 — FastAPI and .NET integration

**Objective:** Expose the Python workflow and integrate it with the separate enterprise service.

Python scope: FastAPI health/workflow endpoints, Pydantic request/response models, suitable service boundary, timeout, validation, and error mapping.

.NET scope: before or alongside integration, establish the minimum Clean Architecture boundaries from D-013: domain approval/publication rules; application approval/rejection/publish use cases and narrow ports; infrastructure mock CMS and Python-service HTTP client; ASP.NET Core presentation endpoints. Use TDD for deterministic .NET business and application behaviour, then add adapter and API integration tests.

Exit criteria:
- .NET domain and application tests cover approval/publication rules and use cases.
- Infrastructure/API tests cover the mock CMS adapter and Python HTTP contract.
- .NET service submits a request to Python and receives a validated structured result.
- Approval and publishing remain application-enforced by the .NET service.
- The structure contains no speculative layers or unnecessary framework abstractions.

**Status:** Planned; D-013 is accepted, but the .NET repository path and current code status have not been provided. Code-level Clean Architecture and TDD adoption will be verified during this phase.

## Phase 8 — Testing, tracing, evaluation, and reliability

**Objective:** Extend beyond the TDD/unit/integration tests created in each phase across both services to validate end-to-end and AI-specific behaviour.

Scope: workflow and end-to-end tests; scenario-based agent evaluations for factuality, evidence traceability, completeness, and policy adherence; traces and usage/cost capture; failure injection for API errors, timeouts, invalid data, invalid model output, and MCP failure; regression fixtures and repeatable evaluation report.

Exit criteria:
- Tests run from documented commands.
- Evaluation results are reproducible and saved.
- Errors fail safely and do not bypass approval controls.

**Status:** Planned.

## Phase 9 — Packaging and deployment readiness

**Objective:** Prepare a reproducible portfolio-quality release.

Scope: Docker packaging after local services are stable; environment-specific configuration and secret management; structured logging, health checks, operational documentation, deployment checklist, and demo walkthrough.

Exit criteria:
- Clean environment can build and run the demonstrator from documentation.
- No secrets or real customer data are included.
- Case study distinguishes tested capabilities from future integrations.

**Status:** Planned.

## Milestone update rule

At the end of each milestone:

1. Update `IMPLEMENTATION_STATUS.md` with evidence and remaining gaps.
2. Add an entry to `DEVELOPMENT_JOURNAL.md` describing work, hurdles, root causes, resolutions, verification, and learning.
3. Update this roadmap only when scope, sequencing, or exit criteria materially change.
4. Add or amend an architecture decision only when a lasting design choice changes.
5. Do not mark a TDD cycle green or a phase complete until the corresponding command output or test evidence has been recorded.
