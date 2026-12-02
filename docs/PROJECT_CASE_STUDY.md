# FinEdge — Agentic Digital Experience Intelligence System

**Document type:** Project case study
**Version:** 1.1 (engineering approach added; final evidence update pending)
**Baseline date:** 2 December 2026
**Project status:** Design and environment setup established; implementation and end-to-end validation remain in progress.

## 1. Executive summary

FinEdge is a proposed enterprise-style agentic application for a financial-services organisation. It investigates a decline in digital loan-application conversion, diagnoses possible journey friction from analytics and customer-journey evidence, proposes content improvements, checks generated content against compliance policies, and routes approved changes through a controlled CMS publishing service.

The project uses the OpenAI Agents SDK with Python for agent definitions and workflow execution. A separate ASP.NET Core service provides enterprise-facing business APIs, approval endpoints, and CMS integration. The first implementation uses synthetic JSON data and a mock CMS. Real analytics, compliance repositories, and Sitecore integration are later adapters, not assumptions about the initial build.

**Key design principle:** Agents reason, analyse, and recommend. Application code enforces authorisation, policy rules, approval state, audit records, and publication permissions. A model response alone must never authorise a production publishing action.

### 1.1 Engineering approach and delivery philosophy

The agreed engineering approach for FinEdge is to use **pragmatic Clean Architecture** across both application services: the Python AI service (D-011) and the separate ASP.NET Core enterprise service (D-013). Each service will keep business rules and application use cases independent of external frameworks and infrastructure where that separation provides practical value. The two services will retain technology-appropriate structures and communicate through explicit HTTP contracts; they will not be forced into identical project layouts.

**Test-Driven Development (TDD)** (D-012) will be applied to deterministic business rules and application behaviour in both services. Existing functionality will first be protected with characterization tests before refactoring. New deterministic behaviour will follow the Red → Green → Refactor cycle. AI agent behaviour will be assessed through scenario-based evaluations for evidence use, factual consistency, completeness, and policy adherence, rather than brittle exact-wording tests.

The delivery philosophy is fit-for-purpose engineering: introduce only the complexity justified by business value, safety, maintainability, testability, or a real integration need. The project prioritises reliable business outcomes and incremental delivery over architectural exhibition.

**Status of this approach:** These practices have been adopted as project decisions, but code-level implementation and verification are still pending. This section will be finalised at project completion with concrete examples, test evidence, and lessons from both services; it must not be read as a claim that Clean Architecture or TDD has already been fully implemented.

## 2. Project at a glance

| Dimension | Decision |
|---|---|
| Business domain | Financial services; personal-loan digital acquisition journey |
| Primary problem | Identify and address factors associated with application-conversion decline |
| AI pattern | Manager-led multi-agent system with parallel analysis, sequential drafting, conditional review, and human approval |
| AI framework | OpenAI Agents SDK for Python |
| Python service | FastAPI service hosting agent workflows |
| Enterprise integration | Separate ASP.NET Core / C# API and CMS adapter; independent Git repository |
| Initial data | Synthetic JSON analytics, journey, CMS, and compliance fixtures as each phase is built |
| Initial publishing | Mock CMS only; human approval required |
| Target outcome | Auditable recommendations and controlled content updates; impact measured later with experiments/analytics |

## 3. Problem definition

### 3.1 Business context

A financial institution operates a website and mobile application offering products such as personal loans. Customers move through product-information pages and an application funnel. Marketing, product, engineering, content, and compliance teams each hold part of the information required to understand and improve the experience.

Analytics teams can see where conversion declines but may not know why. Digital product teams need to connect funnel data with device, page-performance, and form-friction signals. Content teams need evidence before rewriting customer-facing messages. Compliance teams must ensure proposed copy is accurate, appropriately qualified, and consistent with approved policy. Publishing teams need approvals, traceability, and a safe boundary before changes reach a live CMS.

### 3.2 Problem statement

How might a financial-services organisation use a coordinated set of AI agents to investigate digital conversion problems, develop evidence-backed content improvements, validate those improvements against compliance requirements, and prepare approved changes for controlled publication?

### 3.3 Example business scenario

The bank observes lower personal-loan application conversion in October 2026 than in September 2026. FinEdge receives a request to investigate the decline. It retrieves synthetic funnel metrics, compares mobile and desktop performance, reviews journey evidence and existing page content, and prepares a recommendation.

The system must distinguish observed facts from hypotheses. Correlation between performance signals and conversion does not by itself prove causation.

## 4. Illustrative baseline metrics

The following figures are calculated from the supplied synthetic `data/analytics.json` fixture. They are test inputs, not real bank data.

