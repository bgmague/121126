# DATA_READINESS: Project Direction

Owner: [owner]. Date: 2026-12-15. Source: the agent scoping assessment (four rounds), completed 2026-12-12.

## Bottom Line

DATA_READINESS is how developers and the EDW team find, map and track the data that Cockpit agents need.

Today it answers questions well. The next phase makes it the place where mapping work actually gets done:
1. A developer brings a source field, an extract or a business golden prompt and gets a trustworthy EDW mapping.
2. Fields that are not in EDW go through a clear hand-off to the EDW team.
3. The team's confirmed mappings flow back in and make the tool smarter over time.
4. Status is visible without the Excel tracker.

The first proof point is **extract → mapping**, measured by mapping accuracy (target: 70% top-match
agreement with the team's existing mappings) and by adoption.

---

## 1. Assessment Responses

Responses are recorded as given.

### Round 1: Program Level

| Question | Response |
|---|---|
| What is the main outcome the Data Readiness and Data Scoping agents should deliver for the program? | Combination of the above, ranked in priority by faster agent build, self service, governance, replace excel |
| Who should be using these two agents day to day? | The data readiness will be used across the board but the priority is developers then the edw team then the other two |
| How will you know the agents are succeeding? | Mapping accuracy and adoption we want this tool to be easy to use and simply interface in a capacity where we can show it off (on the brink of getting shut down or replaced due to feedback) |
| What is the biggest gap you feel today, even though the agents work well? | Mapping first, limited viz and excel is messy, agentic work is constantly changing and hard to keep excel in line with requirements from edw team and developers |

### Round 2: Data Readiness

| Question | Response |
|---|---|
| Where should mapping help live? | In Data Readiness |
| What should a user be able to hand Data Readiness for mapping? | One field name, an attached extract, a Data ID, a whole agent, and golden prompts a developer receives from business (that is the starting point) and essentially from there they work to identify what is relevant vs irrelevant |
| Which visual should Data Readiness lead with? | Mapping confidence table |
| What should Data Readiness do when a field is not in EDW? | Propose closest matches to a certain degree. We don't want to just send the user down a rabbit hole. Needs to get to the proper channel in the best way possible while always providing accurate and trustable utility to the users. If there's a close match, give them that option. If the match isn't what they need maybe it needs to be mapped and we need to get it integrated (BRD can be skipped and handled by data scoping for edw team after they identify all the source fields and confirm their mapping check) |

### Round 3: Data Scoping

| Question | Response |
|---|---|
| How should writes to the tracker work? | Cockpit actions |
| Which hand-offs should Data Scoping own once mapping is confirmed? | EDW team request, status updates, extract requests, build version planning |
| Where does a developer start when the business sends golden prompts? | Not sure yet |
| What format do you want for status visibility (leads, EDW team)? | Chat answers + charts, radar alerts, dashboard pins |

### Round 4: Trainer and Governance

| Question | Response |
|---|---|
| What role should the trainer pipeline play now that mapping moves into Data Readiness? | It will be both (feed the agent and accuracy benchmark) but not too hard scoped. Mostly as our in-project development toolkit. So when we identify new data sources or are looking to just do some data training or research then we can do so. It's more of our data-in-the-flow utility tool to help with the overall project that I will use. |
| Who confirms a mapping before it counts as correct in the tracker? | Developer identifies new data source and why it is needed from the business or what they use it for. If they can't find it in our tool or EDW, it is handed off to the EDW team for mapping where they deep dive and try to find it if it's available, and when they identify the source they can upload the data and do all the work natively in our tool so our agent can gain that insight and metadata of how they map so we can enhance our tool. |
| When users attach an extract for mapping, what may the agent read? | It can read and understand the data; there are no caps since it's in GovCloud and an approved model. (Approval reference: [record here]) |
| What should the first showcase demonstrate? | Extract → mapping |

---

## 2. Overall Direction

### What We Are Building

One governed workspace in AI Cockpit where data requirements for agents move from "the business
asked for this" to "it is mapped, built and ready in EDW". Two agents share the work:

| Agent | Role | Owns |
|---|---|---|
| **Data Readiness** | The EDW expert | Where data lives, what it means, how it is built, whether it is ready, and proposing mappings from source fields, extracts and (later) golden prompts |
| **Data Scoping** | The tracker and workflow | What is tracked for each agent, its status, and the hand-offs: EDW team requests, status updates, extract requests and build version planning, recorded through Cockpit actions |
| **Trainer toolkit** | The in-project utility (not a Cockpit agent) | Researching new data sources, building training material from mapping documents, and benchmarking mapping accuracy |

### Program Priorities (in Order)

1. **Faster agent builds.** Developers get to the right EDW data in minutes, not through spreadsheets and back-and-forth.
2. **Self-service.** Developers and the EDW team can answer their own data questions without an expert in the loop.
3. **Governance.** Every answer is grounded in the catalog, carries its source and as-of date, and runs under the caller's own access. Mappings are confirmed by the people accountable for them.
4. **Replace Excel.** The tracker moves into the tool, so it stays in line with what developers and the EDW team are doing as agent work keeps changing.

### Users (in Priority Order)

1. **Agent developers.** They start from business golden prompts, identify the data needed, and map it.
2. **EDW team.** They take the fields that are not in EDW, find and confirm the source, and do the mapping work natively in the tool.
3. **Data scoping and business analysts, and managers and leads.** They track status and plan builds.

### Definition of Success

| Measure | How We Show It |
|---|---|
| **Mapping accuracy** | Top-match agreement with the team's existing mappings in DATA_DICTIONARY. Target **70%** for the showcase. Measured by `notebooks/map_fields_benchmark.py`. |
| **Adoption** | Developers and the EDW team use it as their first stop. Baseline: [current usage]. Target: [usage target]. |
| **Easy to use** | One question or one attached file gets an answer with a clear status chart and a confidence table, without needing to know how the catalog is built. |
| **Showcase-ready** | A live extract → mapping demo that an EDW team member grades column by column. |

### Guiding Principles

- **Accurate and trustworthy first.** Status and confidence come from catalog evidence, not model judgment. The tool never presents a weak match as found.
- **No rabbit holes.** Offer a close match only when it plausibly fits, labelled "Close match, verify before use". Otherwise, route to the right channel.
- **Proper channel over BRDs.** Fields that are not in EDW go to the EDW team through Data Scoping. The BRD step is handled there after the EDW team confirms the mapping.
- **The tool learns from the team.** EDW team mapping work done in the tool feeds back into the agent's knowledge.
- **Work stays in Snowflake.** Local compute is only for landing raw files. Everything after that runs against EDW tables.
- **Compliance.** FedRAMP High, ITAR, EAR and CUI constraints apply. Extract content is read only through the approved GovCloud model.

---

## 3. Intended Enhancements and What Each Achieves

### End-to-End Flow (Target State)

1. **Business** sends golden prompts to a developer.
2. **Developer** works out the data needed and asks Data Readiness, by source field, extract, Data ID, whole agent or golden prompt.
3. **Data Readiness** returns, for each field, one of three results:
   - Mapped or Likely: ready to use.
   - Close match, verify before use: offered when it plausibly fits.
   - Needs mapping: goes to step 4.
4. **Data Scoping** records the requirement and sends an EDW team request (Cockpit action).
5. **EDW team** finds the source, uploads data and maps it natively in the tool.
6. **Confirmed mappings** feed back into the agent's knowledge.
7. **Status** reaches leads and the team through chat with charts, radar alerts and dashboard pins.

### Build Order

| Step | Enhancement | Agent | What It Achieves | Priority It Serves | State |
|---|---|---|---|---|---|
| **1** | **Extract → mapping** (`map_fields`): attach a CSV or Excel extract, or list fields, and get a status for each column with confidence, evidence and EDW view and column. Leads with a status chart and the mapping confidence table. Includes an accuracy benchmark against the team's existing mappings. | Data Readiness | The showcase. It closes the top gap (mapping) and the visual gap, with a measurable accuracy figure. | Faster builds, self-service | Built (3.2.0); DSS testing pending |
| **2** | **Golden prompts and Data ID inputs:** start from the business's golden prompts or a tracked Data ID or agent. Sort relevant fields from irrelevant ones, then map them. | Data Readiness | Matches how developers actually start. One request covers a whole agent's data needs. | Faster builds, self-service | Planned |
| **3** | **Tracker writes through Cockpit actions:** record requirements and mappings, update status, request extracts, plan build versions. | Data Scoping | Replaces the Excel tracker with a governed, audited record that stays current. | Replace Excel, governance | Planned |
| **4** | **EDW team confirmation loop:** Needs mapping fields go to the EDW team; they confirm sources and map in the tool; confirmed mappings feed back into the agent, adding a "team agrees" signal. | Both, plus the trainer toolkit | The tool improves with every mapping the team does. Accountability for what counts as correct. | Governance, accuracy | Planned |
| **5** | **Status visibility:** radar alerts and dashboard pins for leads and the EDW team, alongside chat answers with charts. | Data Scoping | Leads see progress and blockers without asking. Needs an owner ID column on the tracker. | Adoption, governance | Planned |

### Supporting Work Already Done

| Item | What It Achieves |
|---|---|
| Chunked `EDW_RAW` load, with Snowflake-side filtering in the trainer | Large mapping-document volumes land and process without running out of memory |
| `EDW_CATALOG` load recipe fix | Text columns are no longer created as FLOAT, so glossary, comment and security text can reach the agent |
| Registry routing updates | Mapping questions go to Data Readiness; tracker questions go to Data Scoping |

## 4. Open Decisions

| Decision | Status |
|---|---|
| Where a developer starts with golden prompts: Data Readiness first, Data Scoping first, or one guided flow | Not sure yet; decide before step 2 |
| Adoption baseline and target | [to set] |
| Showcase date and audience | [date], [audience] |
| GovCloud LLM Mesh approval reference for extract content | [record] |
| Owner ID column on the tracker, for alerts and pins | Needed before step 5 |
