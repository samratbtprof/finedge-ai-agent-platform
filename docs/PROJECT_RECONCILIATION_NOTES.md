# FinEdge — Project Reconciliation Notes

**Version:** 1.3
**Date:** 2 December 2026
**Purpose:** Explain how the recovered original documents, current files, and later approved additions were reconciled.

## 1. Source-of-truth hierarchy

Use the following hierarchy when sources conflict:

1. **Original case study:** authoritative for business purpose, target capabilities, governance principles, and target architecture.
2. **Original project execution guide:** authoritative for the original setup steps, intended initial implementation sequence, and recorded historical environment outcomes.
3. **Current source files, dataset, and command/test output:** authoritative for what is actually present or verified now.
4. **Approved subsequent project decisions:** additions made after the original documents, including the small read-only MCP learning slice.
5. **Reconciled documentation:** the current navigable baseline that combines the above without upgrading planned work to completed status.

## 2. Material reconciliations

| Topic | Original source | Current evidence / later decision | Reconciled treatment |
|---|---|---|---|
| Project objective | Agentic Digital Experience Intelligence System covering investigation, content recommendations, compliance, approval, and CMS publication | Earlier reconstructed notes focused mainly on analytics investigation | Original end-to-end business objective restored. |
| Service architecture | Python Agents SDK service plus separate ASP.NET Core service and separate repositories | Python repository is the only local repository evidenced in the supplied snapshot | Two-service architecture retained; .NET implementation remains planned/unverified. |
| Initial analytics data | 26 Nov guide says the dataset was the next task and not yet confirmed created | User later supplied `data/analytics.json` with four records | Dataset marked present; original guide's earlier status treated as historical. |
| Analytics tool | Original guide planned `analytics_tools.py` | Actual file shown as `app/tools/analytics.tools.py` | Actual filename recorded; standardise to `analytics_tools.py` in Phase 1 before agent imports. |
| Product filter | Original tool contract calls for product, period, and device | Shared implementation filters period and device, not product | Add product filter or explicitly revise contract in Phase 1. |
| Analytics tests | Original guide describes tests as future work | Validator success was reported, but test files/output were not supplied | Validator marked reported complete; pytest coverage remains unverified. |
| MCP | Not in recovered original case study/guide | User explicitly approved a simple MCP addition | Add as an educational, read-only local stdio slice after first working analytics agent. |
| MCP responsibilities | Not in original scope | Agreed tools are dataset profile and data-quality summary | Keep distinct from native `get_analytics_metrics`; no arbitrary file access or writes. |
| Delivery sequence | Original order moves from first agent to specialist agents/orchestration/adapters/governance/.NET/quality | MCP inserted as a learning milestone | Revised roadmap inserts MCP after Phase 1 and before specialist-agent expansion. |
| Model ID | Original guide names a candidate model but says to confirm API access | Model availability and project access can change | Keep model configurable with `OPENAI_MODEL`; verify access before running. |
| Publishing | Original case study mandates application controls and human approval | No CMS code exists in supplied snapshot | Mock CMS only first; approval gate enforced in deterministic code; production publishing out of scope. |
| Documentation journal | Not separated in the original documents | User adopted reusable journal practice | Add project-specific `DEVELOPMENT_JOURNAL.md`, while keeping the reusable template in the engineering knowledge base. |

## 3. Known current implementation snapshot

- Python project path shared: `D:\SAM_WORK\SAM_WS_Win\ai\FinEdge.AI`.
- Python branch previously shown: `master`.
- Initial commit previously shown: `336823d` (`Initialise FinEdge AI project`).
- No Git remote was shown in the earlier `git remote -v` output.
- `.env` and `.venv/` were shown ignored by `.gitignore` and not listed as tracked files in the supplied checks.
- `requirements.txt` contains `openai-agents`, `fastapi`, `uvicorn[standard]`, `python-dotenv`, `pydantic`, `httpx`, and `pytest`.
- `data/analytics.json` contains four synthetic records across September/October 2026 and mobile/desktop.
- `app/tools/analytics.tools.py` contains a deterministic analytics function and a function-tool wrapper.
- `app/agents/` contained only `__init__.py` in the supplied structure; no agent definition was shown.
- `tests/` existed but no test files were shown.