| Metric | September 2026 | October 2026 | Interpretation |
|---|---:|---:|---|
| Sessions | 12,000 | 13,500 | Traffic increased 12.5% |
| Application starts | 3,600 | 3,150 | Starts decreased 12.5% |
| Completed applications | 1,440 | 1,125 | Completions decreased 21.9% |
| Session-to-completion conversion | 12.00% | 8.33% | Down 3.67 percentage points; approximately 30.6% relative decline |
| Mobile average page load | 2.1 sec | 4.8 sec | Material deterioration in this synthetic sample |
| Mobile form-error rate | 8.0% | 19.0% | Material deterioration in this synthetic sample |
| Desktop average page load | 1.6 sec | 1.7 sec | Broadly stable |
| Desktop form-error rate | 5.0% | 5.5% | Broadly stable |

Additional segment observation:

- Desktop completion per application start is 50% in both periods.
- Mobile completion per application start is 35% in September and 25% in October.
- The mobile signals merit investigation, but do not establish that page speed or form errors caused the conversion decline.

Conversion definitions:

- Session-to-completion conversion = `applications_completed / sessions * 100`.
- Start-to-completion rate = `applications_completed / application_starts * 100`.

## 5. Proposed modular solution

The Master Orchestrator owns task planning, delegation, aggregation, and routing. Specialist agents return bounded outputs that can be validated, stored, and passed to the next stage.

| Module / agent | Responsibility | Inputs | Expected output |
|---|---|---|---|
| Master Orchestrator | Plans investigation, delegates specialist work, manages workflow state, and routes results | Business request and workflow state | Execution plan, delegated tasks, consolidated result |
| Analytics Investigator | Compares traffic, starts, completions, conversion, and device-level metrics | Analytics dataset and time window | Quantified findings and anomalies |
| Journey Analyst | Examines funnel steps, abandonment points, event sequences, and friction signals | Journey events and segment data | Journey-friction analysis and hypotheses |
| Content Strategist | Reviews current page content against evidence and recommends message/structure changes | Analytics/journey findings and CMS content | Evidence-based content brief |
| Content Generator | Creates alternative page copy, headlines, explanations, and calls to action | Approved brief and brand rules | Draft variants with rationale |
| Compliance Reviewer | Checks draft statements against approved policy and required disclosures | Draft content and compliance rules | Pass/fail, cited rules, and required changes |
| Quality Evaluator | Checks evidence traceability, completeness, internal consistency, and acceptance criteria | Findings and review results | Quality assessment, issues, and final recommendation |
| CMS Publishing Service | Performs a deterministic, authorised CMS write after approval | Approved content version and authorisation | CMS response, version/ID, and audit event |

The CMS Publishing Service is deterministic application code, not an AI agent.

## 6. Architecture

### 6.1 Two application layers

**Python AI service**

- OpenAI Agents SDK: agent definitions, tools, orchestration, and tracing.
- FastAPI and Uvicorn: workflow HTTP endpoints.
- Pydantic: validated request, tool, and agent-output contracts.
- Python application workflow code: workflow state, retry limits, approval sequencing, and controlled side effects.

**.NET enterprise service**

- ASP.NET Core / C# business APIs.
- Approval endpoints and authorisation boundary.
- CMS abstraction and initial mock CMS adapter.
- Future Sitecore adapter behind a stable interface.

The services are maintained in separate Git repositories and communicate over HTTP APIs. The .NET repository's exact local path and URL remain to be recorded.

### 6.2 Data and integration layers

- Synthetic JSON fixtures first: analytics, customer journey, CMS content, and compliance rules.
- Read-only analytics and journey tools.
- Local compliance-rule retrieval and deterministic validation where appropriate.
- Recommendation persistence initially via a local file or simple store; PostgreSQL may be introduced later if justified.
- Mock CMS first; Sitecore integration later.

### 6.3 Architecture diagram

```mermaid
flowchart TD
    U[Business user / investigation request] --> O[Master Orchestrator - Python]
    O --> A[Analytics Investigator]
    O --> J[Journey Analyst]
    O --> C[CMS content reader]
    A --> M[Evidence aggregation]
    J --> M
    C --> M
    M --> S[Content Strategist]
    S --> G[Content Generator]
    G --> R[Compliance Reviewer]
    R -->|Fail: bounded revision loop| G
    R -->|Pass| Q[Quality Evaluator]
    Q --> H[Human approval]
    H -->|Approve| N[ASP.NET Core approval/business API]
    N --> P[Mock CMS / later Sitecore adapter]
    P --> X[Audit and execution report]
```

### 6.4 Approved MCP learning addition

A small local, read-only MCP server is included as an educational extension. The initial tools are expected to be:

- `get_dataset_profile`: metadata, reporting periods, products, devices, and record count.
- `get_data_quality_summary`: required-field, type, period, duplicate-segment, and basic range checks.

This MCP server supplements the native Agents SDK function tool for KPI retrieval. It does not replace business APIs or become a CMS publishing interface. It must not expose arbitrary file access or write operations. Its transport and SDK versions will be verified during implementation; local stdio is the proposed simplest transport.

## 7. Agentic orchestration

The initial orchestration pattern is manager-led. The orchestrator controls the end-to-end business workflow rather than allowing open-ended group conversation between agents. This makes routing, retries, approval, and auditability explicit.

Planned sequence:

