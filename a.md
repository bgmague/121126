## What This Project Does

This project supports Cockpit developers and the EDW team as they move from a business data need to trusted EDW data that can be used in an agent.

The project has two Cockpit capabilities and one internal toolkit:

- **Data Readiness** is the EDW discovery and readiness capability. It helps users find trusted EDW data, understand definitions and lineage, assess readiness, and, when needed, get assisted mapping from source inputs such as fields, extracts, Data IDs or requirements into likely EDW targets.
- **Data Scoping** is the workflow and status capability. It tracks requirements, records mapping and readiness work, routes EDW team requests, and shows progress from identified need to confirmed delivery.
- **Trainer toolkit** is an internal development utility. It is used to research new data sources, prepare mapping and training material, and benchmark mapping accuracy.

## Product Positioning

The project is **discovery-first with assisted mapping**.

That means **Data Readiness** starts by helping a user discover and understand EDW data that already exists:
- what data is available
- what a field or object means
- how it is built
- whether it is ready to use
- where it should be used

When the user starts from something outside EDW, such as a source field, extract column, Data ID or requirement, Data Readiness can also provide **assisted mapping**:
- suggest likely EDW matches
- show evidence and confidence for each suggestion
- distinguish trusted matches from close matches that need verification
- make clear when a field still needs EDW-team review

Data Readiness does not present a weak match as found. If current EDW knowledge does not support a confident answer, the next step moves to **Data Scoping**, which owns the governed workflow and status tracking for follow-up work.

## Why This Split Exists

The two capabilities serve different jobs:

- **Data Readiness** answers discovery and readiness questions, and helps users connect outside inputs to likely EDW targets.
- **Data Scoping** owns the governed workflow once work needs to be tracked, assigned, updated or handed off.

This split keeps discovery fast and self-service while preserving a clear system of record for unresolved mapping work, EDW requests and delivery status.

## Primary Users

In priority order, the project serves:

1. **Agent developers**, who start from business requirements and need to find the right EDW data quickly.
2. **EDW team members**, who confirm sources, resolve unmapped needs and improve the quality of mappings over time.
3. **Data scoping analysts, managers and leads**, who need visibility into status, blockers and planned delivery.

## Current and Planned Use

Today, the strongest fit for the project is helping users:
- find EDW fields and objects
- inspect field meaning, lineage and readiness
- compare likely matches for a source field or column
- identify when a need is already covered versus when it still needs follow-up

Planned enhancements extend that same model:
- assisted mapping from attached extracts
- mapping from Data IDs, agents and later business golden prompts
- governed hand-offs and tracker updates through Cockpit actions
- broader status visibility through chat, charts, radar alerts and dashboard pins

## Success Measures

The project is intended to improve:
- **speed**: developers reach the right EDW data faster
- **self-service**: developers and the EDW team answer more questions without manual back-and-forth
- **governance**: answers stay grounded in EDW metadata and confirmed workflow
- **tracker quality**: tracked work reflects what the team is actually doing
- **mapping quality**: assisted mapping improves against known team mappings over time

For the first showcase, the proof point is **extract to mapping**, measured by top-match agreement against the team’s existing mappings and reviewed column by column by the EDW team.