These are based on information supplied by the user. They are not a fresh scan of the local disk.

## 4. Documentation roles

| Document | Purpose |
|---|---|
| `README.md` | Short project landing page and navigation |
| `PROJECT_CASE_STUDY.md` | Business problem, target capabilities, architecture, governance, and success criteria |
| `ARCHITECTURE_AND_DECISIONS.md` | Enduring design choices and rationale (ADRs) |
| `ROADMAP.md` | Delivery phases, sequence, and exit criteria |
| `PROJECT_EXECUTION_GUIDE.md` | Commands, files, run steps, tests, and reproducible implementation procedure |
| `IMPLEMENTATION_STATUS.md` | Present/complete/pending state with evidence levels |
| `BASIC_MCP_INTEGRATION_PLAN.md` | Narrow MCP scope, security boundaries, implementation steps, and acceptance criteria |
| `DEVELOPMENT_JOURNAL.md` | Chronological account of actual work, hurdles, fixes, verification, and learning |
| `REPOSITORY_PUBLISHING.md` | Git safety and documentation publishing procedure |

## 5. Items not to assume

- Do not assume an Analytics Investigator agent exists; no implementation was shown.
- Do not assume the validator is equivalent to a pytest suite; its source and full output were not supplied.
- Do not assume MCP is installed or working.
- Do not assume FastAPI endpoints or a .NET service are implemented.
- Do not assume a mock CMS, human approval flow, audit trail, or Sitecore adapter exists.
- Do not assume synthetic trends prove causation or business impact.
- Do not publish the public repository until Git history and secret handling have been checked.


## 6. Engineering approach update — 2 December 2026

After the original project documents were reconciled, the project owner approved two additional engineering decisions:

- **D-011 — Pragmatic Clean Architecture:** apply domain/application/infrastructure separation to the Python service incrementally, beginning with analytics. Do not create speculative layers or frameworks.
- **D-012 — TDD across both services:** add characterization tests before refactoring existing behaviour, then use Red → Green → Refactor for new deterministic behaviour in Python and .NET. Use separate scenario-based evaluations for LLM agent behaviour.
- **D-013 — Pragmatic Clean Architecture for .NET:** apply domain/application/infrastructure/presentation separation to the ASP.NET Core service, shaped around approval, publishing, CMS, and Python HTTP integration. Implementation is deferred until the .NET phase.

The project also adopts the guiding philosophy: solve the business problem with the simplest reliable approach that meets business, security, operational, and testing needs. Architecture complexity must have a concrete reason.

These are accepted design and process decisions, not completed implementation. D-011 begins to be applied in Python Phase 1; D-013 is applied when the .NET service phase begins; D-012 governs deterministic behaviour in both services. No code was changed merely by updating the documentation. See `ARCHITECTURE_AND_DECISIONS.md`, `ROADMAP.md`, `PROJECT_EXECUTION_GUIDE.md`, and `IMPLEMENTATION_STATUS.md`.

## 7. TDD and test-structure clarification — 2 December 2026

The project owner asked whether adopting TDD changes the previously proposed Clean Architecture directory structure. The reconciled answer is that **TDD does not require a different production-code structure**. The Python `app/` boundaries remain domain, application, infrastructure, and agent composition. TDD changes the sequence of work: characterize existing behaviour before refactoring, then write a focused failing test before implementing each new deterministic behaviour.

The Phase 1 test layout is now explicit: domain/application/adapter unit tests, JSON-repository integration tests, and a separate agent-evaluation module. The agent-evaluation file is deliberately named so it is not collected by pytest's default `test_*.py` discovery; it is run explicitly. No shared fixture module or additional test framework is introduced until a concrete need appears. The .NET test-project structure remains deferred until the actual .NET solution and SDK are inspected.

The Project Case Study now contains an engineering-approach subsection describing the adopted Clean Architecture and TDD approach in future/ongoing terms. It explicitly says that the section must be finalised at project completion using verified implementation examples and test evidence.
