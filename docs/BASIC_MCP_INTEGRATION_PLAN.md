# FinEdge — Basic MCP Integration Plan

**Version:** 1.0 (reconciled)
**Status:** Approved for implementation in Roadmap Phase 2; not yet implemented.
**Purpose:** Add one small, safe MCP integration as a learning slice without expanding FinEdge's scope unnecessarily.

## 1. Why MCP is included

FinEdge already has an Agents SDK function tool for deterministic analytics retrieval. A small MCP addition will demonstrate a different integration pattern: an agent runtime acting as an MCP client that discovers and calls capabilities exposed by a separate MCP server.

This is an educational extension. It is not intended to move every Python function into MCP or replace the enterprise HTTP API.

## 2. Selected scope

Implement one local, read-only MCP server with two tools:

| MCP tool | Responsibility | Example response content |
|---|---|---|
| `get_dataset_profile` | Describe the known analytics fixture | Dataset name, description, currency, periods, products, devices, record count, available fields |
| `get_data_quality_summary` | Report basic fixture-quality checks | Missing required fields, invalid periods/devices, invalid numeric values, impossible metric relationships, duplicate segment keys, warnings, and error counts |

The tools must return structured, bounded results. They must not return secrets or expose unrestricted filesystem access.

## 3. What remains a native function tool

Keep `get_analytics_metrics` in the Python application as an Agents SDK function tool. It performs the core deterministic KPI retrieval and calculation for the Analytics Investigator.

The MCP tools have separate responsibilities—dataset discovery/profile and data-quality inspection. Avoid providing the same operation through both interfaces without a concrete requirement.

## 4. Proposed topology

```mermaid
flowchart TD
    U[User request] --> A[OpenAI Agent - Python]
    A -->|Native function tool| F[get_analytics_metrics]
    F --> J[(analytics.json)]
    A <-->|MCP client / stdio| M[Local MCP server process]
    M -->|Read-only, fixed fixture| J
    M --> P[get_dataset_profile]
    M --> Q[get_data_quality_summary]
```

Proposed transport: local stdio. The Agents SDK launches the MCP server as a subprocess through its MCP client integration. There is no need to introduce a network port for this introductory exercise.

## 5. Suggested project structure

Add this structure only when Phase 2 begins:

```text
FinEdge.AI/
├── app/
│   ├── agents/
│   ├── tools/
│   └── ...
├── mcp_server/
│   ├── __init__.py
│   └── server.py
├── data/
│   └── analytics.json
└── tests/
    ├── test_mcp_dataset_profile.py
    └── test_mcp_data_quality.py
```

Exact filenames and package boundaries can be adjusted to fit the installed MCP SDK and the application's import conventions.

## 6. Security and operational constraints

- Read-only tools only; no write, delete, publish, or arbitrary command execution capability.
- The server reads only the known analytics fixture resolved from the project location.
- Do not let the MCP caller supply an arbitrary filesystem path.
- Validate JSON structure and report quality findings without modifying the fixture.
- Return a predictable schema and bounded output size.
- Do not expose `.env`, API keys, `.venv`, or other files.
- Fail closed when the fixture is missing or malformed; return a clear error rather than searching other paths.
- Use a fixed local command and controlled process environment when starting the server.
- Test server startup, tool discovery, tool invocation, timeout, malformed data, and shutdown.

## 7. Version compatibility gate

Before adding dependencies:

1. Record the exact Python version from the active `.venv`.
2. Record the installed `openai-agents` version.
3. Check the official MCP Python SDK version and compatibility with Python 3.14.6 and the installed Agents SDK.
4. Select and pin compatible versions in the dependency file (or a lock file if introduced).
5. Run a minimal MCP server/client smoke test before adding tools to the main agent.

Do not assume compatibility based only on package names or unpinned latest releases.

## 8. Implementation sequence

1. Add the MCP SDK dependency after the compatibility gate.
2. Create a minimal stdio MCP server with no tools and prove it starts/stops.
3. Add `get_dataset_profile` and unit-test its response.
4. Add `get_data_quality_summary` and unit-test each validation rule.
5. Connect the Agents SDK MCP client to the local server.
6. Verify tool discovery and call each MCP tool through the agent runtime.
7. Confirm that the native analytics function tool still works and remains the source for KPI calculations.
8. Add failure tests for server-not-found, invalid JSON, missing fixture, timeout, and invalid output.
9. Record exact versions, test commands, outcomes, and lessons in the implementation status and development journal.

## 9. Acceptance criteria

- Agent runtime discovers the two MCP tools.
- Both tools return validated, bounded structured results.
- Server is read-only and cannot access arbitrary paths.
- Malformed or missing dataset produces an explicit safe error.
- MCP server can be started and shut down reliably by the client.
- Existing analytics tool tests remain green.
- No production CMS or approval capability is exposed through MCP.

## 10. References

Use the official OpenAI Agents SDK and MCP Python SDK documentation during implementation. Record the exact documentation URLs and package versions consulted in the development journal when the implementation is performed. Compatibility must be verified against the actual environment rather than assumed from this plan.
