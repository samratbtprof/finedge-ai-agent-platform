# FinEdge — Development Journal

**Journal version:** 1.3
**Project baseline date:** 2 December 2026
**Purpose:** Record the real engineering journey: work performed, technical hurdles, root causes, resolutions, verification evidence, decisions, and learning.

> This is the project-specific journal. Keep the reusable master template in the engineering knowledge-base repository. Do not fabricate or retrospectively infer events. Distinguish user-reported history, evidence in supplied files, and work verified by actual commands/tests.

## Journal conventions

- Add an entry for each meaningful milestone, blocker, architectural decision, or resolved technical issue.
- Record actual dates and commands. If the exact date or command is unknown, say so.
- Include enough detail for another engineer to reproduce the resolution.
- Link to ADR IDs where an issue caused a durable architecture decision.
- Record test output or trace/run identifiers where available; redact secrets and personal data.
- Update `IMPLEMENTATION_STATUS.md` at the same milestone.

## Entry DJ-001 — Recovery and reconciliation of project baseline

**Date:** 2 December 2026
**Type:** Project-context recovery and documentation reconciliation
**Status:** Documentation prepared; local review and Git commit pending.

### Objective

Re-establish the original FinEdge project vision and execution baseline after the original conversation tab was deleted.

### Inputs recovered

- Original `FinEdge_Agentic_Case_Study`, version 0.1, dated 26 November 2026.
- Original `FinEdge_Project_Creation_Execution_Guide`, version 0.1, dated 26 November 2026.
- Current Python project structure and `requirements.txt` pasted by the user.
- Synthetic `data/analytics.json` contents.
- `app/tools/analytics.tools.py` contents.
- Git status and initial commit information shared in the conversation.

### Findings

- Original product vision is an agentic digital experience intelligence system, not only an analytics assistant.
- Target solution has two independent services/repositories: Python AI service and ASP.NET Core enterprise service.
- Seven specialist/orchestrator agent responsibilities are defined, with CMS publishing as a deterministic service.
- Human approval and application-enforced publication controls are mandatory.
- Synthetic analytics dataset and analytics tool were created after the original guide's 26 November status snapshot.
- A small local read-only MCP server was approved as an additional learning milestone.

### Reconciliation actions

- Restored the original business workflow and two-service architecture as the authoritative project intent.
- Reconciled the roadmap with the recovered files and added the introductory MCP slice after the first working analytics agent.
- Documented the difference between intended and actually evidenced implementation.
- Flagged the current analytics module filename (`analytics.tools.py`) and missing product filter for Phase 1 review.

### Verification and limitations

- Dataset, analytics source code, requirements, project tree, and selected Git command outputs were supplied in the conversation.
- The current Python code was not executed independently during this documentation reconciliation.
- Agent execution, pytest results, MCP, FastAPI, .NET integration, mock CMS, and approval workflow remain unverified.
- The reconciled documents were generated as a local download package; they have not been copied into the user's working directory or pushed to GitHub by this process.

### Learning captured

- Keep the product case study, architecture decisions, delivery roadmap, execution procedure, implementation status, and chronological development journal as separate but linked records.
- Treat recovered original documents as the source of project intent; treat current source files and test evidence as the source of implementation status.

### Follow-up

- Review and copy the reconciled documents into the local Python repository.
- Inspect current Git status and commit history before staging or publishing.
- Begin Phase 1 only after reconciling the actual analytics module and tests.


## Entry DJ-002 — Adopt pragmatic Clean Architecture, TDD, and fit-for-purpose engineering

**Date:** 2 December 2026
**Type:** Engineering approach / architectural decisions
**Status:** Accepted and documented; code-level adoption starts in Phase 1.

### Context

The project owner requested that FinEdge follow Clean Architecture and a Test-Driven Development approach, while explicitly avoiding overengineering. The guiding principle is to solve the enterprise problem with the best fit-for-purpose approach, rather than adding complexity to demonstrate engineering capability.

### Decisions

- **D-011:** Apply pragmatic Clean Architecture to the Python AI service, beginning with the Analytics Investigator vertical slice. Separate domain rules, application use case/port, and technology adapters only where the separation has practical value.
- **D-012:** Use TDD for deterministic behaviour. Add characterization tests around known correct existing behaviour before refactoring; use Red → Green → Refactor for new behaviour and defects.
- Keep live LLM calls outside the default unit-test suite. Evaluate agent behaviour using scenarios, structured outputs, and evidence requirements rather than exact prose.
- At the time of DJ-002, the .NET scope was left conditional. This was later clarified by DJ-003 and D-013, which formally adopt pragmatic Clean Architecture for the .NET service as well, with implementation deferred until the .NET phase.