1. Receive a business request and establish reporting window, product, and scope.
2. Run Analytics Investigator and Journey Analyst in parallel when their source inputs are independent.
3. Aggregate findings and retain source metrics, definitions, and uncertainty.
4. Ask Content Strategist to create an evidence-backed improvement brief.
5. Ask Content Generator to draft one or more variants from the brief.
6. Run Compliance Reviewer. If the draft fails, return structured feedback for revision with a bounded retry limit.
7. Run Quality Evaluator after compliance passes; require traceable evidence and completeness.
8. Pause for an authorised human to approve, reject, or request changes.
9. Only after approval, invoke deterministic application code to publish the approved version through the CMS adapter.
10. Record run IDs, agent outputs, tool invocations, approval decisions, content version, CMS result, and audit events.

The exact use of agent-as-tool, handoffs, and explicit workflow code will be selected through working prototypes and tests. Application code owns durable business state and side-effect sequencing.

## 8. Tools and data contracts

| Tool / capability | Initial implementation | Later integration |
|---|---|---|
| `get_analytics_metrics` | Read/filter `analytics.json` and compute deterministic KPIs | Analytics platform / warehouse API |
| `get_customer_journey` | Read synthetic journey events from JSON | Digital analytics / event platform |
| `get_cms_content` | Read local sample content | CMS read API / Sitecore adapter |
| `search_compliance_rules` | Retrieve sample rules from local JSON | Approved policy repository / retrieval service |
| `validate_content` | Deterministic rule checks plus reviewer analysis | Versioned compliance rules and governance service |
| `save_recommendation` | Write structured recommendation locally | PostgreSQL or business service |
| `publish_content` | Mock publication only, gated by application approval state | Sitecore publishing API with service identity and audit log |
| MCP dataset profile | Read-only local fixture metadata | Reusable governed data-inspection service |
| MCP data-quality summary | Read-only quality report over local fixture | Reusable data-quality service |

Suggested structured outputs:

- `AnalyticsFinding`: period, segment, metric, baseline, comparison, change, evidence reference, and limitations.
- `JourneyFinding`: step, event counts, abandonment rate, segment, observed friction, and hypothesis.
- `ContentRecommendation`: page identifier, issue, evidence, proposed change, and expected measurement.
- `ComplianceReview`: status, policy references, flagged text, reason, and required remediation.
- `ApprovalRecord`: approver, decision, timestamp, content version, and comments.

## 9. Governance, safety, and reliability

| Control | Design requirement |
|---|---|
| Least privilege | Each tool exposes only the specific read/write capability needed by its caller. |
| Human approval | Publishing remains blocked until an authorised approval record exists. |
| No model-only enforcement | Compliance, access control, and publication permissions are enforced in deterministic application code. |
| Bounded retries | Compliance revision loops have a configured maximum; unresolved cases stop for human review. |
| Evidence traceability | Every material recommendation points to metrics, events, or policy rules supporting it. |
| Data minimisation | Initial fixtures contain no real customer personal or financial information. |
| Secret handling | API keys are stored in environment variables or a secret manager, never in source control. |
| Auditability | Record run IDs, tool invocations, outputs, approval decisions, and CMS version IDs. |
| Failure handling | Timeouts, invalid outputs, missing data, and model/API errors return explicit failure states. |
| Publication safety | Initial publishing is mock-only; no production CMS credentials or autonomous production publishing. |

FinEdge is not a credit-decision, eligibility, underwriting, or loan-approval system.

## 10. Success criteria

| Area | Acceptance criterion |
|---|---|
| Data correctness | Totals, conversion rates, and segment comparisons match deterministic test calculations. |
| Agent usefulness | Findings distinguish observed facts from hypotheses and cite supporting data. |
| Orchestration | Independent agents run in parallel; downstream stages receive validated outputs; failures route predictably. |
| Compliance | A failing draft is revised within a bounded limit or stopped; a passing draft proceeds to quality review. |
| Approval | CMS publish operation cannot succeed without a valid approval record. |
| Audit | A completed run can be reconstructed from stored events and outputs. |
| Integration | .NET API can submit a request to the Python agent service and receive a structured response. |
| Business impact | Later controlled experiments assess approved content changes against conversion and guardrail metrics. |

## 11. Assumptions and open decisions

- Initial data is synthetic; no real bank analytics or customer data is used in the first build.
- The first CMS is a mock adapter; Sitecore integration is later.
- Python and C# projects live in separate root folders and use separate Git repositories; they communicate over HTTP APIs.
- Python 3.14.6 was recorded as verified in the learner environment; package compatibility must be rechecked as dependencies evolve.
- The model ID is configured using `OPENAI_MODEL` and must be confirmed as enabled for the API project before execution. ChatGPT subscription access does not imply API credits.
- The exact orchestration mix is selected after prototype and test results.
- The simple read-only MCP extension is included for learning and does not replace native tools.
- The exact .NET repository path, API contract, and CMS mock design remain to be documented during their implementation phases.
- No production outcome or conversion improvement has been measured. Synthetic conversion shifts are not evidence that agent recommendations improve conversion.