### Engineering philosophy recorded

> Solve the enterprise problem with the best possible approach; do not add complexity to demonstrate engineering capability.

Complexity must earn its place through business value, safety, maintainability, testability, or a required integration seam.

### Implementation impact

Phase 1 now begins by inspecting the local implementation, making the analytics module importable without changing behaviour, and adding characterization tests. The code will then be separated incrementally into domain, application, and infrastructure responsibilities. Product filtering and stronger validation will be implemented test-first.

### Verification and limitations

- Documentation diagrams and implementation steps were updated.
- No source code was changed as part of this documentation update.
- No pytest command or live agent run has been executed as part of this decision.
- The accepted architecture is a target for incremental implementation, not a claim that the current code already follows Clean Architecture.

### Follow-up

- Review the updated ADRs and diagrams.
- Start Phase 1 with a local source/import inspection and characterization tests.
- Update implementation status only when test and refactoring evidence is available.


## Entry DJ-003 — Extend pragmatic Clean Architecture to the .NET service

**Date:** 2 December 2026
**Type:** Architecture decision clarification
**Status:** Accepted and documented; .NET code-level implementation deferred until the .NET integration phase.

### Context

After accepting pragmatic Clean Architecture for the Python AI service, the project owner asked whether the separate ASP.NET Core enterprise service should follow the same principle. The agreed direction is to apply Clean Architecture to both services while adapting the boundaries to each service's responsibilities. The goal is consistency of dependency principles, not identical project structures.

### Decision

- **D-013:** Apply pragmatic Clean Architecture to the ASP.NET Core service. Separate domain approval/publication rules, application use cases and ports, infrastructure adapters, and ASP.NET Core presentation endpoints where the separation is useful.
- **D-012 scope clarification:** TDD applies to deterministic business and application behaviour in both Python and .NET. Agent reasoning remains covered by scenario-based evaluations rather than exact-output unit tests.
- The .NET service independently enforces approval and authorisation before CMS publication. It does not trust an AI agent's statement or the Python service as the authority for a human approval decision.

### Implementation approach

The .NET structure will be introduced when its repository and target SDK are inspected. Begin with approval and publishing rules, the use cases/ports they require, a mock CMS adapter, and ASP.NET Core endpoints. Use folders or separate projects based on actual solution size; do not create one project per layer automatically. The Python service remains a separate service connected through an explicit HTTP contract.

### Verification and limitations

- Architecture and execution documentation now include the .NET Clean Architecture boundary and diagram.
- Roadmap Phase 7 records the .NET implementation and TDD acceptance criteria.
- No .NET source code has been inspected, changed, built, or tested as part of this decision.
- D-013 is accepted as a design decision; implementation remains pending.

### Follow-up

- When Phase 7 begins, inspect the actual .NET repository, solution, target framework, dependencies, and existing code before proposing folder/project changes.
- Add tests before implementing or refactoring deterministic .NET business behaviour.
- Update `IMPLEMENTATION_STATUS.md` only after code and test evidence are available.

## Entry DJ-004 — Confirm TDD test organisation and case-study engineering approach

**Date:** 2 December 2026
**Type:** Engineering approach clarification
**Status:** Documented; implementation evidence pending.

### Context

The project owner asked whether adopting TDD changes the proposed Clean Architecture directory structure and requested that the engineering approach be reflected in the Project Case Study.

### Decisions and clarifications

- TDD does not require a different production-code layout. The Python source boundaries remain `domain`, `application`, `infrastructure`, and agent composition.
- The Phase 1 test layout is explicit: domain/application/adapter unit tests, JSON-repository integration tests, and a separate agent-evaluation area.
- Test filenames are examples for the first Analytics Investigator vertical slice; create each file only when its behaviour is being developed.
- Shared fixtures such as `conftest.py` are deferred until reuse is real and worthwhile.
- The .NET test-project structure will be selected after inspecting the actual .NET solution and target SDK.
- The Project Case Study now describes Clean Architecture and TDD as adopted delivery approaches, while explicitly stating that code-level implementation and evidence are pending. The section will be finalised at project completion with verified examples and evidence.

### Verification and limitations

- Documentation was updated only; no application source code or test suite was changed or executed.
- No claim is made that TDD or Clean Architecture has already been implemented in code.

### Follow-up

- Begin Phase 1 with source inspection and characterization tests.
- Update this journal and implementation status when tests are actually created and executed.
- At project completion, revise the Case Study section using verified implementation and test evidence.
