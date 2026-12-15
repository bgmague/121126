# Cockpit developer context

Exported 2026-12-15 from the Workbench Docs tab. Each guide below starts at its own top-level heading.

| Guide | Version | Covers |
|---|---|---|
| Getting Started: Your First Sub-Agent | v84 | From a working agent in Dataiku to a registered sub-agent in AI Cockpit |
| The Agent Class | v65 | Declare a capability and inherit its doors · what runs, in order |
| Creating a Report | v34 | From a spreadsheet request to a live download · the ordered walkthrough |
| Creating a Radar Alert | v42 | From a finding a buyer needs to see to an alert on their radar · the ordered walkthrough |
| Creating an Action | v26 | From an idea to a live write · the ordered walkthrough |
| Blocks | v44 | Every block a capability can emit · the complete catalogue |
| Email Blocks | v9 | A draft that the user sends · what it does and does not do |
| Suggested Questions | v15 | What the suggestions block is · how your agent uses it |
| Reading Attached Files | v5 | Reading the files users attach · with or without CockpitAgent |
| The Agent Reply (contract 2.0) | v30 | Findings, data with lineage, items and a trace · the second answer format |
| Agent Memory | v8 | What AI Cockpit remembers · saved preferences and lessons |
| Sub-Agent Developer Package | v63 | How to build a capability for the Hub · field guide |

---

# Getting Started: Your First Sub-Agent

Guide `getting-started.md`, v84. From a working agent in Dataiku to a registered sub-agent in AI Cockpit

This guide describes one path, in order. `subagent-developer.md` covers the alternatives, the full
rules, and the edge cases. Where a page and the code disagree, the code is correct.

Steps 1 to 10 cover the whole path to a working capability. The sections after them describe actions and reports, and name the walkthrough to read for each.

## Quick Start

New to Dataiku? Follow these steps in order. They build a new capability that uses a model. Each step names the section below that gives the detail.

| # | Where in Dataiku | What you do | Detail |
|---|---|---|---|
| 1 | DSS home page | Select **+ New Project → Blank project**. Use one project per capability. | What You Need Before You Start |
| 2 | Your project → `</>` menu → **Libraries** | Open `external-libraries.json` and add `CAP_COMMONS` to `importLibrariesFromProjects`. This gives your project the `CockpitAgent` class. | Step 2.2 |
| 3 | Your project → **...** menu → **Security** → **Permissions** | Add the groups `cockpit_services` and `ai-cockpit-users`, each with **Read project content**. | Step 2a |
| 4 | Your project → `</>` menu → **Notebooks** | In a Python notebook, run the code below the table. Copy the id of the model you will use. This is your `MODEL_ID`. | Step 5 |
| 5 | **Libraries** | Create the file `python/<your_name>_lib/agent.py`. In it, write your data tools and your capability class (the next section lists what goes in it). You write all of your code here. | Steps 3 and 5, and the worked example at the end |
| 6 | Your project's **Flow** | Select **+ Add Item → Generative AI → Code Agent**, then **Simple tool-calling agent**. In its settings, set the code environment. Replace all of its code with the two lines shown below the table. | Steps 2 and 2.1 |
| 7 | The Code Agent's **Quick test** tab | Ask it a test question and check the answer and the **Logs** tab. | Step 6 |
| 8 | Notebook, then Workbench | Run the same code again. Your Code Agent is now listed, as `agent:<id>`: that is its id. In Workbench, select **New Capability**, fill in the registry entry, and submit it for review. | Steps 7, 9 and 10 |

To list the ids of the models and agents in your project (steps 4 and 8):

```python
import dataiku

for llm in dataiku.api_client().get_default_project().list_llms():
    print(llm.id, llm.description)
```

The Code Agent contains only this. Replace the module and class names with your own:

```python
from your_name_lib.agent import YourCapability


class MyAgent(YourCapability):
    pass
```

Do step 5 before step 6. The Code Agent imports your class from the library, so the library file must exist first.

## What You Write and What the Class Does

`CockpitAgent` is a Python class in `CAP_COMMONS`. Your capability class subclasses it. You write the parts that are specific to your business. The class provides everything that is the same for every capability.

| You write | `CockpitAgent` does for you |
|---|---|
| **Data tools**: LangChain `@tool` functions that query your data and return tables. Each query must return only the rows that the signed-in user may see. | Gives your tools to the model, runs each tool as the signed-in user, and stores each table that a tool returns, under an id. |
| **`INSTRUCTIONS`**: what your capability answers and what it does not. | Adds the shared rules for the model: how to lay out an answer, or, when the orchestrator writes the answer, how to report findings. You do not write them. |
| **`SUBAGENT_ID`, `DISPLAY_NAME`, `MODEL_ID`**: the capability's id, its name for users, and the model it uses. | Reads each request from the platform, calls the model in a loop until the answer is complete, catches every error, and returns the answer in the format that the platform requires, with a record of every model and tool call. |
| **The two-line Code Agent** (Quick Start step 6). | Provides `process()`, the method that DSS calls on every request. |
| **The registry entry** in Workbench (step 9). | Nothing. The registry entry decides which questions reach your capability. |

You write no loop, no prompt rules about layout, no answer format, and no error handling. You never write the code that builds an answer.

### Who Builds the Answer

Your code never builds the answer. Who does depends on one setting of your function's orchestrator:
**Workflow**, in Workbench → **Orchestrators**. Your code is the same under both.

| Workflow | Who writes what the user sees | What your model does |
|---|---|---|
| **Router** (the default) | Your capability's model. The orchestrator shows its answer as it is. | Calls your data tools, then lays out the answer with the answer tools that the class adds, such as `say()` for a paragraph and `show_chart()` for a chart (step 4). |
| **Orchestrator** | The orchestrator. It writes the answer from what each capability found. | Calls your data tools and returns its findings and data. The class does not give it the layout tools. |

The class reads which case applies from each request and sets up the model to match. You influence
the answer in two places under both workflows: `INSTRUCTIONS` and the docstrings of your data tools,
which the model reads to decide which tool to call. Under Router, `INSTRUCTIONS` can also ask for a
layout, for example "Show weeks of cover as a bar chart".

## Words This Guide Uses

| | |
|---|---|
| Capability | One registered agent. This is what you build. |
| Door | An entry point that the platform calls. `respond` answers questions. You declare it under `doors` in your registry entry. |
| Block | One element of an answer, such as a paragraph, a table, a chart, or a button. AI Cockpit renders blocks, not prose. |
| Answer | What your capability returns for each request. A `CockpitAgent` (the base class step 5 introduces) returns the *agent reply* (format 2.0): what it found, its data, and a trace of its model and tool calls. A capability written by hand returns the *envelope* (format 1.0): the blocks it built, plus a status. Both are accepted; see `agent-reply.md`. |
| Lane | A provided object that runs reports or detections. You declare reports or detections, and the lane runs them. |

Dataiku DSS (Data Science Studio) is the platform that hosts your project. The Hub is the AI Cockpit
backend.

## What You Need Before You Start

Complete these items first. Each one blocks a later step, and the failure is harder to identify
there than here.

| | What | How to get it |
|---|---|---|
| A DSS project of your own | One capability, one project. Step 2 sets it up. | Create a project from the DSS home page. If you do not have permission to create projects, request one from your DSS administrator. |
| Read access to the `CAP_COMMONS` project | It is a DSS project that you import, not a package that you install. Step 2.2 imports it, and nothing works without it. | Request access from the platform team. You cannot grant it to yourself. |

You need no credentials of your own to answer questions. Everything else in this guide, including
the permission grant in step 2a, you complete yourself in your own project.

---

## How Your Agent Gets Reached

Users do not choose your agent. They open AI Cockpit and either click an item in their queue or type a question. Every request goes first to the orchestrator.

The orchestrator is the platform component that routes each question to one capability. It holds a summary of every registered agent. The summary states what the agent does, what it is not for, its tools, and its data. When a question arrives, the orchestrator decides which agent handles it and forwards the request. The orchestrator does not answer questions, and it does not change your answer.

> Your registry entry decides which questions reach you. The classifier is the orchestrator's model call that makes the routing decision. It renders each capability as named sections and compares them:
>
> ```
> - sa_isc_global_rebalance
>   Does: Answers questions about inventory position, demand outlook, and whether…
>   Not for: Supplier performance or purchase order pricing, which belong to…
>   Tools: inventory_by_site, demand_by_site, transfer_lead_times
>   Data: SNOWFLAKE.ISC.INVENTORY_POSITION, SNOWFLAKE.ISC.DEMAND_PLAN
>   Data: Inventory position: On-hand quantity and weeks of cover by site and material.
>   Actions: Create transfer order: Propose when one site can cover another's shortage in time.
> ```
>
> `Does` is your `description`, and `Not for` is your `not_for`. The first `Tools` and `Data` lines come from the `tools` and `data_sources` fields. The registry does not require them, but write them: they tell the classifier what your capability can do. Each further `Data:` line is one approved intelligence entry you declare (its name and description), and each `Actions:` line is one approved, switched-on action you declare (its title and "when to propose it"). On a turn with an attached file, each section also gets `Reads attached files: yes` or `no`.
>
> Your `suggested_questions` do not affect routing. AI Cockpit offers them to a user as starting points. They are excluded from the routing prompt, because the routing tests use example questions, and the two sets must stay separate. Nothing that you put in `suggested_questions` makes the classifier more likely to choose you. They are the golden questions that the Workbench's Evaluate routes to test your `description`; see `suggested-questions.md` §5.
>
> You will sometimes receive a question that you cannot answer. Do not guess. An answer outside your subject is worse than a refusal, because the user believes the answer. On `CockpitAgent` the model declines with the `cannot_answer` tool (step 4), and the orchestrator then asks the next capability that fits. If you can answer part of the question, answer that part and say what is missing.

The orchestrator can also ask the user one clarifying question instead of routing, when a question is too vague, when two capabilities fit about equally, or when a file arrives with no instruction. The user's reply is then routed again, with the question in the history. The orchestrator asks at most two questions in a row. Your capability does not see these turns.

If a user clicks a specific item instead of typing, no routing decision is needed. The request goes directly to the capability that owns the item.

---

## Step 1: Choose Your Starting Point

The steps you need depend on your starting point. Find your row first.

| | What you have now | Start at | Skip |
|---|---|---|---|
| A: Converting | A working Code Agent that answers in a chat interface | Step 2 | Nothing |
| B: New agent | Nothing yet | Step 2 | Nothing. Step 2 creates the agent. |
| C: Deterministic door | A question with one correct answer, and no model in the loop | Step 5, then 5d | Steps 3 and 4. You have no tools for a model to call. |
| D: Migrating | A capability that already answers in AI Cockpit, written by hand | Step 5 | Steps 2 and 7 to 10. The project, the route, and the registry entry already exist. |

A Code Agent is a DSS agent defined in Python code. Path C applies when your door reads a record and returns the one correct answer. Examples are a drill-in that explains a late order, a report click, or a form that collects a missing parameter. Do not add a model for this case. A model adds latency, cost, and a failure mode to a decision that requires no judgement.

### What Changes

Your tools, your prompts, your model choice, and your business logic stay the same. Two things change. On paths A, B, and D, a third thing can change.

|  | In a chat interface | In AI Cockpit |
|---|---|---|
| Conversation | Runs its own loop and stores what was said | Answers one request and finishes. Recent turns arrive in the request. |
| Output | Prose for a person to read | Blocks that AI Cockpit renders, such as paragraphs, tables, charts, and buttons |
| Structure (A, B, D) | Your file, your loop, your entry point | Your choice. Step 5 lists what every door must do. `CockpitAgent` is the recommended way to meet those requirements. If you use it, the class replaces the loop you wrote with an inherited loop. It also turns tools into class attributes and moves the entry point to `process()` / `handle()`. |

Only the third row is optional. The first two rows are required. A capability that keeps its own conversation, or returns prose, does not work in AI Cockpit. The third row is your choice. Adopting `CockpitAgent` changes the structure of your agent. Your agent's domain logic stays the same. The class controls how the agent runs. §9 of *The Agent Class* lists when not to use the class.

One rule applies on every path: AI Cockpit renders components, not prose. Your capability builds an answer from parts, such as a paragraph, a chart, and a button. On paths A, B, and D, a model builds the answer by calling tools. On path C, your code calls the same builders.

---

## Step 2: Set Up the Project

Paths A and D: you already have a Code Agent. Complete the three settings below. Step 2.2 is the setting that is most often missed.

Path B: in your project's Flow, select **Add item → Generative AI → Code Agent**, then choose **Simple tool-calling agent**.

Path C: you have no model, so you do not create a Code Agent. Step 2.2 still applies.

### 2.1 Code Environment

Your capability needs a code environment that includes `langchain_core` and `langchain`. Only a DSS
administrator can add packages to a code environment, so choose an existing environment that
already includes them, for example `INTERNAL_retrieval_augmented_generation_v1`. If no environment
includes them, ask your DSS administrator.

Set the environment on the Code Agent. In the Code Agent's settings, set **Code env** to
**Select an environment**, and choose the environment in **Environment**. To make it the default for
the whole project, set it in **Settings → Code env selection** in the same way.

A capability needs no other packages, unless it reads files that users attach. To read them, the
environment also needs `pandas`, plus `openpyxl` for `.xlsx` files and `xlrd` for `.xls` files (see
`attached-files.md`). On path C (a door with no model), you still need `langchain_core`, because
`cap_commons` imports it. You do not need `langchain`.

### 2.2 Make `CAP_COMMONS` Importable

If you skip this step, nothing reports an error until the first call. Every `from commons...` import raises an error, so your capability cannot be reached, and the user interface (UI) shows no reason. Where the error appears depends on your transport. A webapp door fails at startup (step 7). A Mesh door fails on the first call. In both cases, the error is in the logs, not on the screen.

`cap_commons` is a separate Dataiku project, not a pip package. Do not copy it. Point your project at it, and its `lib/python/` becomes importable from your project.

Open **Libraries** in your project (the `</>` code menu). Open `/external-libraries.json`, and add `CAP_COMMONS` to `importLibrariesFromProjects`. DSS shows a "Warning: Edit at your own risk" banner on this file. The banner appears for every user, and you can ignore it.

```
{
    "gitReferences": {},
    "pythonPath": [
        "python"
    ],
    "rsrcPath": [
        "R"
    ],
    "importLibrariesFromProjects": ["CAP_COMMONS"]
}
```

The other three keys are already present. Do not change them. If `importLibrariesFromProjects` is missing, add it as shown. Save the file. Then confirm the import from a notebook in your project:

```
from commons.blocks import all_tools     # should import with no error
```

> If that import fails, nothing else in this guide works. Check that the project key is exactly `CAP_COMMONS`, and that you have read access to that project. The import resolves at run time against the real project, so without access the import fails.

## Step 2a: Permissions

Grant the platform read access to your project.

In your project's top bar, open the **...** menu and select **Security**. On the **Permissions** tab,
add each of these groups with **Read project content**, and save. Neither group needs any other
permission.

| Group | Why |
|---|---|
| `cockpit_services` | The platform's service identity. Without it, the platform cannot call your capability. |
| `ai-cockpit-users` | The AI Cockpit users. Your tools run with the signed-in user's DSS permissions, so users need read access to the project. |

A grant on one project does not apply to another. Make the grant on every capability project that you create.

> If you skip this step, the platform cannot reach your capability. The user sees *"That capability isn't
> responding right now."* Your log stays empty, because the platform refused the request before it
> reached your code. Check this grant first on a project that has never answered.

If you serve HTTP (Hypertext Transfer Protocol), also turn on **Allow querying this webapp through API** in the webapp's
settings. Without it, every call returns a `401` before your code runs.

### Credentials

You need no credentials to answer questions. The platform calls your agent, and your agent makes no outbound calls.

Three features that you might add later make outbound calls. Each walkthrough lists its own variables:

| | Project variables | Where |
|---|---|---|
| Propose actions | 2 | `creating-an-action.md` |
| Offer reports | none | `creating-a-report.md` |
| Read files that users attach | 3: `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY`, `COCKPIT_HUB_INGEST_CREDENTIAL` | `attached-files.md` |

Set them when you reach that walkthrough. Your code does not report that they are missing until the
feature that needs them runs.

> Do not filter queries by the platform's service key. The key shows that the service may call you.
> It does not identify the user. Filter by `claims` (or `user_context`) in the request body.

## Step 3: Write Your Tools

Write standard LangChain tools. They fetch data and return it to the model. They do not decide what the user sees.

Return a table as a dict with `columns` and `rows`. The class stores a table in that shape and gives the model an id for it, so the model can show rows without retyping them (step 4). A plain list of rows is not stored: the model can read it, but cannot show it except by copying every value.

```python
from langchain_core.tools import tool

@tool
def inventory_by_site(material: str) -> dict:
    """Get on-hand quantity and weeks of cover by site for a material.

    Input is a material number. Returns a table with columns site, on_hand and weeks_cover.
    """
    rows = run_your_query(material)            # e.g. [["Plant A", 900, 2.1], ...]
    return {"columns": ["site", "on_hand", "weeks_cover"], "rows": rows}
```

| A tool returns | Stored as |
|---|---|
| `{"columns": [...], "rows": [[...], ...]}`; columns as names or `{"name": ...}` objects, rows as lists or records | One table, `t1` |
| A dict holding one list of records, such as `{"lines": [{...}, {...}]}` | One table, `t1` |
| A dict holding several lists of records, such as `{"lines": [...], "totals": [...]}` | `t1.lines` and `t1.totals` |
| Anything else: a list, a number, text | Not stored. The model reads it as it is. |

> The model reads the docstring to decide whether to call the tool. State what the tool does, what it takes, and what it returns. If the docstring is vague, the model does not use the tool, or uses it incorrectly.

A tool can return a thousand rows. The rows are for the model to reason over, and the user never sees them.

### Worked Example: A Table the Agent Can Store

The model calls `inventory_by_site("MAT-4471")`. The class stores the table and the model reads it back with its id added (the output below is from running this example):

```
{"source_id": "t1", "columns": ["site", "on_hand", "weeks_cover"],
 "rows": [["Plant A", 900, 2.1], ["Plant B", 400, 3.0], ["Plant C", 20, 0.4]]}
```

To show only the short site, the model names the rows by a filter instead of copying them:

```
result_set_from(result_set_id="short", source_id="t1",
                filters=[{"column": "weeks_cover", "op": "<", "value": 1}])
```

It reads a short acknowledgement. Numbers became measures and text became a category dimension:

```
{"ok": true, "result_set_id": "short", "rows": 1, "matched_rows": 1, "truncated": false,
 "columns": [{"name": "site", "role": "dimension", "kind": "category"},
             {"name": "on_hand", "role": "measure"},
             {"name": "weeks_cover", "role": "measure"}]}
```

Had the tool returned the bare list `[["Plant A", 900, 2.1], ...]`, the class would wrap it as `{"result": [...]}`, store nothing, and the same call would be refused with `no stored tool result named 't1'. Stored: none`.

---

## Step 4: The Answer Tools the Class Adds

You write nothing in this step. It explains what happens at run time.

`CockpitAgent` gives the model a second set of tools besides your data tools: the answer tools. You never call them, and you never write them. The model calls them, and each call adds one part to the answer. The user sees the parts in the order that the model calls the tools.

This applies when your function's orchestrator uses the **Router** workflow, the default. Under the **Orchestrator** workflow, the class leaves out the layout tools (`say`, `show_table`, `show_chart`, `show_metric`, `result_set_from`), and the orchestrator writes the answer. See *Who Builds the Answer* above.

| Answer tool | What the model gets by calling it |
|---|---|
| `result_set_from(result_set_id, source_id, columns, filters, ...)` | Stores rows from one of your tools' results, chosen by filters, without retyping them. See `blocks.md` §4. |
| `create_result_set(result_set_id, columns, rows)` | Stores data that it worked out itself and intends to display or cite |
| `say(markdown)` | A paragraph. Bound unless you set `SAY_TOOL = False`. |
| `show_table(result_set_id, title, views)` | A table of a stored result set. `views` lists other views the user may switch to. |
| `show_chart(result_set_id, chart_type, title, views)` | A chart of a stored result set: `bar`, `stacked_bar`, `line`, `area`, `scatter` or `pie`. `views` lists other views the user may switch to. |
| `show_metric(label, value, result_set_id, unit)` | A single prominent figure |
| `build_document(format, title, sections, ...)` | A downloadable file (Excel, PowerPoint, CSV, PDF, HTML or Word) when the user asks for one. Always bound. See `blocks.md`, "The Document Block". |
| `build_report(report_id, written, inputs, format, sources)` | One of your registered reports, as a file. Bound when an approved template names your capability. See *Creating a Report*. |
| `propose_action(action_id, params)` | A button that the user can confirm. The title and confirmation text come from the catalog, not from you. Bound when the request carries at least one action you may propose. |
| `suggest(items)` | Up to three follow-up questions the user can click, each `{"question": ..., "subagent_id": <your own id, optional>}`. Always bound. See `suggested-questions.md`. |
| `draft_email(subject, body, to)` | An email draft that the user sends. Always bound. See `email-blocks.md`. |
| `read_earlier_table(source_id, ...)` | Rows of a table an earlier answer showed (`e1`, `e2`, … as listed in the brief), up to 200 per call. A snapshot of what was shown. Bound only when such a table is in the history. See `agent-class.md` §7. |
| `ask_user(question)` | One question back to the user, used only if the agent has to: when it cannot answer without one more fact. The answer is then only that question, and the user's reply comes straight back to you. Always bound. See `blocks.md` §5. |
| `cannot_answer(reason)` | Declines the question: the answer is only that reason, and the orchestrator asks the next capability that fits. For a question outside your tools and data, not for one you can answer in part. Bound when the class answers in the 2.0 reply, its default. See `agent-class.md` §7b. |
| `query_attachment(attachment_id, ...)` | Filters and totals over every row of a table the user attached; up to 50 result rows shown. Bound on a turn with a table file. See `agent-class.md` §7b. |
| `read_attachment(attachment_id, section, count, search)` | Up to 5 sections of a document the user attached, or the sections holding the most of the search's words or close variants. Bound on a turn with a document. See `agent-class.md` §7b. |
| `show_code(code, label, language)` | A piece of code for the user to copy. Bound only with `CODE_BLOCKS = True`. |
| `propose_file_changes(project_key, title, files)` | A change to project library files for the user to apply. Bound only when `file_change_reader()` returns a reader. |

The tools are bound as follows. On `CockpitAgent`, the class binds them once per turn, from the tools you declared (step 5). In a capability written by hand, call `blocks.all_tools(data_tools, subagent_id=..., sources=SourceStore())` yourself, once per turn and not at import. `result_set_from` is bound only when you pass `sources` (a `commons.sources.SourceStore`), and only tools whose results you store with `sources.add()` get a `source_id`.

The model then decides whether to show a chart, which chart, how much text to put between visuals, and in what order. To steer those choices, write them in `INSTRUCTIONS`.

The model follows one rule. It must store any data as a result set before it refers to the data in text or shows it as a table, chart, or metric. Blocks then refer to the data by id. A tool can therefore return a thousand rows without a problem. The model reasons over all of them, then stores the ten rows that answer the question.

When your tool returns a table, the class stores it and gives the model a `source_id` for it. The model then stores the ten rows with `result_set_from`, by naming filters, so it never retypes them. It uses `create_result_set`, as below, only for values it worked out itself.

For example, the model might make these calls in this order:

```
# the model, at run time -- not your code
create_result_set(
    result_set_id="position",
    columns=[{"name": "site", "role": "dimension", "kind": "category"},
             {"name": "weeks_cover", "role": "measure"}],
    rows=[["Plant A", 2.1], ["Plant C", 0.4]])

say("Plant C runs out in week 3. Plant A is long.")
show_chart("position", "bar", title="Weeks of cover by site")
```

Each column has a `role`. `role` is `dimension` (a value to group by) or `measure` (a value to count). A dimension also needs `kind`: `category` or `time`. Each chart type needs a certain shape: a line or area chart needs a time dimension, a scatter needs two measures, and a pie needs one measure and at most six rows (`blocks.md` §4 lists them all). `cap_commons` refuses a call the data cannot support instead of substituting a type. The tool returns an error that says what is missing, and the model reads it and calls again. Only a plan built by hand, which skips the tool, can reach `package()` with a chart its data cannot draw; that chart is shown as a table. The model also decides which other views the user may switch a table or chart to, by listing them in `views`; the card offers the table and those views only.

---

## Step 5: Declare the Capability

### What Your Capability Must Do

One requirement always applies, however you build the capability.

Filter every query by the user who asked. The request carries the user's identity in
`subject` and `tags`, in `claims` (the orchestrator's verified copy) and in `user_context`. Your query must return only the rows that the user is
entitled to see. Nothing checks this for you. A query that ignores the user runs, returns rows, and
can show one buyer another buyer's purchase orders. Filter on `subject` and `tags`, never on
`role`. Two people with the same role can be entitled to different rows. *The Session Context*
lists the fields. On `CockpitAgent`, build a tool that needs the caller's claims in the
`tools(ctx)` hook, which runs once per turn. See `agent-class.md` §7.

`CockpitAgent` handles the requirements below. If you write the capability by hand, you must handle
them yourself:

- Read the request. Over the Mesh, it arrives as a single message whose content is the JSON (JavaScript Object Notation) body.
  Over HTTP, it is the request body.
- Refuse a request that you cannot read. Without the body, you do not know who is asking. An answer
  would then use whatever access your connection has.
- Validate your blocks before you return them. Refuse an invalid block where you can see the error,
  so that it is not rendered incorrectly for a user.
- Catch every exception. If one is not caught, the user sees that the capability failed, and the
  reason appears only in your log.
- Return `{"text": <your envelope as JSON>}` over the Mesh.
- To read files that users attach, add the file tool and one prompt line on a turn that has files.
  `CockpitAgent` does this for you. See `attached-files.md` §4.

### Using `CockpitAgent`

`CockpitAgent` meets all of the requirements above, and it is the recommended choice for a door that
uses a model. You declare the id, the name, the instructions, and your tools.
The class provides the tool-calling loop, the block-tool binding, the plan, the catalogues,
`package()`, the envelope, the error guard, and both transports. The class is optional. A door that
meets the requirements above without the class is correct. *Step 5d* shows the structure to use
when you have no model.

```python
from commons.agent import CockpitAgent


class GlobalRebalance(CockpitAgent):
    SUBAGENT_ID   = "sa_isc_global_rebalance"
    DISPLAY_NAME  = "Global Rebalance"
    INSTRUCTIONS  = """\
You are the Global Rebalance capability for supply planners.

You answer questions about inventory position, demand outlook, and whether
material should be moved between sites to cover a shortage.

Not for: supplier performance, purchase order pricing, or quality issues.
Those belong to other capabilities and are routed there.
"""

    TOOLS         = DATA_TOOLS           # the @tool functions from step 3
    MODEL_ID      = "openai:gpt-5.4"     # from project.list_llms()
```

That is the complete capability. The file contains no loop and calls no loop. DSS calls
`process()`, which is inherited, and the loop runs inside `cap_commons`. `agent-class.md` is the
reference. It covers the order in which the steps run, the model loop, the caller's ticket, the
trace, and every hook you can override.

The class answers in the agent reply, format 2.0, by default: what it found, its data with where
each row came from, the order it composed the answer in, and a trace of every model and tool call.
The orchestrator builds what the user sees from that, so users see the same answer as from an
envelope. Your tools and instructions do not change. An orchestrator older than `2026.11.22` refuses
a 2.0 reply as `not_an_envelope`; ask the platform team which version yours runs, and set
`CONTRACT = "1.0"` on the class until it is updated. `agent-reply.md` describes the format.

Write only the domain part of the prompt in `INSTRUCTIONS`. `blocks.instructions()` appends the
shared block guidance. The guidance says to gather data first and to store rows as a result set
before citing them (with `result_set_from` on `CockpitAgent`, which also tells the model how). It also says to match the answer to the question and to offer a follow-up. Do not restate this guidance. A second
copy of a rule can become outdated.

`INSTRUCTIONS` goes only to your own model. The router does not read it. A `Not for:` line here
tells your model to decline a question outside its subject. The router reads the `not_for` field
in your registry entry instead (step 9).

`MODEL_ID` is the id of the LLM that your capability uses, as `project.list_llms()` shows it in a
notebook in your project. The class asks DSS for that LLM when a turn needs it. Nothing contacts DSS
at import, so the same class runs in a test with a substitute model (step 6).

### What the Class Checks At Import

`__init_subclass__` runs at import. These mistakes therefore appear as errors in your terminal,
instead of as refusals later on a path that was not tested:

| You wrote | You get |
|---|---|
| No `SUBAGENT_ID` or `DISPLAY_NAME` | `AgentMisdeclared: X must set SUBAGENT_ID.` |
| No `INSTRUCTIONS` | `must set INSTRUCTIONS — what this capability is for` |
| A plain function in `TOOLS` | `TOOLS entry 'f' is not a LangChain tool … a plain function binds as nothing and is never called` |
| An `ACTIONS` entry that `ACTION_CATALOG` does not contain (local tests without a Hub) | `ACTIONS [...] are not in ACTION_CATALOG` |
| `def process(self, …)` | `overrides process(), which is the Mesh entry point. Override run(ctx) instead` |
| A `CONTRACT` other than `"1.0"` or `"2.0"` | `CONTRACT must be one of ['1.0', '2.0']` |

### If Your Capability Needs No Model At All

Some capabilities query and compose deterministically. They return the same blocks every time and
make no judgement. Subclass the class anyway, and override `run(ctx)`:

```python
from commons.agent import CockpitAgent
from commons.envelope import Envelope


class OrderVariance(CockpitAgent):
    SUBAGENT_ID = "sa_isc_order_variance"
    DISPLAY_NAME = "Order Variance"
    INSTRUCTIONS = "..."              # still required: the router reads the registry, not this

    def run(self, ctx):
        env = Envelope(self.SUBAGENT_ID, self.DISPLAY_NAME, ctx)
        ...
        return env.finish()
```

You keep both doors, the error guard, the attribution, and the id round-trip. The loop never runs.
`run()` returns a 1.0 envelope; `process()` and `handle()` turn it into the 2.0 reply, as they do for
the loop.

---

## Step 5d: A Door With No Model

This step is path C. A door that reads a record and returns the one correct answer does not need a
model. You can write it in two ways.

Subclass and override `run(ctx)`, as in step 5 above. Only the loop asks for a model, so a `run()`
that skips the loop needs no `MODEL_ID`. You keep
both doors, the error guard, the attribution, and the id round-trip. `INSTRUCTIONS` is still
required at declaration, although nothing reads it.

Or write a plain function that takes a dict. You handle the step 5 requirements yourself. The two
that are most often missed are reading the door from the body and catching exceptions:

```python
from commons import blocks, manifest
from commons.envelope import Column, Envelope, ResultSet

SUBAGENT_ID  = "sa_isc_order_variance"
DISPLAY_NAME = "Order Variance"


def respond(ctx):
    """Session context in, envelope out."""
    env = Envelope(SUBAGENT_ID, DISPLAY_NAME, ctx)

    if ctx.get("source") == "record":
        po = (ctx.get("entity_ref") or {}).get("po_number")
        if po:
            # A table block names a result set; it does not carry rows. Add the
            # data first, then point a block at its id — that is what makes the
            # figures in your prose groundable rather than asserted.
            env.add_result_set(ResultSet(
                "variance_lines",
                [Column("po_number", "dimension", "category"), Column("days_late", "measure")],
                [[po, 11]]))
            env.text("PO %s is 11 days past its committed date." % po)
            env.table("variance_lines", title="Variance")

    # The actions you may propose arrive on the request, approved and declared on your entry.
    given = ctx.get("action_catalog") or {}
    catalog = manifest.action_catalog(list(given.values()), list(given))
    ...

    return env.finish()
```

Every requirement of the envelope contract still applies. `env.finish()` validates the blocks in the
same way that `package()` does for a class. A block that fails validation is refused here, instead of
being rendered incorrectly in AI Cockpit.

> Your door must handle the same situations as any other door: a drill-in (`source: "record"`)
> and an open question (`source: "open"`), which includes **Generate** on one of your registered
> reports (`params.report_request`).

Choose as follows. Subclass if you might add a model later, or if you want the error guard and both
doors without writing them. Write the function if the door is small and you do not want an unused
`INSTRUCTIONS` string.

Then continue to Step 7. In both cases, you have no tools for a model to call. The HTTP route,
the live test, and the registry entry are the same as on every other path.

---

## Step 6: Test the Agent Before Deploying

The Code Agent editor contains only `MyAgent`, which extends your capability class (see the worked
example at the end of this guide). On DSS your capability class is already a `BaseLLM`. DSS calls `process(query, settings, trace)` on
it. The **Quick test** tab runs that method on a single input
without deploying. The context arrives as JSON in the message content, and `parse_query()` extracts
it:

```
{
  "messages": [{
    "role": "user",
    "content": "{\"session_id\":\"s-test\",\"trace_id\":\"t-test\",\"source\":\"open\",\"entity_ref\":null,\"params\":{\"question\":\"Are we short on MAT-4471?\"},\"history\":[],\"user_context\":{\"subject\":\"H123456\",\"role\":\"planner\",\"function\":\"ISC\",\"profile_id\":\"supply_chain_ops\",\"tags\":[\"desk:direct\"]}}"
  }],
  "context": {"dkuCallerTicket": "<filled in by the platform on a real call>"}
}
```

On a real call the platform passes the person's DSS ticket (a short-lived credential for the
signed-in user) in `context.dkuCallerTicket`. The class runs every tool as the caller with it (see
`agent-class.md` §4), so tools read data with the caller's permissions. A call without a ticket gets
no tool results: each tool call is refused, and the Trace shows the refusal. If a test here shows
that refusal, test the tools from the Cockpit chat instead.

Run the test in four ways. Each case behaves differently:

| Case | Change | What you are checking |
|---|---|---|
| Drill-in | `source: "record"`, `entity_ref` populated, empty history | The answer is about the entity, not a general question |
| Follow-up | `params.question` plus two history turns | "It" and "that one" resolve from history |
| Guest | An `entity_ref` shaped by another team's agent | Your agent does not assume that the session is yours |
| No entity | `entity_ref` absent, history retained | Your agent does not crash, and does not query an entity it did not receive |

The **Trace** gives more detail. Every model call and every tool call is a span, with the
iteration, the token usage, the tool's name and arguments, and any tool error. You can read the
sequence: which data tools the agent called, then which block tools, in what order. That order is your answer. The
log shows if the agent charted data it never stored, or wrote no text between two visuals.

You can also test outside DSS. The class accepts a model factory as a constructor argument. A
scripted substitute model runs the whole turn in a standard unit test. The test covers every
branch, tool call, and block, and needs no platform and no network:

```python
import caller_fixture            # cap_commons/tests: tools run as a stand-in caller
caller_fixture.allow()
reply = GlobalRebalance(lambda: FakeChat(script)).handle(CTX)
```

Call `handle()` (or `process()`): it returns what DSS returns, the 2.0 reply. `run()` returns the
1.0 envelope the class converts from, with no `agent` or trace, so a test of `run()` does not see
what the platform receives.

A substitute model is a LangChain-style chat model with two methods: `bind_tools(tools)` that
returns itself, and `invoke(messages)` that returns an object with `.tool_calls` (each a dict with
`name`, `args` and `id`) and `.content`. Copy this one:

```python
class FakeResponse:
    def __init__(self, tool_calls=(), content=""):
        self.tool_calls = [dict(call, id=call.get("id", "call-%d" % i)) for i, call in enumerate(tool_calls)]
        self.content = content
        self.usage_metadata = {"input_tokens": 0, "output_tokens": 0}


class FakeChat:
    """A scripted chat model: each entry is a list of tool calls, or a string for a prose reply."""

    def __init__(self, script):
        self.script = list(script)

    def bind_tools(self, tools):
        return self

    def invoke(self, messages, **kwargs):
        turn = self.script.pop(0) if self.script else ""
        return FakeResponse(content=turn) if isinstance(turn, str) else FakeResponse(turn)
```

### Worked Example: One Full Turn

This runs the Global Rebalance capability from the end of this guide, with its three tools
answering from fixed tables, and prints the reply:

```python
script = [
    [{"name": "inventory_by_site", "args": {"material": "MAT-4471"}}],
    [{"name": "demand_by_site", "args": {"material": "MAT-4471"}},
     {"name": "transfer_lead_times", "args": {"material": "MAT-4471"}}],
    [{"name": "result_set_from", "args": {"result_set_id": "position", "source_id": "t1"}},
     {"name": "result_set_from", "args": {"result_set_id": "demand", "source_id": "t2"}},
     {"name": "say", "args": {"markdown": "Plant C has 0.4 weeks of cover. Plant A has 2.1 and can ship in 4 days."}},
     {"name": "show_chart", "args": {"result_set_id": "position", "chart_type": "bar", "title": "Weeks of cover by site"}},
     {"name": "show_chart", "args": {"result_set_id": "demand", "chart_type": "line", "title": "Demand at Plant C"}}],
]
CTX = {"session_id": "s-test", "trace_id": "t-test", "source": "open",
       "params": {"question": "Should we move MAT-4471 before Q3?"}, "history": [],
       "user_context": {"subject": "H123456", "role": "planner", "function": "ISC",
                        "profile_id": "supply_chain_ops", "tags": ["desk:direct"]}}
reply = GlobalRebalance(lambda: FakeChat(script)).handle(CTX)
```

The reply, shortened (`...` marks what is left out):

```
{
  "schema_version": "2.0", "trace_id": "t-test",
  "subagent_id": "sa_isc_global_rebalance", "display_name": "Global Rebalance",
  "agent": {"class": "CockpitAgent", "prompt_version": "47a76f42bb7b"},
  "status": "complete",
  "findings": "Plant C has 0.4 weeks of cover. Plant A has 2.1 and can ship in 4 days.",
  "result_sets": [
    {"id": "position",
     "columns": [{"name": "site", "role": "dimension", "kind": "category", ...},
                 {"name": "on_hand", "role": "measure", ...},
                 {"name": "weeks_cover", "role": "measure", ...}],
     "rows": [{"site": "Plant A", "on_hand": 900, "weeks_cover": 2.1}, ...],
     "suggested_views": [{"title": "Weeks of cover by site", "type": "bar", ...}],
     "lineage": {"origin": "tool", "steps": ["s2"]}},
    {"id": "demand", ..., "lineage": {"origin": "tool", "steps": ["s4"]}}
  ],
  "items": [],
  "layout": [{"text": "Plant C has 0.4 weeks of cover. ..."},
             {"result_set_id": "position", "view": 0},
             {"result_set_id": "demand", "view": 0}],
  "trace": [
    {"id": "s1", "kind": "model", "iteration": 1, "status": "ok", ...},
    {"id": "s2", "kind": "tool", "name": "inventory_by_site", "role": "data", "status": "ok",
     "arguments": {"material": "MAT-4471"}, "row_count": 3, "columns": ["site", "on_hand", "weeks_cover"], ...},
    {"id": "s3", "kind": "model", "iteration": 2, ...},
    {"id": "s4", "kind": "tool", "name": "demand_by_site", "row_count": 2, ...},
    {"id": "s5", "kind": "tool", "name": "transfer_lead_times", "row_count": 1, ...},
    {"id": "s6", "kind": "model", "iteration": 3, ...},
    {"id": "s7", "kind": "tool", "name": "result_set_from", "role": "compose", "status": "ok", ...},
    ... "say", then "show_chart" twice, each "role": "compose"
  ]
}
```

Read it this way: `lineage` ties each result set to the tool call its rows came from (`s2` is
`inventory_by_site`), `layout` is the order the user sees, and the turn ended after the third model
call because every call in it composed the answer. The same script through `.run(CTX)` returns
`schema_version: "1.0"` with blocks `text`, `chart`, `chart` and no `agent_class`.

> Do not rely on grounding enforcement to catch invented figures. The check downgraded an envelope that stated a number absent from its result sets. That check is disabled until it is redesigned, and `finish(strict=True)` has no effect. The rule still applies. No automated check enforces it, so compare every figure in your narration with your result sets.

---

## Step 7: How the Platform Calls You

A door declares one of two transports. In this step, you choose one. You declare it in step 9.

Declare `llm_mesh` for every new capability. The Dataiku LLM Mesh is the Dataiku service for calling
large language models (LLMs). The platform calls your Code Agent in your own project by id. There is
no webapp, URL, route, or API (application programming interface) access setting. `process()` is
the entry point. It is inherited, and step 6 already called it. You build nothing in this step.
Collect two values for step 9:

| | Where to get it |
|---|---|
| `agent_id` | `project.list_llms()` in a notebook in your project. It is written `agent:<id>`, for example `agent:aCZaQVeR`; submit refuses any other form with "The agent ID is written agent:<id>, e.g. agent:aCZaQVeR." |
| `project_key` | Your project's key, in DSS. Required: submit refuses a Mesh connection without it, because the call would otherwise look for the agent in the platform's own project and return 404. |

> Over the Mesh, your tools run with the caller's DSS permissions. The platform passes the signed-in
> person's DSS ticket with each call, and `CockpitAgent` runs every tool inside DSS's
> `TicketImpersonationContext`, so `dataiku` datasets, SQL and API calls read as that person
> (`agent-class.md` §4). A connection that uses its own stored credentials still reads as those
> credentials. With no ticket, or on a DSS that has no `TicketImpersonationContext`, every tool call is
> refused: a tool never runs as the agent. Test data access by asking the deployed agent in the Cockpit
> chat, or through Run As, where your own ticket is passed.

### The HTTP Alternative

`backend_api` is not recommended. Use `llm_mesh`. With `backend_api`, you publish a DSS webapp, and
the platform sends a POST to its URL (uniform resource locator). Your route passes the body to the
same capability.

If you serve HTTP, your webapp's code environment must also include `fastapi`. As in step 2.1, choose
an environment that includes it, or ask your DSS administrator. A Mesh door needs no web framework. The route is one line, because `handle()` is the HTTP entry
point to the same capability:

```python
from rebalance_lib.agent import GlobalRebalance

@app.post("/respond")
async def respond(request: Request):
    return GlobalRebalance().handle(await request.json())
```

`handle()` reads the body in the same way as `process()`.
Two settings apply. **Allow querying this webapp through API** must be on. Otherwise, every call returns `401`
before your code runs, and your log stays empty. The project also needs the access from step 2a.

---

## The Session Context

The same body reaches you on either transport. Most fields are optional, so read every field with a
default. Do this at the top of your handler, before any other code uses the field:

```python
history = ctx.get("history") or []
entity_ref = ctx.get("entity_ref") or {}
```

The orchestrator always sends `history`, as `[]` on the first turn of a conversation (a new typed
question, a radar drill-in, a report open). Read it with a default all the same: a body you build
yourself, in a notebook or a test, may leave it out, and `ctx["history"]` then fails with a
`KeyError`.

On a `CockpitAgent` subclass, the class already reads `history` and `entity_ref` this way, so you
add nothing. The rule applies to your own code that reads `ctx`, such as an override of `run(ctx)`
or `brief(ctx)`, and to a capability written by hand.

### What Arrives

The Hub builds the body, and the orchestrator adds four fields before it calls you. Always present:
`trace_id`, `session_id`, `source`, `params`, `entity_ref`, `as_of`, `pinned_specs`, `history`,
`user_context` and `claims`. The others appear only when they apply.

| Field | What it is |
|---|---|
| `trace_id` | The id of this turn. The Hub's ledger, the DSS logs and the orchestrator's logs all key the turn on it; put it in your log lines. |
| `session_id` | Always present. |
| `source` | `record` · `open`. Always present. This field identifies the situation. |
| `user_context` | The caller: `subject`, `role`, `function`, `profile_id`, `tags`. See below. |
| `claims` | Added by the orchestrator: its verified copy of the caller, `sub`, `role`, `function`, `profile_id`, `tags`. `CockpitAgent.claims(ctx)` reads it first. |
| `subagent_id` | Your id when the request was addressed to you (a drill-in, **Generate** on your registered report, your own suggestion, a reply to your question). Null when the request was routed. |
| `entity_ref` | Copied unchanged from the stored record. The Hub does not read it. It contains whatever your detection job wrote. |
| `params` | `params.question` on a question. On **Generate**, `params.report_request` names the registered report, its inputs and its format; `CockpitAgent` reads it for you. |
| `as_of` | When the originating record was produced. Use it to check whether the data is stale. |
| `inciting_subagent_id` | The session anchor: the subagent behind the drill-in that created the session. It is set once, never changes, and is null in open mode. |
| `last_subagent_id` | The most recent capability that answered. Use it only as a hint. |
| `history` | The last turns of the conversation, at most 12. Each turn has its full text and the structured record of that turn, including the question on a turn that asked one. `[]` on the first turn of a conversation. |
| `pinned_specs` | Specifications of what the user is watching. Not data. |
| `action_catalog` | The actions you may propose: approved and declared on your registry entry, id → descriptor (title, confirmation sentence, instructions, parameters, which are required and which the user can edit). Added by the orchestrator on respond calls. Empty when you may propose none. A `CockpitAgent` reads it for you. |
| `resolved_references` | Added by the orchestrator when the question refers to something an earlier answer showed, such as "that PO": what the reference resolved to. Absent when there is none. |
| `attachments` | The files the user attached in this session, as outlines: id, file name, and either sheet names, column headers and row counts (a CSV (comma-separated values) or Excel file) or numbered sections with titles (a Word, PowerPoint, PDF, Markdown or text document). Never the content. Read a file with `commons.attachments` (see `attached-files.md`). Absent when there are none. |

### `user_context` and `claims`

Both describe the person who asked. The Hub signs the person in and puts five fields in
`user_context`; the orchestrator adds the same values as `claims` before it calls you. No signed
token travels with the request, and there is nothing for you to verify.

| `user_context` field | `claims` field | What it is |
|---|---|---|
| `subject` | `sub` | A stable, opaque user id (the Honeywell ID). It is the join key on every audit and interaction row. Filter by this field. |
| `role` | `role` | A routing key, not a permission, in lower case. It selects the orchestrator that serves the user, and therefore which capabilities the user can reach. It does not define which data the user may see. |
| `function` | `function` | A broader grouping. The orchestrator's access check reads it; a user without one is refused before any capability is called. |
| `profile_id` | `profile_id` | The agent set that applies. |
| `tags` | `tags` | Scope tags with a namespace, such as `desk:direct`. The identity provider sets them, and the user cannot set them. Filter by these fields. |

> Filter on `subject` and `tags`, not on `role`. `role` is a routing key, not a data permission. Two users with the same role reach the same capabilities, and can still be entitled to different rows. A query filtered by `role` appears to be filtered correctly, but it is not.
>
> Take every value that you filter by from `claims` (or `user_context`), and from nowhere else in the body. Values a model extracted from the question are query parameters, never scope.

### What Reaches a Model

Passing the context on is different from building a prompt. Passing the whole context to your
own Code Agent inside your own project is transport, and the claims must be present for filtering.
A prompt is different: `json.dumps(ctx)` in a prompt sends the person's identity, the history and
every other field to a model provider. On `CockpitAgent`, the default `brief()` sends the
instructions, the history turns, `entity_ref`, attached file outlines and the question, and no
identity field. If you write the prompt yourself, name the fields that you need and omit everything
else.

---

## Step 8: Test It the Way the Platform Will

On a Mesh door, the **Quick test** tab is the live test. It is the same tab that step 6 used, now
run against the deployed agent. Run the five cases from step 6 against it, and read the **Logs** tab
for the order in which your tools were called. There is no endpoint, so there is nothing to call with curl.

On an HTTP door, call the route yourself, from any terminal that can reach your DSS instance, such
as the terminal on your own computer. Nothing in `CAP_COMMONS` runs this test, and the platform team
does not run it for you. Set two values first:

- `BASE`: your webapp backend's URL, in the form
  `https://<dss-host>/web-apps-backends/<PROJECT_KEY>/<webapp-id>`.
- `KEY`: a DSS API key that can query your webapp. The platform calls your route with a key in the
  same `Authorization` header.

```
curl -s "$BASE/health" -H "Authorization: Bearer $KEY"

curl -s -X POST "$BASE/respond" \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"s-1","trace_id":"t-1","request_id":"r-1",
       "source":"open","params":{"question":"your suggested question"},
       "history":[],
       "user_context":{"subject":"H123456","role":"planner",
                       "function":"ISC","profile_id":"supply_chain_ops","tags":["desk:direct"]}}'
```

> The dispatch fails in four ways, and your capability sees none of them. A status other than HTTP 200 fails, including 201. A body that is not valid JSON fails. A body that is not a JSON object fails. A body that contains a `routing` key fails, because only the platform sets that key.
>
> A 200 does not mean that your answer is valid. This test does not check it against the contract. The orchestrator does: it refuses a 1.0 envelope that carries a field the contract does not list (`unknown_fields`) or shows nothing (`empty_answer`), and checks every 2.0 reply against the reply contract (`invalid_reply`). The Hub then validates what it receives. A `CockpitAgent` also checks its own 2.0 reply before it leaves and answers `invalid_reply` instead of sending a broken one. A malformed answer can therefore pass this test and fail when a user asks.

## Step 9: Write Your Registry Entry

The orchestrator reads your registry entry to decide which questions reach you and how to call your
doors. You write it yourself in the Workbench, in the capability form (step 10); the JSON below is
what the form saves, and **Paste From registry.json** on a new capability fills the form from it.

```
{
  "subagent_id": "sa_isc_global_rebalance",
  "display_name": "Global Rebalance",
  "description": "Answers questions about inventory position, demand outlook, and whether material should be moved between sites to cover a shortage.",
  "not_for": "Supplier performance or purchase order pricing, which belong to other capabilities.",
  "doors": {
    "respond": {"transport": "llm_mesh",
                "agent_id": "agent:XXXXXXXX",
                "project_key": "SA_ISC_GLOBAL_REBALANCE"}
  },
  "visible_to": [
    { "function": "ISC", "role": "planner" }
  ],
  "tools": ["inventory_by_site", "demand_by_site", "transfer_lead_times"],
  "data_sources": ["SNOWFLAKE.ISC.INVENTORY_POSITION", "SNOWFLAKE.ISC.DEMAND_PLAN"],
  "intelligence": ["intel_isc_inventory_position", "intel_isc_demand_plan"],
  "actions": ["act_isc_create_transfer_order"],
  "suggested_questions": [
    "Are we short on material <material number> anywhere next quarter?",
    "Where is inventory concentrated for material <material number>?",
    "Which materials should we rebalance before next quarter?"
  ],
  "on_demand": true
}
```

| Field | Rule |
|---|---|
| `subagent_id` | Matches `sa_<org>_<capability>`, in snake_case. It is permanent. Renaming it disconnects every stored record, pin, and report definition that refers to you. |
| `display_name` | The name that a user would use, in business language. No system names, no acronyms, and never the word "agent". Users are not told that they are talking to agents. |
| `description` | What you answer, in one to three sentences. It is rendered as the `Does:` line of your routing section. The classifier compares it with every other capability's description. |
| `not_for` | The questions that users will confuse with yours, and that belong to other capabilities. It is rendered as the `Not for:` line of your routing section. Required: submit is refused without it, unless an older entry keeps a "Not for:" clause at the end of its `description`. |
| `doors` | Declares the transport. Every dispatch reads it to find you. On a Mesh door, give the `agent_id` and `project_key`. You need `respond`; submit is refused without it. Submit is refused for a Mesh door with no `project_key`, a webapp door with no `endpoint`, or a Mesh agent DSS does not list in that project; **Check Connection** in the Workbench form runs that last check before you submit. |
| `visible_to` | At least one entry, and each entry needs `function` and `role`. A capability that no user can see is a deployment error. Every function, role and tag must be one the cockpit lists (the Postgres tables `cockpit_function`, `cockpit_role`, `cockpit_scope_tag`). The Workbench form offers only those, and submit refuses any other value. A cockpit admin adds a missing one in Workbench → Administration → **Roles and Functions**. |
| `on_demand` | `true` by default. When it is true, you must provide at least three `suggested_questions`. |
| `suggested_questions` | At least three when `on_demand` is true. Phrase them as a user would type them, and make each one answerable today. To refer to an entity, write a placeholder in angle brackets whose words match the column name, e.g. `Who is the planner for material <material number> at plant <plant>?`; it is filled from the conversation before the question is offered. Other placeholder formats are refused at submit. AI Cockpit offers them to users as starting points. They do not affect routing. See `suggested-questions.md` §5. |
| `tools` | Optional, and recommended. The names of the tools that you bind. It is rendered as the `Tools:` line of your routing section, and shows the classifier what you can do. In the form: **Tools**, under **Routing**. |
| `data_sources` | Optional, and recommended. The tables or views that you read. It is rendered as the `Data:` line of your routing section. In the form: **Data Sources**, under **Routing**. |
| `intelligence` | Optional, and recommended. The ids of approved intelligence entries (registered views and tables, below) that you read. The router reads each one's name and description as a `Data:` line. Pick them in the Workbench form, section **Intelligence, Actions and Radar Alerts**; it offers only approved entries that share a function and role with your `visible_to`, and submit refuses any other. Declaring at least one is one of the two standards for the verification badge (below). |
| `actions` | The ids of approved actions that you can propose. The router reads each one's title and "when to propose it" as an `Actions:` line; a switched-off action is left out until it is on again. Same rule as `intelligence`. Required for any action you propose: the Hub drops an action block, or a radar alert's action ref, that your approved entry does not declare, and refuses its execution. |
| `radar` | The ids of approved radar alerts that your capability owns. Pick them in the same Workbench section, **Intelligence, Actions and Radar Alerts**. A radar alert has one owning capability: it posts the alerts and answers when a person opens one. You must also declare each alert's data source, when it has one, and the actions that resolve it. The Hub refuses records of a radar alert that your approved entry does not declare. See `creating-a-radar-alert.md` §1. |
| `reads_attachments` | Optional. `true` if your capability reads files that users attach. On a turn with a file, the router sends the turn only to capabilities that set it. Submitting with it set sends your capability a test file, and the submit is refused unless it opens it. See `attached-files.md` §6a. |

### Registering Intelligence

Intelligence is a registered data source: one view or table in a source system. Register each one your
capability reads, once, in Workbench → **Intelligence** → **New Intelligence**:

| Field | Rule |
|---|---|
| ID | `intel_` then lower-case words joined by underscores, e.g. `intel_isc_open_po`. It can change until the entry is first approved; after that capabilities refer to it, so it is fixed. |
| Name | What developers and the router see, e.g. Open purchase orders. |
| Description | What the data holds and what questions it can answer. The router reads it for every capability that declares the entry. |
| Source System | Picked from the cockpit's list (`cockpit_source_system`): **Snowflake** or **PostgreSQL Cockpit Data Store** (the cockpit's own PostgreSQL database). |
| Database or Catalog, Schema, View or Table | Together the full name, `DATABASE.SCHEMA.VIEW`, as the source system addresses it. All three are required. |
| Honeywell ID Column (Optional) | The column that says whose row it is, holding a Honeywell ID, e.g. `BUYER_EID`. A radar alert can only be built from intelligence that names one, because every alert is addressed to a person by Honeywell ID. |
| Who Can Use It | Function and role rows, like a capability's `visible_to`. **All Functions** and **All Roles** (stored as `*`) cover every function or role. A capability can declare the entry only if they share a function and role; a `*` on either side covers any. |

**Paste From JSON** on a new intelligence entry fills the form from its descriptor, the JSON that
**Create Draft** saves (keys `intelligence_id`, `display_name`, `description`, `source_system`,
`source_database`, `source_schema`, `source_object`, `honeywell_id_column`, `visible_to`).

It goes through the same review as a capability: **Create Draft**, **Submit for Review**, approved or
rejected by a cockpit admin, and **New Version** to change it. Proposals wait on the **Proposals** tab. An approved
change reaches routing at the router's next registry refresh; nothing needs a restart.

### The Verification Badge

Users see a small check-seal badge after a capability's name on its answers when it meets the
IT-Certified standards. Hovering or focusing the badge shows: "IT-Certified: this agent meets
IT-Certified Standards. This does not mean its answers are more accurate than other agents'."

When a function's orchestrator writes its answers, the header names the orchestrator instead, and
the badge moves into the pill beside it, next to the agent's name. With several agents the pill
counts them ("3 Agents · 2 IT-Certified"), and Agents in This Answer lists each one as IT-Certified
or Not IT-Certified.

The Hub decides it on every answer. Both are needed:

| Standard | How the Hub checks it |
|---|---|
| Built on `CockpitAgent` | The answer says it came from the class. A 2.0 reply carries `agent: {"class": "CockpitAgent"}`, which the orchestrator passes on as `agent_class`; with `CONTRACT = "1.0"` the envelope carries `agent_class: "CockpitAgent"` itself (`agent-class.md` §8). |
| Declares intelligence | The capability's live registry entry lists at least one approved intelligence entry in `intelligence`. |

Neither is required for approval. A capability without them is approved and routed as usual, with no
badge. A capability cannot set the badge itself: the Hub overwrites it. The standards may change.

**Checking it.** When you submit a capability for review, the Hub sends it one test question and
records whether the answer says it came from `CockpitAgent`. The check never blocks the submit.
The capability's page in Workbench → **Capabilities** shows a **Verification** strip: whether its answers
show the badge, each standard with the latest check, and a **Check Verification** button that runs the
check again. The Registry list marks verified capabilities with the same seal. When a check fails,
its message says why:

| The check says | Cause | Fix |
|---|---|---|
| "The test question failed (not_an_envelope)." | The orchestrator is older than `2026.11.22` and cannot read the 2.0 reply the class sends by default. | Ask the platform team to update the orchestrator, or set `CONTRACT = "1.0"` on the class. |
| "The router refused the agent's answer as carrying an unknown field. The orchestrator here is older than 2026.11.09; sync it, then check again." | A 1.0 envelope reached an orchestrator older than `2026.11.09`, which does not list `agent_class`. | Update the orchestrator. |
| "The agent answered, but not from CockpitAgent: its answer carries no agent_class. An agent on an older cap_commons also answers this way." | The agent is written by hand, or runs an older `cap_commons`. | Restart the agent after `CAP_COMMONS` is updated, or adopt the class. |

**Override.** A cockpit admin can force the badge on or off for a capability (**Force On**, **Force Off**),
with a reason. The override decides the badge whatever the standards say, for every revision, until an
admin clears it (**Clear Override**). Answers pick up a change within 30 seconds.

---

## Step 10: Submit for Review

You register the capability yourself, in the Workbench. A cockpit admin of IT reviews and approves it.
You need the cockpit developer or cockpit admin role to create, edit, submit or delete an entry in
any registry; other roles can read entries but not change them.

1. Open Workbench → **Capabilities** and select **New Capability**. To start from the JSON in step 9,
   select **Paste From registry.json**, paste it, and select **Fill the Form**.
2. Fill the form, section by section:

   | Section | What goes in it |
   |---|---|
   | 1 Identity | **ID** (`subagent_id`; it cannot be changed later) and **Name** (`display_name`) |
   | 2 Routing | **What It Answers** (`description`), **Not For** (`not_for`), **Tools** and **Data Sources** |
   | 3 Who Can Use It | One row per function and role (`visible_to`), with optional tags. **Add Role** adds a row. The capability is offered in every function a row names; **All Functions** (stored as `*`) offers it in every function, and **All Roles** (also `*`) to every role. Any developer can name any functions. These rows also decide where the capability is filed: under its one function, or under IT when it names more than one. |
   | 4 Suggested Questions | At least three. **Add Question** adds a row. |
   | 5 Connection | **Type** (LLM Mesh Agent or Webapp Backend), then **Mesh Agent ID** and **Project Key**, or **Endpoint URL**. **Check Connection** asks DSS whether the agent is in that project. |
   | 6 Intelligence, Actions and Radar Alerts | The approved entries you read, propose and own |
   | 7 Options | **Users Can Ask It Directly** (`on_demand`) and **Reads Files Users Attach** (`reads_attachments`) |

3. Select **Create Draft**. The draft opens on the capability's page, where you can edit it and
   select **Save**. Every save is tidied by the Hub the same way, whether it comes from the form,
   the JSON view, **New Version**, Registration Ops or an import: blank questions, blank list items,
   rows without a role and a blank **Not For** are left out.
4. Select **Submit for Review**. The Hub runs its checks, in this order, and refuses the submit with
   the first problem it finds; the draft stays a draft so you can fix it.
5. A cockpit admin of IT selects **Approve and Publish**, or **Reject** with a reason; cockpit admins of
   other functions do not approve capabilities. An approved entry reaches routing at the router's next
   registry refresh; nothing needs a restart. To change a live entry later, select **New Version**. An
   entry that names more than one function, or All Functions, is approved only on the LLM Mesh
   connection, and only once its CockpitAgent check has passed (**Verification** on its page), so its
   tools run as each user.

### What a Proposal Changes

A draft or an entry in review opens with **Changes From Published** above its form. It compares the
entry with the version published now, which approval would replace, and lists each field that
differs under its label on the form:

- **Text:** removed words struck through, added words highlighted.
- **Lists** (tools, suggested questions, intelligence): each item added or removed, or "Same items,
  in a new order".
- **Rows** (Who Can Use It, parameters, escalation steps): each row added, removed or changed, with
  the fields that changed in it.
- **Single values and switches:** the old value, an arrow, the new value.

The header gives the count ("4 fields changed") and the published version's date. A field left blank
on both sides is not a change. An entry never published shows **New Entry** and the fields it fills
in. On a draft the panel compares what was last saved, not unsaved edits, so select **Save** to
update it. The **Proposals** tab shows the same count on each proposal, under its name.

The panel appears the same way on actions, intelligence, radar alerts, reports, orchestrators and
Administration → Settings.

### Worked Example: The Submit Checks

These are the messages a submit returns, from submitting the step 9 entry with one thing wrong at a
time:

| What was wrong | The Hub says |
|---|---|
| `subagent_id` is `global_rebalance` | This fragment would be refused by the orchestrator: global_rebalance: id must match sa_<org>_<capability>, snake_case |
| No `not_for`, and no "Not for:" clause | This fragment would be refused by the orchestrator: sa_isc_global_rebalance: declare not_for, or keep a 'Not for:' clause in description |
| Two suggested questions | This fragment would be refused by the orchestrator: sa_isc_global_rebalance: on_demand capability needs at least 3 suggested questions |
| `Who plans {{material}}?` | Suggested question 2: '{{material}}' is not a placeholder this platform reads. Write the entity in angle brackets, lowercase words matching the column name, e.g. 'Who is the planner for material <material number> at plant <plant>?'. |
| No connection | This capability has no respond connection. Add one under Connection: the LLM Mesh agent or webapp that answers its questions. |
| A Mesh connection with no project key | The respond connection is an LLM Mesh agent with no project_key. Name the DSS project that owns the agent, e.g. SA_ISC_ARC. |
| A webapp connection with no URL | The respond connection is a webapp backend with no endpoint. Give its URL. |
| `intelligence: ["intel_isc_unknown"]` | intel_isc_unknown is not an approved intelligence entry. |
| An approved entry your rows do not share | intel_isc_… is not available to this capability's functions and roles: its Who Can Use It rows share no function and role with this capability's. |
| `role: "astronaut"` | Not in the cockpit's lists: role astronaut. Only the functions, roles and tags in cockpit_function, cockpit_role and cockpit_scope_tag can be used. |
| An agent DSS does not list | The respond connection: No agent aCZaQVeR in project SA_ISC_GLOBAL_REBALANCE. Check both against the agent's page in DSS. |
| **Reads Files Users Attach** ticked, and the agent does not open the test file | This agent is marked as reading files users attach, but it did not open the test file it was sent. … Untick "Reads Files Users Attach", or see the Reading Attached Files guide. |

The form catches the first three connection problems and a missing **Not For** before it sends
anything. When every check passes, the entry becomes **In review**, and the verification check runs
(above).

The reviewer checks the entry for the id format, the exclusions clause, `visible_to`,
`suggested_questions`, and overlap with an existing agent's subject. An overlapping description is
returned for a rewrite. When two agents claim the same questions, the routing result between them is
unpredictable, and tuning does not fix it. Before you submit, make sure that `cockpit_services` has
**Read project content** on your project (step 2a) and that the five cases from step 6 answer as you
expect.

---

## Actions and Reports

A capability can do two things beyond answering, and each has its own walkthrough. Neither is part of
getting started, and this guide does not define them. This section states what each one is and which
walkthrough to read. The steps above are the same whether or not you build either one.

### Actions

Your capability proposes an action. It never writes. The descriptor (title, parameters, the sentence
a person confirms) is stored once in the action registry, and your registry entry declares which
actions you may propose. Each request carries that list as `action_catalog`, and a `CockpitAgent`
binds `propose_action` to it; you write no code for it. A required value the agent does not know is left
blank for the user when it is editable, and asked for first when it is not. A guessed value on a
confirmed action produces an incorrect write the user has approved.

`creating-an-action.md` is the walkthrough.

### Reports

A report is a template registered in the Report Registry (Workbench → Registration → **Reports**) and
reviewed by a cockpit admin. Your agent fills it: once a template naming your capability is approved,
every request carries it, `build_report` is bound, and the agent supplies the data and the written
parts. A person generates the report from the Reports screen with **Generate**, or by asking your
agent in the chat. You write no code for the report; your data tools must return the rows it needs.

`creating-a-report.md` is the walkthrough.

## When It Misbehaves

| Symptom | Usual cause |
|---|---|
| The user sees a generic failure | Your code raised an error. On `CockpitAgent`, `guarded_run` catches the error, and the traceback is in your log, not on screen. In a capability written by hand with no try/except in the route, the error stays in your process. Add a try/except. |
| A chart came out as a table | A hand-built plan asked for a chart its data cannot draw; a line chart needs a time dimension, for example. The agent's own `show_chart` call is refused instead, so the model asks again. `blocks.md` §4 lists what each type needs. |
| `result_set_from` is refused with "no stored tool result named 't1'" | Your data tool returned a plain list, which is not stored. Return `{"columns": [...], "rows": [...]}` (step 3). |
| The agent declined a question you expected it to answer | It called `cannot_answer`. Its reason is the reply's `reason` and is in the trace. Make your `INSTRUCTIONS` and tool docstrings say that this subject is yours. |
| Every answer fails with `not_an_envelope` after you adopted the class | The orchestrator is older than `2026.11.22` and cannot read the 2.0 reply. Set `CONTRACT = "1.0"` until it is updated (step 5). |
| The card has no switch to another view | The agent did not list one. A table or chart offers only the views named in `views`. |
| The first question raises a `KeyError` or `IndexError` | The cause is usually `history`. On a first turn it is `[]`, and a body you build yourself may leave it out, so code that indexes it directly fails. Set a default at the top of the handler. See *The Session Context*. |
| A chart or paragraph that the agent requested is missing from the answer | The block tool refused the call and returned an error. Check the Logs tab, or the reply's `trace`, for the tool result and the error it reported. Alternatively, a loop written by hand appended the error instead of skipping it. |
| A proposed action is missing from the answer | `package()` dropped it. Search the log for `action block dropped`: `reason=unknown_action` means the request's `action_catalog` does not hold that id (it is not approved, not declared on your entry, or switched off); `reason=no_confirm_copy` means its registry entry has no confirmation text. |
| `TypeError: string indices must be integers` from `package()` | This occurs only in loops written by hand. Data tool output is going into `plan`. The loop is missing the `if name in BLOCK_TOOL_NAMES` check, so a data tool's rows are appended as if they were a block. The class cannot produce this error, because it builds `plan` from the block tools only. |
| A chart or table is missing | The agent referred to a `result_set_id` that it never created. Check the Logs tab for the order of tool calls. |
| A report is not on the Reports screen | Its template is not approved, or no audience row matches the person. Check Workbench → Reports. |
| You receive questions that are not yours | Your registry entry's `description` is too broad, or its `not_for` is missing or vague. |
| A new project has never answered, and the user sees **Service Not Responding** ("The service that answers this is not responding right now. Please try again in a few minutes.") | The cause is a `403`: the `cockpit_services` or `ai-cockpit-users` group has no grant on the project. Open **... → Security → Permissions** in your project, and add both groups with **Read project content**. See step 2a. |
| Every call returns 401, and your webapp log is empty | DSS rejected the call before your code ran. Either **Allow querying this webapp through API** is off (step 7), or the orchestrator's service key has no grant on your project (step 2a). The empty log identifies this case. If your code had run, the log would contain a line. |
| The capability does not start | The cause is usually the `CAP_COMMONS` import (step 2.2). Check the log for the traceback. |
| The agent says that it cannot read an attached file | One of the three project variables `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY` or `COCKPIT_HUB_INGEST_CREDENTIAL` is missing. The agent's answer and the log name which one. Set it and restart the agent. A file is also refused after 24 hours, or when it belongs to another session, and the user must attach it again. See `attached-files.md` §8. |
| The agent says that it can't read the attachment content at all | Your capability is written by hand and does not bind the file tool. See `attached-files.md` §4. |
| No requests reach you | Check what your registry entry declares. A Mesh door needs the agent id and project key. An HTTP door needs the URL and a running webapp. Then check that `CAP_COMMONS` is in `external-libraries.json`. A failed import makes every call fail. |
| The answer is one long paragraph | Your agent answered in prose instead of building blocks. Check that the block tools are bound and that `instructions()` wrapped your domain text. |

---

## Worked Example: Global Rebalance

This is a complete capability on `CockpitAgent`. It has two parts: the capability, in your project
library, and the Code Agent that DSS runs.

### The Capability

Save this file in your project library, under **Libraries**, as `python/rebalance_lib/agent.py`.

```python
"""Global Rebalance: an AI Cockpit capability on CockpitAgent."""

import dataiku
from dataiku import SQLExecutor2
from dataiku.sql import Constant, Dialects, toSQL
from langchain_core.tools import tool

from commons.agent import CockpitAgent


def _table(dataset_name, columns, material, order=""):
    """Rows for one material, as the {"columns", "rows"} table the agent can store."""
    ds = dataiku.Dataset(dataset_name)
    table = ds.get_location_info().get("info", {}).get("quotedResolvedTableName")
    value = toSQL(Constant(str(material)), dialect=Dialects.SNOWFLAKE)
    select = ", ".join('"%s"' % c for c in columns)
    sql = f'SELECT {select} FROM {table} WHERE "material" = {value} {order}'
    reader = SQLExecutor2(dataset=ds).query_to_iter(sql)
    return {"columns": columns, "rows": [list(row) for row in reader.iter_tuples()]}


@tool
def inventory_by_site(material: str) -> dict:
    """Get on-hand quantity and weeks of cover by site for a material.

    Input is a material number. Returns a table with columns site, on_hand and weeks_cover.
    """
    return _table("inventory_position", ["site", "on_hand", "weeks_cover"], material)


@tool
def demand_by_site(material: str) -> dict:
    """Get the next eight weeks of demand by site for a material.

    Returns a table with columns week, site and units. Week is an ISO date, so a result set
    built from it can be drawn as a line chart.
    """
    return _table("demand_outlook", ["week", "site", "units"], material, order='ORDER BY "week"')


@tool
def transfer_lead_times(material: str) -> dict:
    """Get transit days between sites that stock a material.

    Returns a table with columns origin, dest and transit_days. Use it before recommending a
    transfer, to check that the move arrives in time.
    """
    return _table("transfer_lanes", ["origin", "dest", "transit_days"], material)


class GlobalRebalance(CockpitAgent):
    SUBAGENT_ID   = "sa_isc_global_rebalance"
    DISPLAY_NAME  = "Global Rebalance"
    INSTRUCTIONS  = """\
You are the Global Rebalance capability for supply planners.

You answer questions about inventory position, demand outlook, and whether
material should be moved between sites to cover a shortage.

Not for: supplier performance, purchase order pricing, or quality issues.
Those belong to other capabilities and are routed there.

Check lead times before recommending a transfer. A move that arrives after the
shortage is not a recommendation.
"""
    TOOLS         = [inventory_by_site, demand_by_site, transfer_lead_times]
    MODEL_ID      = "<your LLM id>"      # from project.list_llms()
```

`INSTRUCTIONS` is the domain part of the prompt only. The class appends the shared block guidance.
Keep its "Not for" line consistent with the `not_for` field in your registry entry.

### The Code Agent

In your project's Flow, open the Code Agent (step 2) and replace its code with this:

```python
from rebalance_lib.agent import GlobalRebalance


class MyAgent(GlobalRebalance):
    pass
```

This code is required, and it is the minimum: one import of your capability class from your project
library, and one class that subclasses it with `pass` as its body. Replace `rebalance_lib.agent` and
`GlobalRebalance` with your own module and class. Nothing else goes in the editor: instructions,
tools and actions belong on the capability class in your project library.

DSS runs the class in the editor that extends `BaseLLM`. On DSS, `CockpitAgent` already extends
`BaseLLM`, so `MyAgent` needs only `GlobalRebalance` as its base. It inherits `process()`, and DSS
calls that method on every request with the query, the completion settings and the trace.

### What a Run Looks Like

A planner asks *"Should we move MAT-4471 before Q3?"*

1. The agent calls `inventory_by_site`. The class stores the table as `t1`, and the model reads the rows with that id.
2. It finds low cover at one site and calls `demand_by_site` (`t2`).
3. Its instructions tell it to check transit time before it recommends a move, so it calls `transfer_lead_times` (`t3`).
4. In one response, it composes the answer: `result_set_from("position", source_id="t1", ...)` for the relevant sites, `result_set_from("demand", source_id="t2", ...)`, `say(...)`, `show_chart("position", "bar")`, `say(...)`, `show_chart("demand", "line")`.
5. Every call in that response built the answer, so the turn ends there. `package()` registers the result sets and adds the blocks in order, and the class returns them as the 2.0 reply, with the trace of every call. Step 6, "Worked Example: One Full Turn", runs exactly this turn and shows the reply.

The user sees a paragraph, a bar chart, a paragraph, and a line chart. A narrower question produces a narrower answer, possibly one `say()` and nothing else. The code is the same, and the agent decides the content.

A capability author writes the code above and a registry entry; reports are templates in the Report Registry, with no code. Everything else is inherited or imported. The loop, the block tools, the standard instructions and packaging are all in `cap_commons`. They are written once and are the same for every capability.

---

Next: `subagent-developer.md` is the reference. It covers worked situations with real payloads, registry entry standards, and the rules for agents that propose actions. `creating-a-report.md` is the ordered walkthrough, with a gate after each stage, for when the Reports section above does not give enough detail.

---

# The Agent Class

Guide `agent-class.md`, v65. Declare a capability and inherit its doors · what runs, in order

This document describes `CockpitAgent`: what you declare, what you inherit, and what runs. A
capability is an agent registered with AI Cockpit. A door is an endpoint that the platform calls.
`CockpitAgent` is a base class. A capability that subclasses it inherits its respond door, reachable
over the LLM Mesh and over HTTP.

Authority order: `cap_commons/commons/agent.py` → `cap_commons/tests/agent_check.py` → this
document. Where this document and the code disagree, the code is correct.

> The class is tested against a scripted chat model in `agent_check.py` (92 checks) and
> `examples_check.py`, and runs live on DSS: the Capability Builder and Cockpit Platform Guide
> agents are `CockpitAgent` subclasses. §8 lists what the class does not do. §9 lists when a door
> should not use it. A door with no model can still use the class: it can subclass and override
> `run(ctx)`, because only the loop asks for a model.

---

## 1 · What You Declare

A capability is a subclass. Five attributes are enough for a working capability.

```python
from langchain_core.tools import tool
from commons.agent import CockpitAgent


@tool
def open_po_lines(plant: str) -> dict:
    """Open purchase-order lines for one plant, with days late and quantity.

    Returns a table with columns po, line, days_late and qty.
    """
    return {"columns": ["po", "line", "days_late", "qty"], "rows": warehouse.query(plant)}


class FulfillmentBuyer(CockpitAgent):
    SUBAGENT_ID   = "sa_b5_fulfillment_buyer"
    DISPLAY_NAME  = "Fulfillment Buyer"
    INSTRUCTIONS  = ("You answer a buyer's questions about open purchase-order "
                     "lines: what is late, by how much, and what can cover it.")
    TOOLS         = [open_po_lines]
    MODEL_ID      = "openai:gpt-5.4"
```

| Attribute | Required | What it is |
|---|---|---|
| `SUBAGENT_ID` | yes | The registry id. It is written on every envelope (the response object) and every ledger row. |
| `DISPLAY_NAME` | yes | The name in business language. The contract has no default, and without it the user interface (UI) shows an unlabelled source. |
| `INSTRUCTIONS` | yes | The domain part of the prompt. The class appends the shared block guidance, so do not restate it. |
| `TOOLS` | no | Your data tools. These must be LangChain tools, not functions. A plain function binds as nothing, and the model never calls it, so the class refuses it at import. |
| `MODEL_ID` | to run | The id of the LLM that this capability uses, as `project.list_llms()` shows it. The class asks Dataiku DSS (Data Science Studio) for that LLM when a turn needs it. |
| `MODEL_FACTORY` | no | `() -> model`. Overrides `MODEL_ID`. It may return a DSS LLM handle or a LangChain chat model. A test passes one as a constructor argument, so that a turn runs with no DSS and no model. |
| `MAX_ITERATIONS` | no | How many model calls one turn may make. Default 10. The last call is made without tools, so the model answers with what it has. |
| `SAY_TOOL` | no | `True` (default) binds `say()`, so text can sit between tables, charts and code. `False` leaves it out: the model's final reply becomes the only text, placed after every other block. |
| `STOP_WHEN_COMPOSED` | no | `True` (default) ends the turn after a response that only composed the answer, with no error, instead of one more model call for the model to stop. Applies only while `SAY_TOOL` is on. See §4. |
| `ACTIONS` · `ACTION_CATALOG` | no | Only when a request carries no `action_catalog` (local tests). See §6. |
| `CODE_BLOCKS` | no | `True` binds `show_code`, which shows the user a labelled piece of code to copy. Default `False`. See `blocks.md`. |
| `block_tools(ctx)` | no | A method. Return tools whose result is a block of the answer, `{"block": <type>, ...}`, rather than data. They are bound with the shared block tools. Default: none. See `blocks.md`. |
| `file_change_reader(ctx)` | no | A method. Return a function `read(project_key, path)` to bind `propose_file_changes`, which proposes changes to a Dataiku project library for the user to apply. Default: returns `None`, and the tool is not bound. See `blocks.md`. |
| `HUB_CONNECTION` | no | A `commons.hub.HubConnection`. Overrides the default connection that attached files are read through. A test sets one, or a capability with a non-standard connection. See §7b. |
| `CONTRACT` | no | The format of the answer. `"2.0"` (default) is the agent reply: findings, data with lineage, items, the order they were composed in and a trace. `"1.0"` is the envelope with blocks. The user sees the same answer either way. Set `"1.0"` to hold a capability back, or when the orchestrator is older than `2026.11.22`, which refuses 2.0. See `agent-reply.md`. |
| `VERSION` | no | Your capability's own code version, a string. Reported in `agent.version` on a 2.0 reply. |
| `TRACE_MODEL_TEXT` | no | `True` records the model's own text on each model step of a 2.0 reply's trace. Default `False`. |

`CockpitAgent` imports `dataiku` in four places, none of them when `commons/agent.py` loads.
`model()` imports it when a turn needs the LLM. `_trace_callbacks()` imports DSS's LangChain tracer
when a turn has a trace, and skips it when DSS does not have one. `BaseLLM` and
`TicketImpersonationContext` are imported inside a `try` that falls back when DSS is not there, so
on DSS `CockpitAgent` is a `BaseLLM`.

The rest of `cap_commons` must also import with no DSS present where it can, because executors,
scenarios, and every offline test import it. A module that only makes sense on DSS may import
Dataiku when it loads if it says why, with `DATAIKU_NATIVE = "<reason>"` at module level. Prefer a
call passed in, or an import inside the function that needs it. `tests/dependency_check.py` lists
every flagged module for triage, and fails on a Dataiku import in a module that is not flagged, a
flag with no reason, a flag on a module that imports no Dataiku, or a module that is not flagged
importing a flagged one when it loads.

`__init_subclass__` checks the following at import. Each check names the mistake when the module
loads, instead of failing later at run time:

- a missing required attribute
- a `TOOLS` entry that is not a tool
- an `ACTIONS` entry absent from `ACTION_CATALOG`
- a `CONTRACT` other than `"1.0"` or `"2.0"`
- an override of `process()`

`abstract=True` exempts a shared base class from all of these checks.

---

## 2 · How It Is Reached

You never call the loop. DSS calls `process()`, and a webapp route calls `handle()`. The subclass
inherits both methods.

```python
# The DSS Code Agent editor, in full:
from rebalance_lib.agent import GlobalRebalance


class MyAgent(GlobalRebalance):
    pass
```

This code is required, and it is the minimum: one import of your capability class from your project
library, and one class that subclasses it with `pass` as its body. Replace `rebalance_lib.agent` and
`GlobalRebalance` with your own module and class. Nothing else goes in the editor: instructions,
tools and actions belong on the capability class in your project library.

DSS runs the class in the editor that extends `BaseLLM`. On DSS, `CockpitAgent` already extends
`BaseLLM`, so the editor class needs only your capability class as its base.

```python
# Or a webapp route, in full:
@app.post("/respond")
async def respond(request: Request):
    return GlobalRebalance().handle(await request.json())
```

To move a capability to a different transport, change its registry entry. Its code does not change.

> Do not override `process()`. The class refuses the override at import. An override skips the
> context parse and the serialisation. The result is a capability that answers
> nothing and reports no error. Override `run(ctx)` instead.

---

## 3 · What Runs, in Order

```python
def process(self, query, settings=None, trace=None):
    # Held for this turn only: the trace, the completion settings, and the
    # caller's ticket from query["context"]["dkuCallerTicket"]. See §4.
    try:
        ctx = self.parse_query(query)                  # the Hub's context, out of one message
    except ValueError:                                 # unreadable: no body, so no caller
        return self.to_result(error_answer("invalid_request"))
    return self.to_result(self.guarded_run(ctx))      # {"text": <the answer as JSON>}


def guarded_run(self, ctx):
    try:
        envelope = self.run(ctx)
    except Exception:                                  # anything below becomes an error answer
        logger.exception(...)
        envelope = Envelope(...).error("capability_error", ...).finish()
    if self.CONTRACT == "1.0":
        return envelope                                # stamped with agent_class
    reply = from_envelope(envelope)                    # the 2.0 reply, the default:
    reply["agent"], reply["trace"] = ..., ...          # class, version, prompt_version; every step
    if reply_contract.validate(reply):                 # its own contract refuses it
        return error_reply("invalid_reply")
    return reply


def run(self, ctx):
    plan = self.compose(ctx)                           # 1 · the loop
    plan = self.after_plan(plan, ctx)                  # 2 · what the model gets no vote on
    return blocks.package(                             # 3 · plan -> envelope
        ctx, self.SUBAGENT_ID, self.DISPLAY_NAME, plan,
        action_catalog=self.action_catalog(ctx))
```

`handle(body)`, the HTTP door, returns `guarded_run`'s answer unwrapped.
`run()` always returns a 1.0 envelope; only `guarded_run` (and so `process()` and `handle()`)
returns the 2.0 reply. Test through `handle()` to see what the platform receives.

The base class defines the sequence, and the sequence is fixed. A subclass supplies the steps, but
it never orders them. If you define `brief()`, the base calls it before the loop. If you define
`after_plan()`, the base calls it after the loop. You can change what each one does, but not when
it runs. To change the order, override the sequencer. `compose()` replaces the loop, and `run()`
replaces the whole turn.

`package()` builds the envelope. It performs these steps:

- It validates every block against the catalogues.
- It moves result sets out of the plan into `result_sets`.
- It keeps the block order that the model chose.
- It carries `trace_id`, `session_id` and `request_id` through from `ctx`.

These ids connect the turn to the decision record, the interaction ledger, and the transaction
chain. An envelope built by hand without `ctx`, as `Envelope(subagent_id, display_name)`, creates
a new `trace_id`. The turn is then disconnected from all three records, and nothing reports an
error.

---

## 4 · The Loop

```python
def compose(self, ctx):
    sources = SourceStore()                         # this turn's stored tool tables
    tools, block_names = blocks.all_tools(          # your tools + the shared block tools
        list(self.tools(ctx)),
        action_catalog=self.action_catalog(ctx) or None,
        subagent_id=self.SUBAGENT_ID,
        include_say=self.SAY_TOOL,
        sources=sources)                            # binds result_set_from
    by_name = {tool.name: tool for tool in tools}

    chat = self.chat_model(settings)                # LangChain chat model, DSS settings applied
    with_tools = self.bind_tools(chat, tools)
    messages = list(self.brief(ctx))                # system, prior turns, record, question

    plan = []
    for iteration in range(1, MAX_ITERATIONS + 1):  # 10
        last = iteration == MAX_ITERATIONS
        if last:
            messages.append(HumanMessage(LIMIT_REACHED))  # "no more tools; answer in prose"
        response = (chat if last else with_tools).invoke(messages)
        calls = [] if last else self.tool_calls(response)
        if not calls:                                # it stopped asking: the answer is composed
            if response.content and keep_final_reply:     # see "The final reply" below
                plan.append({"block": "text", "markdown": response.content})
            return plan
        messages.append(response)
        composed, only_blocks = [], True
        for call in calls:
            output = self._call_tool(call, ...)      # traced; run as the caller; never raises
            if call["name"] in block_names and "error" not in output:
                plan.append(output)                  # the full block joins the answer
                composed.append(output)
                seen = blocks.ack(output)            # the model reads a short acknowledgement
            elif call["name"] in block_names:
                only_blocks, seen = False, output    # a refusal: the model reads it and corrects
            else:
                only_blocks = False
                seen = sources.add(call["name"], output)  # stored; the model reads it with a source_id
            messages.append(ToolMessage(tool_call_id=call["id"], content=json.dumps(seen)))
        if self.SAY_TOOL and self.STOP_WHEN_COMPOSED and only_blocks and blocks.answers(composed):
            return plan                              # composed, no errors: no extra call to stop
    return plan
```

### What the Chat Model Is

`chat_model()` asks DSS for your `MODEL_ID` and converts it with
`as_langchain_chat_model(completion_settings=settings)`, using the completion settings DSS passed
to `process()`. `bind_tools()` attaches the tools. `invoke(messages)` sends the whole conversation
and returns the model's reply, which carries either tool calls or prose.

### The Conversation Grows Through the Loop

The model keeps no state between calls. Each pass sends the whole conversation again. This is how
the model sees what its own tool calls returned:

```
invoke #1   system  You answer a buyer's questions about late PO lines…
            user    which P2 lines are late?
            -> the model asks for: open_po_lines

invoke #2   system  …
            user    which P2 lines are late?
            ai      (the tool call)
            tool    {"source_id": "t1", "rows": [{"po": "4500071388", "days_late": 11}]}
            -> the model asks for, in one response:
               result_set_from("late", source_id="t1", filters=[days_late > 0])
               say("One line is 11 days late.")
               show_table("late")
            -> every call composed the answer and none failed. The loop ends here,
               with no third call.
```

The model reads a short acknowledgement for each block tool, for example
`{"ok": true, "result_set_id": "late", "rows": 1, "columns": [...]}`, not the block itself. The
rows are already in the conversation once, as the data tool's result; sending them back again would
make every later model call re-read them.

Each tool result goes back as a `ToolMessage` tied to its call by `tool_call_id`. A model client
rejects a tool result it cannot match to a call.

### The Last Call Is Made Without Tools

If the model is still calling tools at `MAX_ITERATIONS`, the last call is made without tools, after a
user message telling it so (`LIMIT_REACHED`). It is a user message, not a system one, because some
providers refuse a system message that is not first. The model then has to answer with what it has.
If it answers in prose and composed no text, the prose becomes a text block. A model that never stops calling tools therefore still produces an answer, and
the turn does not hang.

### Ending the Turn Once the Answer Is Composed

With `say()` bound, the turn ends after a response whose tool calls all built the answer, with no
error and at least one block other than text (a table, chart, metric, code, action, report, email,
suggestion or question). A response of text alone does not end the turn: it is often an
introduction, such as "here is the skeleton:", with the pieces it introduces still to come. Without this rule the
model would need one more call just to stop, and that call re-reads the whole conversation. A
response that only stored result sets does not end the turn, because nothing is shown yet.

One exception: if a `result_set_from` in that response matched no rows, or was cut at the 500-row
limit, the turn does not end. The model wrote its text in the same response, before it saw the
result, so it gets one more call to read the acknowledgement and add a correction with `say()`.

The model is told about this rule only when it applies (see "What `brief()` carries"), and is told
to compose the whole answer in one response. If a capability's answers come out cut short, set
`STOP_WHEN_COMPOSED = False`. The IT Guides agents do: their answers alternate text and code pieces,
which models often send over several responses.

### The Final Reply

| `SAY_TOOL` | What happens to the model's closing prose |
|---|---|
| `True` (default) | Kept only when nothing was composed, or when the limit cut the model off before it wrote any text. Otherwise it would repeat what `say()` already said. |
| `False` | Always kept, as the answer's only text, after every other block. The loop does not end early, because the text has to be asked for. Text cannot sit between a table and a code block. |

### Stored Tool Results and `result_set_from`

When a data tool returns a table, the loop stores it under a source id (`t1`, `t2`, …) and adds the
id to the result the model reads. The model then builds a result set with `result_set_from`, naming
the rows by filters, instead of retyping them into `create_result_set`. The rows are read from the
stored table in code, so every row shown is one the tool returned, and the model writes a few words
instead of every value.

A tool result counts as a table when it is either:

- `{"columns": [...], "rows": [...]}`, with columns as names or `{"name": ...}` objects and rows as
  lists or records; or
- a dict holding lists of records, such as `{"lines": [{...}, {...}]}`. One list is stored as `t1`;
  several are stored as `t1.<key>` each.

A result with no table is not stored and reaches the model as before. One store is made per turn,
so one request can never read another's rows. `create_result_set` stays for values the model
worked out itself. See `blocks.md` for the tool's arguments.

### When the Orchestrator Writes the Answer

A request with `composer: "orchestrator"` asks for findings and data instead of a laid-out answer,
because the orchestrator writes what the user sees. The class handles it; your tools and
instructions do not change. It applies only while the class answers in the 2.0 reply; with
`CONTRACT = "1.0"` the request is answered with blocks as before.

| | Usual turn | `composer: "orchestrator"` |
|---|---|---|
| System prompt | `INSTRUCTIONS` with `BLOCK_INSTRUCTIONS` | `INSTRUCTIONS` with `FINDINGS_INSTRUCTIONS`: gather, then reply with findings in plain text |
| Layout tools (`say`, `show_table`, `show_chart`, `show_metric`, `result_set_from`) | Bound | Not bound |
| Data, `suggest`, action, email, document, report, question and decline tools | Bound | Bound. The agent's suggested questions are input the orchestrator offers with the answer. |
| `draft_email`, `build_document` | Bound | Bound, unless the request's `orchestrator_owns` names `email` or `file`: then that tool is not bound, and `FINDINGS_INSTRUCTIONS` tell the model to report what the email should say and who it goes to, or to gather every row the file should hold (`blocks.OWNED_TOOLS`, `blocks.findings_instructions`). |
| `propose_action` | Bound when the request carries actions | The same, unless the request's `orchestrator_owns` names `action`: then the tool is not bound, and the model is shown its actions in a system message and told to recommend one in its findings, by its id, with the values it knows (`blocks.actions_brief`). |
| `build_report` | Bound when the request carries a template of this agent | The same, unless the request's `orchestrator_owns` names `report`: then the tool is not bound and `report_table` is bound in its place. The model is told to hand over each result set the report needs under its exact id (`report_table` for a tool's whole stored result, `create_result_set` for rows it worked out) and to give in its findings the inputs it used and the facts each written part should hold (`report_templates.brief`). |
| Tables | Only those the model stores with `result_set_from` | Every table a data tool returned, as a result set named after its source id (`t1`, or `t1_<key>`), with its lineage. Every table is passed on whole. A table of 500 rows or fewer travels in the reply; a larger one, up to 100,000 rows, is kept in the Hub for this session and passed by reference (`dataset_id`, `row_count` and a summary of every row, no rows), and the orchestrator computes over every row of it in the Hub. A table that cannot be kept is left out and logged. `result_set_from` refuses a selection that would cut rows unless the model gives `sort_by` with a `limit` of 500 or fewer. When the request lists stored tables (`datasets`, or `dataset_id` in `earlier_findings`), the class binds `query_dataset`, which reads up to 500 rows of a filtered, grouped or sorted query run in the Hub. |
| `ask_user` | A question to the user | The same, unless the request's `orchestrator_owns` names `questions`: then the tool and `FINDINGS_INSTRUCTIONS` say the question goes to the orchestrator (`blocks.findings_instructions`). The reply is `needs_input` either way; the agent is asked again with the answer in `task`. |
| The model's closing text | Kept as the answer's text when `SAY_TOOL` allows | The reply's `findings` |
| `agent.prompt_version` | Fingerprint of `system_prompt()` | Fingerprint of `findings_prompt()` |
| `agent.prompt` | The text of `system_prompt()`, shown in Traces | The text of `findings_prompt()` |
| `agent.saw` | The messages `brief()` returned, as the model received them on its first call; the instructions are marked, not copied, and the date line after them is kept as the marked message's `text` | The same |
| `agent.tools_offered` | Every tool bound for the turn | Every tool bound for the turn, without the layout tools |

The fewer tools and calls save model time and tokens: the model no longer spends a call on each
part of the layout. A table the model re-read with `read_earlier_table` is not passed back, since
the orchestrator already holds it.

### Running As the Caller

The platform passes the caller's DSS ticket with each Mesh call, and DSS hands it to `process()` in
`query["context"]["dkuCallerTicket"]`. A ticket is a short-lived credential that identifies the
signed-in user. The class runs every tool call inside DSS's
`TicketImpersonationContext(ticket)`, so the `dataiku` calls a tool makes (datasets, SQL, the API
client) use the CALLER's permissions, not the agent's. A tool needs nothing extra:

```python
@tool
def open_po_lines(plant: str) -> dict:
    """Open purchase-order lines for one plant, with days late and quantity."""
    df = dataiku.Dataset("PO_LINES").get_dataframe()      # read as the caller
    return {"columns": list(df.columns), "rows": df.values.tolist()}
```

- Impersonation covers `dataiku` calls only. A tool that connects to a system with its own stored
  credentials still reads as those credentials.
- **A tool never runs as the agent.** With no ticket (the HTTP door, or a call made outside a user's
  request) or on a DSS with no `TicketImpersonationContext`, every tool call is refused. The model is
  told the data could not be read, the tool's span records the error, and the step is recorded as
  failed. Use the LLM Mesh door for any capability with tools.
- The DSS connection must use per-user credentials (for Snowflake, per-user OAuth) for the database to see
  the caller. A connection with one shared stored credential reads as that credential, even under
  impersonation.
- In a unit test outside DSS there is no ticket, so tools are refused. Import
  `cap_commons/tests/caller_fixture.py` and call `caller_fixture.allow()` at the top of the test to run
  them inside a stand-in impersonation.

A tool that needs the raw ticket, for example to pass it to another service, can still declare an
argument named `dku_caller_ticket`. Declare it as an injected argument, so the model never sees it
and cannot set it:

```python
from typing import Annotated
from langchain_core.tools import InjectedToolArg, tool


@tool
def open_po_lines(plant: str,
                  dku_caller_ticket: Annotated[str, InjectedToolArg] = None) -> dict:
    """Open purchase-order lines for one plant, with days late and quantity."""
    rows = warehouse.query(plant, ticket=dku_caller_ticket)
    return {"columns": ["po", "line", "days_late", "qty"], "rows": rows}
```

The ticket is a credential: it is added after the tool's arguments are written to the trace, so it
never appears there.

### Searching a Knowledge Bank

**Only for a knowledge bank that is not export controlled and holds general business content**
(procedures, training, reference material any user of the capability may read). The pattern below
reads the knowledge bank as the agent, not as the caller, so every user who can reach the
capability can search all of it. Do not use it for an export-controlled knowledge bank or one with
per-user restrictions.

Loading a knowledge bank inside a tool fails with:

```
[Errno 13] Permission denied: '/data/dataiku/dss_data/tmp/ticket-folders/ticket-folder-.../knowledge-banks'
```

`as_langchain_vectorstore()` copies the index to local disk. Under impersonation it writes to the
caller's ticket folder, which the agent's process cannot write to. Impersonation changes the DSS
identity, not the operating-system user that owns the process. The DSS permission checks pass; the
file write fails.

Load the index once, outside impersonation. `tools(ctx)` runs at the start of each turn, before any
tool call and outside impersonation, so load it there and let the tool reuse it:

```python
# lib/python/<your_lib>/data_tools.py
import threading

import dataiku
from langchain_core.tools import tool

_VECTOR_STORE = None
_VECTOR_STORE_LOCK = threading.Lock()


def get_vector_store():
    global _VECTOR_STORE
    if _VECTOR_STORE is not None:
        return _VECTOR_STORE
    with _VECTOR_STORE_LOCK:
        if _VECTOR_STORE is None:
            project = dataiku.api_client().get_project("<KB_PROJECT_KEY>")
            kb = project.get_knowledge_bank("<KB_ID>").as_core_knowledge_bank()
            _VECTOR_STORE = kb.as_langchain_vectorstore()
    return _VECTOR_STORE


@tool
def search_procedures(question: str) -> dict:
    """Search the procedure documents. Returns ranked excerpts with their source file and page."""
    docs = get_vector_store().similarity_search(question, k=10)
    return {"results": [{"text": d.page_content, **d.metadata} for d in docs]}
```

```python
# lib/python/<your_agent>.py
class MyCapability(CockpitAgent):
    TOOLS = [search_procedures]

    def tools(self, ctx):
        get_vector_store()  # must load here: inside a tool it runs as the caller and fails
        return super().tools(ctx)
```

- **The comment on that call is required.** Without it, the call looks redundant and a later edit
  removes it.
- The search itself (`similarity_search`) still runs as the caller. It calls the embedding model
  through the DSS API, which impersonation supports.
- If the load fails, only that turn fails and the next turn retries.
- The index is cached for the life of the agent process. After the knowledge bank is rebuilt,
  re-save or restart the code agent.
- Do not load at module level: a failed load then stops the agent from starting.

### The Trace

Every model call and every tool call is a span on the DSS trace that `process()` receives:

| Span | Attributes |
|---|---|
| `Invoke LLM with tools` / `Invoke LLM without tools` | `llm_model`, `iteration`, `usage` (tokens), `llm_latency` (seconds), `stopped_when_composed` when the turn ended early |
| `Call the tools` | `iteration` |
| `Call a tool` | `iteration`, `tool_name`, `tool_args`, `tool_latency` (seconds), and `tool_error` + `error_message` when it raised |

When DSS provides its LangChain tracer, each model call is also passed it, so DSS records the
model call in its own format.

A tool that raises does not fail the turn. The error goes back to the model as `{"error": …}`, and
the span records it. Over the HTTP door there is no DSS trace, and no span is recorded.

The class also puts the same steps on the reply itself, in `trace`, on both transports (not with
`CONTRACT = "1.0"`): each model call, and each tool call with its arguments, time, status, row count and columns.
A failed turn still returns the steps up to the failure. `agent-reply.md` §6 lists the fields and
what a tool declares to add its intelligence entries and its generated query.

### The One Line the Loop Must Get Right

```python
if call["name"] in block_names and "error" not in output:
```

One invocation has three possible outcomes, and `block_names` distinguishes them:

| The model called | What happens |
|---|---|
| A data tool (one of yours) | It is not in `block_names` and never enters the plan. Its table, if it has one, is stored. The rows go back to the model with a `source_id`, and the user never sees them. |
| A block tool that succeeded | The block is appended to the plan. The order of appends is the order that the user sees. The model reads `blocks.ack(block)`, a short acknowledgement. |
| A block tool that refused | The tool returns `{"error": …}`, and the loop drops it. `package()` cannot render an error as a block. |

The `ToolMessage` append is outside that `if`. Every call gets a result back, including calls whose
output the user never sees. This is how a refusal corrects the model. The
model reads *"a line chart needs a time dimension"* as a tool result and calls again with `bar`.

> Call `tool.invoke(call["args"])`, never `tool.invoke(call)`. Passing the whole ToolCall returns
> a `ToolMessage`. `"error" not in <ToolMessage>` is `True` for any content. The guard above then
> never runs and reports no error, and every refusal is added to the plan.


---

## 5 · One Class, Both Transports

The same class answers over the LLM Mesh (`process()`) and over HTTP (`handle()`). Both run
`guarded_run` on the same body, so the answer is the same apart from the Mesh wrapper,
`{"text": <answer json>}`. To change transport, change the registry entry; the code does not change.

---

## 6 · Proposing an Action

A `CockpitAgent` needs no code for this. Every request the router sends carries `action_catalog`:
the actions this capability may propose, approved in the action registry AND declared on its
approved registry entry (Workbench → its entry → **Intelligence, Actions and Radar Alerts**). The class binds
`propose_action` to exactly those. An empty `action_catalog` means it proposes nothing. `ACTIONS`
and `ACTION_CATALOG` apply only when a request carries no `action_catalog`, as in local tests.

The model reads one tool, `propose_action`, listing each action's "when to propose it" and each
parameter's type, whether it is required, and whether the user can enter it. It proposes when the
conversation shows an action would help or when the user asks for one. It fills every value it knows;
a required value it does not know is left blank when the user can enter it on the form, and asked for
with `ask_user()` first when the user cannot. `package()` attaches the button text and the
confirmation sentence from the registry, so the model never writes them.

The Hub is the enforcement point, not the agent. It drops any action block outside that list, and it
executes only an action it offered this user, re-checking the offering capability and that no
read-only value changed.

**When the orchestrator builds the card.** Under the orchestrator workflow with `owns_actions` on, the
request's `orchestrator_owns` names `action` and the class does not bind `propose_action`. The model is
shown the same list of actions and told to recommend one in its findings, by its id, with the values
it knows. The orchestrator builds the card from every agent's findings under your capability, and the
Hub checks it as above. Your code and your registry entry do not change.


```json
{"type": "action", "action_id": "act_isc_create_transfer", "label": "Create transfer",
 "params": {"material": "MAT-1001", "qty": 240, "source_plant": "P4", "dest_plant": "P2"},
 "confirm_copy": "Transfer {qty} EA of {material} from {source_plant} to {dest_plant}."}
```

The model chose the action and filled the parameters. Everything that a person reads came from the
reviewed descriptor. The block grants no authority. These steps follow:

1. The user confirms.
2. The Hub (the AI Cockpit backend) checks the request, claims the card's retry key and applies the duplicate rule, so the action runs at most once (Tech Enablement §6l).
3. The RBE verifies the assertion and matches the caller against the descriptor's `visible_to`.
4. The executor writes.

A block that reaches the wrong user still cannot write.

---

## 7 · The Hooks

The base calls each hook at a fixed point. Override the hooks you need. You cannot change their
order.

| Hook | Called | Use it to |
|---|---|---|
| `brief(ctx)` | before the loop | add domain context to the messages. See below. |
| `tools(ctx)` | before binding | withhold a tool that this user is not entitled to. This removes the option before the model call, instead of in the prompt. |
| `action_catalog(ctx)` | before binding | restrict what this turn may propose |
| `chat_model(settings)` · `bind_tools` · `tool_calls` | in the loop | adapt to a model that is built or binds tools differently |
| `claims(ctx)` | when your own code calls it | read the caller's claims from somewhere other than `ctx["claims"]` |
| `to_result(answer)` | on the Mesh door | change the value handed back to the Mesh, `{"text": <answer json>}` by default |
| `after_plan(plan, ctx)` | after the loop | append a block that the model must not choose, such as a standing disclosure required by policy |
| `run(ctx)` | for the whole turn | compose deterministically and skip the loop |
| `file_change_reader(ctx)` | before binding | return `read(project_key, path)` to bind `propose_file_changes`; `None` (the default) binds nothing |
| `block_tools(ctx)` | before binding | bind your own block tools, whose results join the plan; none by default |
| `attachment_tools(ctx)` | before binding | change the file tools bound on a turn with attached files (`query_attachment` for tables and `read_attachment` for documents, by default) |
| `hub_connection()` | when a file is read | supply the `commons.hub.HubConnection` files are fetched through; `HUB_CONNECTION` does the same as an attribute |
| `report_templates(ctx)` | before binding | the approved report templates on the request, the **Generate** request and each template's automatic inputs |
| `system_prompt()` · `findings_prompt()` · `prompt_version()` | when the brief is built; on a 2.0 reply | the instructions with the shared guidance appended (`findings_prompt()` when the orchestrator writes the answer), and a 12-character fingerprint of the one used, reported in `agent.prompt_version` |

### What `brief()` Carries

`brief()` returns LangChain messages (`SystemMessage`, `HumanMessage`, `AIMessage`). An override
may also return or append `{"role", "content"}` dicts; the chat model accepts both.

A drill-in sends `source: "record"`. A drill-in is a click on an item in the user's attention
queue. Its question is the alert's opening question (or the user's own, or "Explain what this alert
is and what the user should do about it." when the entry has none), followed by the alert's details
as the radar showed them. Creating a Radar Alert, §4, shows the full request and brief for one alert. The default brief carries more than the
question:

| Role | Who wrote it | Where it comes from |
|---|---|---|
| `system` | you | `INSTRUCTIONS` with `BLOCK_INSTRUCTIONS` appended, then `STORED_RESULTS_INSTRUCTIONS` (how to use `result_set_from`), when the early stop applies `STOP_INSTRUCTIONS`, and last today's date: `Today is Monday 7 December 2026 (UTC).` (`commons.history.today_line`), so relative dates such as "6 days late" are right |
| `user` | the person | `params.question`, and the `user` turns in `history` |
| `system` | the code | the caller's Honeywell ID (`"The calling user's Honeywell (buyer, planner) ID is H123456."`), when `user_context.subject` is one: a capital letter and six digits |
| `system` | the code | when approved report templates name your capability: which reports the model can build, what each needs, and the one to build now after **Generate** |
| `system` | the Hub, through the orchestrator | when the request carries `memory`: the lessons approved for your capability, and the user's saved preferences, which the model follows unless the question says otherwise (`commons.agent.memory_brief`). Absent when memory is off, so the brief is unchanged |
| `user` | `brief()`, for the user | `"The user opened this record: {…entity_ref}"`, the tables earlier answers showed (as `e1`, `e2`, …), what other agents found earlier in the turn and their tables (as `o1`, `o2`, …, from `earlier_findings`), the outlines of any attached files, and a plain task when there is no question |
| `user` | the orchestrator | `task`, after the question: what the orchestrator wants from this agent, such as a follow-up or its part of a question several agents share |
| `assistant` | your capability, in an earlier turn | `history` entries where `role == "agent"` |
| `tool` | the code | every tool's return value, sent back inside the loop |

A history turn on the wire is `{"role": "agent" | "user", "text": …, "record": {…}}`, plus
`earlier_session` (for example `"Friday 4 December 2026"`) on a turn carried from an earlier session. `role`
identifies the speaker. The answering capability is inside `record`, not beside it. The Hub sends
up to 12 turns, each whole, all from the user's current conversation (it resets on page load,
**Clear** and sign-out). There is nothing further to fetch. This is all the conversation history
that a capability receives.

`brief()` renders each agent turn from its `record` with `commons/history.py`, not from `text`
alone. `text` is only prose; a turn that was a table, an offered action or a question has none. The
rendered line reads, for example, `[sa_b5] Two lines are late; table of 2 by po_line: 4500-10,
4500-20; showed "Late lines" (2 rows); suggested: …` or, after a question,
`[sa_inv] asked: Which plant should I check?`. The first turn from each earlier session starts
`(From an earlier conversation on Friday 4 December 2026.)`. The router reads the same records
through the same module.

**Earlier tables.** The Hub keeps each table an answer showed, up to its first 200 rows, on the turn
record. `CockpitAgent` loads them into the turn's source store as `e1`, `e2`, …, lists them in the
brief (id, title, who showed it, size, columns), and binds `read_earlier_table(source_id, columns,
filters, sort_by, descending, limit)`, which returns up to 200 matching rows to the model.
`result_set_from` accepts the same ids, so a follow-up can re-show rows without querying again. The
tables are a snapshot of what was shown; for current figures the model calls its data tools. The tool
is bound only when an earlier turn in the window showed a table with stored rows. A hand-written loop
can do the same with `commons.history.earlier_tables(history)` and `blocks.make_read_earlier_tool`.

Roles affect the model's behaviour. A model treats an `assistant` message as something it already
said. If you attribute a prior answer to the user, the model reads its own words as the buyer's.

---

## 7b · Attached Files and Asking Back

### Attached Files

A user can attach a table (`.csv`, `.xlsx`, `.xls`) or a document (`.docx`, `.pptx`, `.pdf`, `.md`,
`.txt`) of 5 MB at most to a message. The Hub stores it
against the session for 24 hours and sends its **outline** on every later turn of that session, as
`ctx["attachments"]`:

```python
{"attachment_id": "att_5f2c…", "filename": "orders.csv", "media_type": "text/csv",
 "size_bytes": 48211,
 "sheets": [{"name": "", "columns": ["po", "plant", "qty"], "row_count": 412}]}
```

A document's outline has no sheets; it carries `document`, its numbered sections (pages, slides,
headings or parts) with their titles and word counts (`attached-files.md` §3).

The outline never carries the content. A table's outline also has a profile of every column (type,
blanks, distinct values, range or most common values), computed over every row.

When a turn has files, the class does three things for you:

- `brief()` names the files and gives small ones whole: a table of at most 500 rows and 20,000 cells,
  or a document of at most 20,000 words. Larger files are read with the tools below. It also tells the
  model to ask the user before reading a file when the message does not say what to do with it; for a
  large document, to say in that question that it will search for the user's words and close variants
  because the file is so large; and, for a file with pictures, that pictures are invisible and only
  text and numbers are read (`attached-files.md` §3).
- `query_attachment` is bound as a tool when the turn has a table file. It fetches the file from the Hub, parses it once per turn,
  and returns at most 50 rows: a slice of columns, filtered (`=`, `!=`, `>`, `>=`, `<`, `<=`,
  `contains`, `in`), grouped and aggregated (`count`, `sum`, `mean`, `min`, `max`, `nunique`), and
  sorted, over every row. Every value is read as text. When more rows match than the model is shown,
  every row (up to 100,000) is kept for the answer, so a table or file built from the result holds all
  of them. A bad argument comes back to the model as an error to correct.
- `read_attachment` is bound when the turn has a document. It returns up to 5 sections at a time
  (24,000 characters at most) from a section number, or, with `search`, the sections holding the most
  of the search's words or close variants, ranked.

The class reads files through the Hub with the three project variables `COCKPIT_HUB_BASE_URL`,
`COCKPIT_DSS_API_KEY` and `COCKPIT_HUB_INGEST_CREDENTIAL`. A capability that posts radar alerts
already sets them. You declare nothing. If a variable is missing, the read fails with a
sentence that names it, the model reports it, and the turn still answers. The variables are read
once, when the first file is read, so a variable set later takes effect after the agent restarts.

To read a file in your own code instead, call `commons.attachments.load(ctx, attachment_id,
connection)` with `self.hub_connection()`, which returns a pandas DataFrame, or
`load_sections(...)` for a document. The project's code environment needs `pandas`, and `openpyxl`
for `.xlsx` or `xlrd` for `.xls`; for documents, `python-docx`, `python-pptx` and `pypdf`.

A file can be refused when it is read: it expired (the Hub answers 410), or it does not belong to
this session (404). Both come back as a sentence. Tell the user to attach it again.

Tick **Reads Files Users Attach** on the registry entry (`"reads_attachments": true`). The router
sends a turn about a file only to capabilities that set it, and submitting sends a test file that the
capability must open. See `attached-files.md` §6a.

A capability that is not a `CockpitAgent` subclass can read files too. `attached-files.md` covers a
capability written by hand and one that does not use `CAP_COMMONS`.

### Asking the User One Question

`ask_user(question)` is bound on every turn. The shared instructions tell the model to use it only
if it has to: when it cannot answer without one more fact, for example which of several items, or
what to do with an attached file, and to try its data tools first. This is guidance, not a rule the
loop enforces. The answer is then `needs_input`, every other block is dropped, and the Hub sends the
user's reply straight back to your capability with no classification. History, including the
question, and any attached files are still on the context.

Tell your model when a default is better than a question. A question costs the user a turn.

### Declining a Question

`cannot_answer(reason)` is bound on every turn while the class answers in the 2.0 reply, its
default (it is not bound with `CONTRACT = "1.0"`). Its tool description tells the model to call it
instead of answering when the question is outside what its tools and data cover, not to call it when
it can answer part of the question (it answers that part and says what is missing), and to use
`ask_user` when it only needs the user to clarify. When the model calls it, every other block is
dropped and the reply's status is `cannot_answer`, with the model's sentence as `reason`. The
orchestrator then asks the next capability that fits, and the user sees that capability's answer.
If none fits, the help agent answers.

### Worked Example: Declining a Question

The Global Rebalance capability from *Getting Started* is asked "Which supplier delivered late most
often last quarter?". Its data covers inventory and demand, not suppliers. Scripted with the fake
model from *Getting Started* step 6:

```python
script = [[{"name": "cannot_answer",
            "args": {"reason": "Supplier delivery performance is not in my inventory and demand data."}}]]
reply = GlobalRebalance(lambda: FakeChat(script)).handle(CTX)
```

The reply (its trace left out), as the run printed it:

```
{
  "schema_version": "2.0",
  "status": "cannot_answer",
  "reason": "Supplier delivery performance is not in my inventory and demand data.",
  "findings": "",
  "result_sets": [],
  "items": []
}
```

`run(CTX)` returns the envelope the class converts from: `{"schema_version": "1.0", "status":
"declined", "detail": "Supplier delivery performance is not in my inventory and demand data.",
"blocks": []}`. A capability written by hand declines the same way, with a 1.0 envelope whose status
is `declined`.

Write your `INSTRUCTIONS` and tool docstrings so that the model knows its subject: a model that is
unsure what it covers declines questions it should answer.

### Building a File

`build_document` is bound on every turn. When the user asks for a file (Excel, PowerPoint, CSV, PDF, HTML or Word), the
model describes the document and the Hub builds it for that user and shows a **Download** card. The
file's contents are kept for 24 hours; after that, a download rebuilds the file from its stored plan
and data. Your capability needs no code, no project variable and no package for this. If your
capability must never offer files, say so in `INSTRUCTIONS`. See *Blocks*, "The Document Block".

### Building a Registered Report

When the Report Registry holds an approved template whose agent is your capability, the request
carries it and `build_report` is bound. The model is told which reports it can build, what each needs
(its inputs, written parts, and each result set with the columns its tables and charts name), and,
when the person selected **Generate**, which one to build now. On Generate the turn does not end
when the answer is composed without the file: the model is reminded once to call `build_report`. Your capability needs no code for
this. See *Creating a Report*.

**When the orchestrator builds the report.** Under the orchestrator workflow with `owns_reports` on, the
request's `orchestrator_owns` names `report` and the class binds `report_table` in place of
`build_report`. The model hands over the report's data and reports the facts; the orchestrator fills
the inputs, writes the written parts from every agent's findings and builds the report. A table handed
over with `report_table` reaches the orchestrator whole (by reference when over 500 rows). On Generate the
model is reminded once when it answers before handing over every result set the report needs. See
*Creating a Report*, "When the Orchestrator Builds the Report".

### If Your Capability Already Uses `cap_commons`

Nothing breaks, and no code change is required to keep answering. A Code Agent keeps a snapshot of
its code, so these changes reach it only when it restarts after `CAP_COMMONS` is updated: use
**Restart Agent** on its page in Workbench → **Capabilities**, or re-save the agent in DSS.
Five behaviours then change:

- `ask_user` is bound on every turn. This applies to a `CockpitAgent` subclass and to a capability
  that calls `blocks.all_tools()` itself. The shared block guidance tells the model to use it when it
  has to, so your capability can start to ask a question
  where it used to guess. When it asks, `package()` drops every other block. If your capability must never ask,
  say so in `INSTRUCTIONS`. If one of your own tools is named `ask_user`, rename it.
- When a user attaches a file, `brief()` lists it and `query_attachment` (tables) or
  `read_attachment` (documents) is bound. Reading files
  needs no code: only the three variables `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY` and
  `COCKPIT_HUB_INGEST_CREDENTIAL` (set once for the whole DSS instance; see *Tech Enablement*), and a code environment with `pandas` (plus `openpyxl` and
  `xlrd`, and `python-docx`, `python-pptx` and `pypdf` for documents). If a variable is missing, the model tells the user which one.
- `history` text is no longer cut at 600 characters. Long earlier answers reach your model whole,
  so prompts can be longer.
- `build_document` is bound on every turn, so the model can build a downloadable file when a user
  asks for one. If one of your own tools is named `build_document`, rename it.
- The session-context field `attachment` (one file, inline, as base64) is removed. It is replaced by
  `attachments`, which carries outlines only. Code that read `ctx["attachment"]` now receives
  nothing.

---

## 8 · What This Class Does Not Do

- It does not check who is asking. No signed token reaches a capability: the Hub signs the person
  in, the orchestrator adds its verified copy of the caller as `ctx["claims"]`, and DSS checks the
  service key before the call reaches you on either transport. `claims(ctx)` reads `ctx["claims"]`
  first and falls back to `user_context.claims`; filter by what it returns.
- It puts no token usage on the 1.0 envelope. Usage is recorded on the DSS trace, on each
  `Invoke LLM` span (§4). The envelope allows a fixed set of fields, and the routing tier is
  strict: an added `usage` key returns as `unknown_fields`, and the turn fails. A 2.0 reply carries
  the tokens of each model call in its `trace`.

It does say which class built the answer. A 2.0 reply, the default, carries `agent: {"class":
"CockpitAgent", "version": ..., "prompt_version": ...}` on both transports, including error replies; the
orchestrator passes the class on to the Hub as `agent_class`. With `CONTRACT = "1.0"`, every envelope
carries `agent_class: "CockpitAgent"` itself, which an orchestrator from `2026.11.09` lists. The Hub
reads it as one of the two standards for the verification badge (`getting-started.md`, "The
Verification Badge"). Do not set or remove it yourself.

---

## 9 · When Not to Use It

| Situation | Instead |
|---|---|
| The capability composes deterministically: a query and a fixed set of blocks, with no model | Subclass it and override `run(ctx)`. You keep the doors, the envelope and the attribution, and the loop never runs. |
| An existing capability that works | No change is required. Conversion is a code-only change behind both entry points, and it has no deadline. |
| Something that is not a capability | A detection job uses `CockpitRadar` + `RadarLane`. A report is a Report Registry template (`creating-a-report.md`). A write is an executor in its own project. |

---

# Creating a Report

Guide `creating-a-report.md`, v34. From a spreadsheet request to a live download · the ordered walkthrough

A report is a file a person takes away, such as an Excel workbook, a PowerPoint deck or a PDF, with
the same structure every time. In AI Cockpit a report is a **template** registered in the **Report
Registry** (Workbench → Registration → **Reports**). The template fixes the layout. The capability's
agent supplies the data and the written parts each time the report is generated.

A capability is an agent registered with AI Cockpit. A cockpit admin reviews every report before it is
used, as for radar alerts and actions. People generate a report in one of two ways: **Generate** on
the Reports screen, or by asking the report's agent in the chat. Either way, the data is read as the
person who asked, and the file is built for them alone.

Authority order: `contract/v1/document-plan.schema.json` → `cap_commons/commons/{report_templates,
documents,blocks}.py`, which you can read in the `CAP_COMMONS` project → this document. Where this
document and the code disagree, the code is correct.

---

## 0 · Decide Whether This Is a Report

| The Person Wants | Build |
|---|---|
| An answer, with figures, tables or charts, in the chat | Nothing new: that is the agent's ordinary answer. |
| A one-off file of what they just asked about | Nothing new: every agent has `build_document` and builds the file on request (see *Blocks*, "The Document Block"). |
| The same file, in the same layout, whenever it is asked for | A registered report. |
| That file listed for a group of people, ready to generate | A registered report with an audience. |

Register a report when its layout should not change from one request to the next, when it should be
reviewed, or when it should be listed in Reports.

---

## 1 · Make Sure Your Agent Can Produce the Data

The agent that generates the report needs:

- **Data tools that return the rows** each table and chart in the report needs. These are the same
  tools it answers questions with. A report whose data a scheduled job prepares needs a tool that
  reads the job's latest output; nothing else changes.
- **The current `CAP_COMMONS`**, and to be a `CockpitAgent` subclass. Re-save the Code Agent after
  `CAP_COMMONS` is updated. A capability that binds its tools itself needs the lines in "Without
  `CockpitAgent`" below.

No project variable, no package and no code for the report itself.

**Name each table and chart.** The template refers to each table and chart by a result set ID, for
example `competitors`. A result set is a named set of rows the agent stores during its answer. When
the report is generated, the agent stores the rows under that exact ID in one of two ways:

- `create_result_set` or `result_set_from`, the usual tools. A result set made this way holds at most
  500 rows.
- `build_report(..., sources={"competitors": "t1"})`, which uses a data tool's whole stored result
  (the `source_id` the tool result carries, here `t1`) without the 500-row limit.
- `report_table("market_research_report", "competitors", "t1")`, when the orchestrator builds the
  report (§4, "When the Orchestrator Builds the Report"). It hands the whole stored result over under
  that ID, with the same row limits. The agent has this tool in place of `build_report` on those turns.

The column names matter too. A chart names a category column and a value column, and a table may
name columns, so the result set must have columns with exactly those names. Use the column names your
data tool returns. The agent is told which columns each result set needs.

Each format holds a limited number of table rows. A table's `max_rows` (see §2, "Table and Chart
Options and Style") counts against the limit, so a long result still fits a PDF when the table shows
only its first rows.

| Format | Most Rows in One Table |
|---|---|
| Excel (`xlsx`), CSV (`csv`) | 50,000 from a whole stored result; 500 from a result set |
| PDF (`pdf`), Word (`docx`), HTML (`html`) | 2,000 |
| PowerPoint (`pptx`) | 300 |

**Gate:** ask your agent, in the chat, for the data the report will hold. If it cannot answer, the
report cannot be built either.

### Without `CockpitAgent`

A capability that binds its tools itself passes the report templates to `blocks.all_tools()` and adds
the report brief to the model's messages. It does not get the reminder to build the file on Generate
(§4).

```python
from commons import blocks, report_templates as rt

templates = rt.for_agent(ctx, SUBAGENT_ID)
reports = {"templates": templates, "request": rt.requested(ctx, templates),
           "automatic": {rid: rt.automatic_inputs(ctx, t) for rid, t in templates.items()}}
tools, names = blocks.all_tools(data_tools, subagent_id=SUBAGENT_ID, sources=sources, reports=reports)
if templates:
    messages.append(SystemMessage(content=rt.brief(templates, reports["request"])))
```

---

## 2 · Register the Template

Workbench → Registration → **Reports** → **New Report**. Fill in the form, then select **Create
Draft**. The draft opens with **Save Draft**, **Submit for Review**, **Preview** and **Delete Draft**.
The form has six sections.

| Section | What You Enter |
|---|---|
| 1 · What the Report Is | **ID** (lower-case words joined by underscores, starting with a letter; it can change until the report is first approved), **Name** and **What It Gives the Person**. All three are required. |
| 2 · Agent and Data Sources | **Agent That Generates It**: an approved capability. **Intelligence It Draws From** (optional): approved intelligence entries, recorded for reviewers. The agent does not receive this list. |
| 3 · Who Sees It in Reports | Audiences, each a row of **Function**, **Role** and **Users**: a function (every role), **All Functions**, a function and role, or named users (Honeywell IDs separated by commas). A row with users lists the report only for those users. With no audience, the report is not listed in Reports; it is built only when someone asks its agent in the chat. |
| 4 · What the Report Needs | Inputs, each a row of **Input** (its name), **Label** (what the person sees), **Comes From**, **Required** and **Example**. See "Inputs" below. |
| 5 · Template | **Default Format** and **Also Allowed** formats; **Title**, **Kicker** (a small line above the title) and **Subtitle**; **Sections, in Order**; and under **Written by the Agent**, a **Direction** for each part the agent writes. |
| 6 · Instructions and Suggested Question | **Instructions for the Agent**: direction it follows when it builds this report. **Suggested Question**: stored with the entry, for example `Give me a market research report for <company>`. It is not offered to anyone yet; type it in the chat to test the report. |

### Inputs

| Comes From | Filled By |
|---|---|
| Asked when generating | The person: **Generate** asks for it, or the agent takes it from the chat. |
| The person's ID, The person's function, The person's role, The person's name | The Hub, from the signed-in session. Neither the person nor the agent can change it. |
| The record they have open | The field of the open record that has the same name as the input. A record is open when the person asks from a radar alert. |

**Required** means the report cannot be built without the input: **Generate** stays disabled until
every required asked input is filled, and an optional one is shown as "(optional)". **Example** is the
hint in the Generate field and the value Preview uses.

An input from the open record is filled only in the chat, while that record is open. **Generate** on
the Reports screen has no open record, so submit refuses a listed report that requires such an input:
clear **Required**, or remove the audiences.

### Sections and Placeholders

Each section has a **Heading** and up to one of each element, in the order you set: **Written Text**,
**Written Bullets**, **Written Metrics**, **Callout Text**, **Table** and **Chart**. **Add Element…**
offers only the elements the section does not have yet; put a second table in a new section.

For a written element, type the part's name, for example `summary`. Each part you name appears under
**Written by the Agent**, where you give the agent its direction. A part used in two places is written
once. For a table the editor asks for the **Result Set ID**; for a chart, the **Result Set ID**, the
**Category Column** and the **Value Column**.

A placeholder is a name in braces. In the Title, Kicker, Subtitle, a heading or Callout Text,
`{company}` is replaced by the input `company`, and `{summary}` by the written part `summary`.
Placeholder names are lower case, like the ID; `{Company}` is printed as typed.

| Element | What the Person Sees | Filled By |
|---|---|---|
| Written Text | Paragraphs; a blank line starts a new one | The agent, following the part's direction |
| Written Bullets | A bulleted list | The agent |
| Written Metrics | One to four figure cards, each with a label, a value and an optional note | The agent |
| Callout Text | An emphasis box with fixed text, which may use placeholders | You |
| Table | The rows of one result set | The agent's data |
| Chart | A horizontal bar chart of one numeric column summed by one category, largest first, with the largest bar highlighted; 10 bars unless set | The agent's data |

A CSV file holds exactly one table and nothing else: when CSV is allowed, the written parts, callouts
and charts are left out of the CSV file.

### Table and Chart Options and Style

**Show JSON** shows the template as JSON, and **Show Editor** returns to the form. JSON is the only way
to set these options:

| Where | Option | Values |
|---|---|---|
| Table | `title` | A title above the table |
| Table | `columns` | The columns to show, in order; all by default |
| Table | `formats` | Per column: `text`, `integer`, `decimal`, `currency`, `percent` or `date` |
| Table | `sort` | `{"column": <name>, "descending": true or false}` |
| Table | `max_rows` | The most rows shown |
| Chart | `title` | A title above the chart |
| Chart | `format` | How the values are shown, from the same list as `formats` |
| Chart | `highlight` | `"max"` (the default), `"none"` or one category value |
| Chart | `max_bars` | 1 to 15; 10 by default |
| Template | `style` | `theme` (`band` for a dark masthead, `light` for a white one), `font` (Aptos, Calibri, Arial, Georgia), `body_size` (8 to 14), `accent` and `band_fill` (a hex colour or a brand palette name such as `teal_400`), `banding` (true or false), `orientation` (auto, portrait, landscape), `page_size` (letter, a4) |

This template passes the checks:

```json
{"title": "Market Research: {company}",
 "style": {"theme": "light", "accent": "teal_400", "orientation": "landscape"},
 "sections": [
  {"heading": "Summary", "paragraphs": ["{summary}"]},
  {"heading": "Competitors", "table": {"result_set_id": "competitors", "columns": ["name", "share"],
    "formats": {"share": "percent"}, "sort": {"column": "share", "descending": true}, "max_rows": 50}},
  {"heading": "Share by Competitor", "chart": {"result_set_id": "competitors", "category": "name",
    "value": "share", "format": "percent", "max_bars": 8, "highlight": "max"}}]}
```

A value outside these lists is refused, for example `Template: style.theme must be one of band, light`.

The registry stores the template as a document plan (`contract/v1/document-plan.schema.json`). The
default design of each format is in `docs/design-references/document-templates.md`.

### Preview

**Gate:** **Preview** downloads the template in its default format, as a sample:

- each input shows its Example, or its Label when it has none;
- each written part shows its direction, and a metrics part shows one card with the part's name and "—";
- each table and chart shows three rows of sample data in the columns the template names, titled
  "(sample data)".

Preview runs the same template checks as submit and shows the first problem. Check that the layout is
what you want before you submit.

---

## 3 · Submit for Review and Approval

**Submit for Review** saves the draft and checks that:

- the ID is lower-case words joined by underscores, and **Name** and **What It Gives the Person** are
  filled;
- the agent is an approved capability, and each intelligence entry is approved;
- each audience has a function or named users, and its function and role are in the cockpit's lists
  (named user IDs are not checked, so type them carefully);
- each input has a unique name, a label and a source, and a listed report requires no input from the
  open record;
- every format is one of the six, and each written part has a unique name;
- the template has a section, every placeholder is an input or a written part, every written part has
  a direction, and every table and chart names a result set (a chart also its two columns);
- the template can be built in every allowed format: for example, a CSV needs exactly one table.

The first problem found is shown, in words. A cockpit admin then approves the entry, or rejects it
with a reason; **Changes From Published**, above the form, lists each field that differs from the
published version (Getting Started, *What a Proposal Changes*). Approval runs the checks again.
Once approved, Reports lists it for its audience, and requests to agents carry it within about 30 seconds.

A rejected entry shows "Rejected:" and the reason. Its owner can select **Submit for Review** again or
open **New Version**.

To change an approved report, open it, select **New Version**, edit the draft, and submit it. The
approved version keeps serving until the new one is approved, which then replaces it. Only the report's
owner or a cockpit admin can change it.

The Workbench has no act that withdraws an approved report. To stop listing it, approve a new version
with no audiences; its agent can still build it in the chat. Removing it entirely needs the platform
team to change the registry table (`cockpit_report_entry`).

---

## 4 · How a Report Is Generated

### From the Reports Screen

1. Reports lists each approved report whose audience matches the person, under **Report** and **Asks
   For**.
2. **Generate** asks for the report's asked inputs, and for a **Format** when more than one is
   allowed. A report with neither generates at once.
3. The Hub refuses a missing required input ("Fill in Company.") or a format the report does not allow
   ("This report comes as pdf, xlsx."). It sends the request to the report's agent; the orchestrator
   passes it on without choosing an agent. With it go the person's ID, function, role and name from
   the signed-in session, which the browser cannot set. The Hub writes `ReportGenerated`.
4. The agent gathers the data with its tools, writes each written part, and calls `build_report`. On
   Generate the file is the answer: if the agent composes or replies without building it, it is
   reminded once to call `build_report`.
5. `cap_commons` fills the template and the automatic inputs. It refuses until the format is allowed,
   every required input is there, every table and chart has its result set with the columns it names,
   every written part is there in its kind, and every table fits the format. A refusal goes back to
   the agent to correct.
6. The Hub builds the file for that person, and the answer opens beside the list with the download
   card. The file is named after the report, its asked inputs and the date, for example
   `market-research-report-acme-components-2026-11-27.pdf`. Every format except CSV states who it was
   generated for and when. The file's contents are kept for 24 hours; after that, a download rebuilds
   it from its stored plan and data. A file over 20 MB is not built.

### From the Chat

The agent knows every approved report it generates, whether or not the report is listed. When a person
asks for one by name or describes it, the agent builds it the same way. It takes each asked input from
the person's message, the conversation or the record they have open, and asks only when none of these
gives one clear value, or when it could be more than one. A person who cannot see a report in Reports
can still ask its agent for it.

### When the Orchestrator Builds the Report

A function's orchestrator entry can switch on **Orchestrator Builds Reports** (`owns_reports`, under
the Orchestrator workflow). The report, its template and the Reports screen stay the same. What
changes is who fills the template:

1. The agent is not given `build_report`. It gathers the data, hands over each result set the
   template needs under its exact ID (`report_table` for a tool's whole stored result,
   `create_result_set` for rows it worked out), and says in its findings which inputs it used and the
   facts each written part should hold.
2. The orchestrator writes the written parts from the findings of every agent that took part, so a
   summary can draw on another agent's findings. It gives the asked inputs, and the format the
   person asked for.
3. The platform checks what the orchestrator wrote before the template is filled. An asked input is
   kept only when it appears in the person's message, the conversation, an agent's findings or a
   table. A figure in a metrics part is kept only when the agents' data states it: a number in the
   findings, a table cell, a row count, or the count, sum or average of a number column. Anything else
   is left out.
4. Inputs selected on Generate and automatic inputs are filled by the platform, as before. The tables
   and charts read the result sets the report's own agent handed over.
5. When a required input, a written part or a result set is missing, the answer says "The report
   “<Name>” could not be built." in the report's place. Where it can, the orchestrator first asks the
   agent for the missing data or the person for the missing input.

Your agent needs the `CAP_COMMONS` of orchestrator `2026.12.06.6` or later and a re-save. Its data
tools must return the columns the template names, because the agent no longer builds the file from
rows it shaped itself. Have the agent's findings state each figure the written parts should hold.

### What the Agent Receives

| On the Request | What It Holds |
|---|---|
| `params.report_templates` | Every approved template; a `CockpitAgent` keeps those it generates. |
| `params.report_person` | The person's ID, function, role and name, for automatic inputs. |
| `params.report_request` | On Generate only: the report, its asked inputs and the format. |

The model is told which reports it can build, what each needs and, on Generate, to build that one now.

---

## 5 · Worked Example

A market research report for one company, from the form to the file. Every output quoted below comes
from running this template through the current `cap_commons`.

**The form.**

1. **What the Report Is**: ID `market_research_report`; Name "Market Research Report"; What It Gives
   the Person "Market position, main competitors and risks for one company."
2. **Agent and Data Sources**: Agent That Generates It `sa_market`.
3. **Who Sees It in Reports**: Function ISC, Role "Every role".
4. **What the Report Needs**:

   | Input | Label | Comes From | Required | Example |
   |---|---|---|---|---|
   | `company` | Company | Asked when generating | Yes | Acme Components |
   | `requested_by` | Requested By | The person's name | Yes | |

5. **Template**: Default Format PDF, Also Allowed Excel. Title `Market Research: {company}`, Kicker
   "Market Research", Subtitle `Prepared for {requested_by}`. Sections, in order:

   | Heading | Elements |
   |---|---|
   | Summary | Written Metrics `headline`, Written Text `summary` |
   | Competitors | Table: result set `competitors` |
   | Share by Competitor | Chart: result set `competitors`, category column `name`, value column `share` |
   | Risks | Written Bullets `risks`, Callout Text `Figures are for {company}.` |

   Written by the Agent: `headline` (Metrics) "Up to four headline figures."; `summary` (Text) "Three
   to five sentences on the company's market position."; `risks` (Bullets) "Three to five risks."
6. **Instructions for the Agent**: "Use the last four quarters."

**Preview** downloads `market-research-report-acme-components-2026-11-27.pdf`: the title "Market
Research: Acme Components", a metric card "Headline" with "—", the directions as text, a table titled
"competitors (sample data)" and a chart titled "share by name (sample data)".

**Generate.** The person selects **Generate**, types "Acme Components" for Company and keeps PDF. The
agent is told, among other lines:

```text
- market_research_report: Market Research Report. Market position, main competitors and risks for one company.
  Inputs: company (asked), requested_by (automatic). Formats: pdf, xlsx.
  Result sets it needs: competitors (columns name, share).
  Written parts: headline (metrics): Up to four headline figures; summary (text): Three to five sentences on the company's market position; risks (bullets): Three to five risks.
  Instructions: Use the last four quarters.
```

The agent stores the rows and builds the report:

```python
create_result_set(result_set_id="competitors",
                  columns=[{"name": "name", "role": "dimension", "kind": "category"},
                           {"name": "share", "role": "measure", "unit": "%"}],
                  rows=[["Acme Components", 14], ["Beta Parts", 18], ["Gamma Castings", 13]])
build_report(report_id="market_research_report", written={
    "headline": [{"label": "Market Share", "value": "14%", "note": "+2 pts on last year"}],
    "summary": "Acme Components holds 14% of the market.\n\nIts two largest competitors hold 31% between them.",
    "risks": ["Price pressure from Beta Parts", "Single-source castings"]})
```

The file has the title "Market Research: Acme Components" and the subtitle "Prepared for Pat Lee",
from the session. The summary is two paragraphs, because of the blank line. The file is named
`market-research-report-acme-components-2026-11-27.pdf`.

**Three refusals and their fixes.** Each goes back to the agent, and appears in its trace.

| Refusal | Fix |
|---|---|
| `the report needs result sets competitors: create each with that id (create_result_set or result_set_from), or pass sources={id: source_id}` | A data tool must return the rows, and the agent stores them as `competitors`. |
| `the report's tables and charts need result set competitors to have the columns name, share; it has company, pct, so name, share are missing` | Use the data tool's column names in the template's chart and table. |
| `the report was not built: written.headline must be 1 to 4 of {"label", "value", "note"?}` | Change the part's direction so the agent writes one to four figures. |

**An input from the open record.** Add an input `supplier_id`, Label Supplier, Comes From "The record
they have open", not required. Asked from a radar alert whose record has `supplier_id` `100234`, the
input is `100234`. When it is required and no such record is open, the agent is told:

```text
input supplier_id (Supplier) is required: it comes from the supplier_id field of the record the person has open, and no open record has it; tell the person the report needs that record open
```

---

## 6 · Final Checks

- Preview downloads, and the layout is right.
- As a person in the audience: the report is listed, Generate asks for exactly the asked inputs, and
  the file opens with every section filled.
- As a person outside the audience: the report is not listed.
- In the chat, the suggested question, typed, builds the same report without asking for an input the
  question already gave.

---

## 7 · What Goes Wrong

| What You See | Why | What to Do |
|---|---|---|
| The Reports tab says "This deployment does not store a report registry." | The Hub runs on the JSON demo store | Point the Hub at Postgres and run the migrations. |
| Submit says "The template uses {x}, which is neither an input nor a written part." | A typo, or a placeholder for a part no section uses | Add the input or written part, or fix the placeholder. |
| Submit says "Template as csv: a csv holds exactly one table; …" | CSV is allowed and the template has more or fewer than one table | Remove CSV from the allowed formats, or keep exactly one table. |
| Submit says "Input supplier_id comes from the record the person has open, which Generate on the Reports screen cannot supply. …" | A listed report requires an input from the open record | Clear **Required**, or remove the audiences. |
| "… owns market_research_report. You can read its entry, but changing it is for its owner or a cockpit admin." | Someone else owns the report | Ask the owner or a cockpit admin. |
| "market_research_report already exists. …" or "… is already taken." | The ID is in use | Open the existing report and use **New Version**, or choose another ID. |
| The report is not listed for someone | No audience row matches their function, role or ID | Add an audience row, or let them ask in the chat. |
| Generate says "Fill in Company." or "This report comes as pdf, xlsx." | A required input is empty, or the format is not allowed | Fill in the input, or choose a listed format. |
| The answer has no download card | The agent did not call `build_report`, or every attempt was refused. On Generate, an agent that answers without the file is reminded once to build it | Read the agent's trace for the refusal; usually a missing result set or written part. With a `CAP_COMMONS` older than the reminder, the agent may answer with tables and metrics and stop: sync it and re-save the Code Agent. |
| The answer says "The report “…” could not be built." | The orchestrator builds reports for this function (§4), and a required input, a written part or a result set was missing, or the agent handed over a table without the columns the template names | Read the turn's trace: the write step's `dropped` gives the reason. Usually the agent did not hand over the result set under the template's ID; check its data tool returns the named columns, sync `CAP_COMMONS` and re-save the Code Agent. |
| A refusal names a result set, its columns or a written part | See the three refusals in §5 | As in §5. |
| A refusal names a row limit | The table has more rows than the format holds | Use Excel or CSV, set the table's `max_rows` in **Show JSON**, or have the agent filter the rows. |
| The answer says "The file “…” could not be built." | The Hub could not build the file, for example because it is over 20 MB | Read the Hub log for that title, and reduce the rows. |
| A file that disappears without an error | A `cap_commons` older than the Hub on the agent's side | Sync `CAP_COMMONS` and re-save the Code Agent. |

---

# Creating a Radar Alert

Guide `creating-a-radar-alert.md`, v42. From a finding a buyer needs to see to an alert on their radar · the ordered walkthrough

This document is the ordered walkthrough for turning a condition that a user must know about into an
alert on that user's radar. The radar is the user's attention queue. A radar alert is one registered
kind of alert, and each row on a person's radar is one alert of that kind.

There are two steps, and an optional third:

1. **Register the radar alert** in the Workbench (§1). The registry entry decides how the alert is
   shown, how it is identified and closed, who receives it, and what the agent is asked when a person
   opens it. A cockpit admin reviews it, and your capability declares it.
2. **Send the alerts from a scenario** (§2). One Python step finds the alerts and posts them with
   `RadarLane.post`. Your project needs no new library files. §2 shows how each value the scenario
   sends maps to the registry entry.
3. **Optional: the `CockpitRadar` class** (§5). For an alert that is one condition on one table, a
   class can declare the query and build the alerts for you.

A capability is an agent registered with AI Cockpit. The Hub is the AI Cockpit backend. DSS is
Dataiku DSS (Data Science Studio). A door is an endpoint that the platform calls, and the respond
door is the door that answers questions. A drill-in is a click on an alert in the user's attention
queue.

An alert starts as a finding: a claim that your capability makes about one thing, addressed to one
person, with a lifecycle. It appears without anybody asking. A report is a query that somebody runs.
Confusing the two is the mistake in this document with the largest consequences. §0 is therefore a
decision, not an introduction.

Authority order: the radar alert's approved registry entry, then the platform's ingest schema, then
`cap_commons/commons/{radar,findings,hub}.py` (which you can read in the `CAP_COMMONS` project),
then this document. Where this document and the code disagree, the code is correct.

In code and on the wire, a radar alert's ID is its `record_type`, and one posted alert is a record.
This document uses those two words only where the code does.

The worked example is a past-due purchase order line.

§N refers to a section of this document. "Section N" or "form section N" refers to a numbered
section of the Workbench form for a radar alert (§1).

---

## 0 · First: Decide Whether This Is a Radar Alert

| If it… | Then |
|---|---|
| Answers a question, in the conversation, now | It is a normal answer: `create_result_set` and `show_table`. |
| Returns rows for a user to download | It is a report. See *Creating a Report*. |
| Writes anything, anywhere | It is an action. See *Creating an Action*. |
| Is a condition that already happened, which somebody must be told about without asking | This is a radar alert. Continue. |

The two differ as follows:

| | A report | A radar alert |
|---|---|---|
| Exists as | A declaration plus a query | A registry entry, and stored rows, one per alert |
| Runs | When a user opens it | On a schedule, before anybody looks |
| Is addressed to | Whoever is entitled to the report | One `user_id`, per row |
| Has a lifecycle | No | Yes: New → Seen → Acknowledged / Dismissed / Actioned / Superseded |
| When the condition clears | The next run returns fewer rows | The Hub closes the row |
| Effect of a wrong choice | A download that nobody opens | A queue that somebody must work through |

> A radar alert interrupts a user, and the number of interruptions a user accepts is small. A report
> that nobody opens has no effect on anyone. A radar alert that nobody can act on takes a buyer's time
> to read and decide on, every day. It also teaches the buyer to skim the whole radar. Before you write
> anything, decide what the person would do about this today. Then decide whether they would be
> annoyed that nobody told them. If the answer is "nothing" or "no", it is a report.

### What You Need Before You Start

You need six answers. Four of them come from other people.

| You need | Where it comes from | Worked example |
|---|---|---|
| The condition | The business owner, as a sentence. It is a situation, not a column. | *"A purchase-order line whose delivery date has passed and which still owes quantity."* |
| What identifies one | The same conversation. The fields that make two findings the same finding. | `PURCHASE_ORDER` + `PO_SCHEDULE_LINE` |
| Who receives it | A value in your data that holds the person's Honeywell ID. Not a lookup, not a mapping table, and not the caller. | `PURCHASING_GROUP_ID` (see the note below) |
| Where the job reads it | Your DSS project's datasets, or any source your job can read. | `VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER` |
| Why a person would dismiss it | The business owner. The closed list of reasons for which somebody sets a finding aside. | *vendor confirmed a new date · goods in transit · line cancelled · detection is wrong* |
| How a person resolves it | The business owner. By running an action, by acknowledging it, or either. Dismiss is always offered. | *Acknowledge* |

"Who receives it" is the answer that blocks every other step. An alert is addressed to a `user_id`,
which is the person's Honeywell ID, and the Hub shows each person only their own alerts. If nothing
in your data states whose finding it is, you do not have a radar alert yet. You have a report. Ask
for the value before you write code.

> The worked example was written before the Honeywell ID rule and addresses its alerts by
> `PURCHASING_GROUP_ID`. In your own data, use the value that holds the Honeywell ID.

### The Hub Connection

Your job posts alerts to the Hub, so your project must be able to reach it. That takes three
variables, described in §2: `COCKPIT_HUB_BASE_URL` (the Hub's address), `COCKPIT_DSS_API_KEY`
and `COCKPIT_HUB_INGEST_CREDENTIAL` (the two credentials).

- Check **Administration → Settings → Global variables** on your DSS node first. If the three are
  set there, your project reads them and you set nothing.
- If they are not set on the node, ask the cockpit platform team for the values. Do not set them in
  your project.
- Never retype a value. Copy it exactly. One wrong character in the address fails every run with a
  connection error (§7).

Confirm the connection before you write any code (§2, *Check the Connection*).

---

## 1 · Register the Radar Alert, Then Declare It on Your Capability

Do this before you run anything. The Hub refuses every alert of a kind that is not registered,
approved, switched on and declared by your capability. The one exception is a record type that was
posting before the registry existed and has no approved entry yet (see *A Record Type That Was
Declared in Code Before the Registry*, below): it keeps posting until its entry is approved.

1. **Optional: link a data source.** If the alerts come from one table or view registered in
   Workbench → **Intelligence**, you can link it in form section 3. It must be approved and name its
   Honeywell ID column. Linking it limits who can receive the alert, or an escalated copy, to people
   allowed to see that data. Skip this step when the job reads several sources, or a source that is
   not registered.
2. **Register the alert.** Workbench → **Radar Alerts** → **New Radar Alert**. Fill in the form
   (below), press **Create Draft**, then **Submit for Review**. To start from a descriptor (*What
   Create Draft Saves*, below), select **Paste From JSON**, paste it, and select **Fill the Form**.
3. **A cockpit admin approves it.** It appears under **Proposals** until then. The entry shows
   **Changes From Published**: what it changes in the published version (Getting Started, *What a
   Proposal Changes*).
4. **Declare it on your capability.** Open a new version of your capability's entry. In section 6,
   **Intelligence, Actions and Radar Alerts**, add the alert under **Radar Alerts**. Your capability
   must also declare every action that resolves it, and its data source when it has one. Submit, and
   have that version approved.

A radar alert has one owning capability: the one whose approved entry declares it. That capability
posts its alerts and answers when a person opens one. A second capability that declares the same
alert is refused at submit.

### The Form

Each field on the form explains itself and shows an example. The examples follow one alert: a buyer
is told when a purchase order line is past its delivery date and still has quantity outstanding.

| Section | What you enter | Example |
|---|---|---|
| 1 What the Alert Is | **ID**: a permanent name in lower-case words joined by underscores, at most 64 characters. Your scenario posts the alert under this ID, and it cannot change after approval. **Name**: what people see on the radar. **What It Tells the Person**: one sentence. **Why It Matters, and What the Person Should Do**: one or two sentences for reviewers. | ID `past_due_po_line`. Name *Past-due purchase order line*. |
| 2 Who Receives It | The functions and roles of the people who can receive the alert (**Add Role** adds a row). **All Functions** and **All Roles** cover every function or role. Escalation steps must name a function and role, not All Functions or All Roles. Each individual alert goes to one person, whose Honeywell ID is in the data (**How the Person Is Chosen**). | ISC · Buyer. The person is the buyer in `BUYER_EID`. |
| 3 Data Source (Optional) | One approved table or view from the Intelligence tab, or none. A linked source must have a Honeywell ID column and share a function and role with section 2. Approved sources that are not offered are listed under the box, each with the reason. | *Open purchase orders* |
| 4 How Alerts Are Counted and Labelled | **Fields That Identify One Alert**: one row per field (**Add Field** adds a row); together they point to exactly one case. They cannot change while alerts are open. **Fields Shown As the Alert's Label**: one row per field, in the order shown; the arrows move a row. Names are lower case with underscores, and the form converts what you type. | Identify by two rows, `purchase_order` and `po_schedule_line`. Label by `purchase_order` then `material`. |
| 5 When Alerts Appear and Close | **What Kind of Situation It Is**: **Ongoing Situation** or **One-Time Event**. **Rank Within Alert Type**, on or off (Ongoing Situation only, see *Ranking Alerts Within the Alert Type*, below). **Days Before a Closed Alert Can Reappear**. | Ongoing Situation, ranking off, 7 days. |
| 6 How a Person Closes It | **Question Asked When the Person Opens the Alert**. Under **Ways to Close the Alert**: **Action** (with the actions that close it), **Acknowledge**, or both, and the **Dismiss** reasons (**Add a Reason**), each a code of at most 64 characters and the text the person sees. Dismiss is always available. Then **When the Same Alert Goes to Several People**: **Each Person Closes Their Own** or **One Person Closes It for Everyone**. | *Why is this line late, and what should I do about it?* Acknowledge. Reason *Goods in transit*. |
| 7 Escalation | Up to three **Escalation Steps** (**Add a Step**). Each step sends a copy of an alert that is still open after a number of hours to everyone with a function and role (**A Role**), or to one person by Honeywell ID (**A Person**). Hours are a whole number from 1 to 2,160 (90 days), and each step waits longer than the one before. Leave it empty to never escalate. See *When an Alert Is Escalated* in §4. | Step 1: after 24 hours, to ISC · Buyer Lead. |
| 8 How the Agent Creates These Alerts | **Where the Job Runs**: the Dataiku project and scenario. The section also lists, read-only, the **Values the Job Must Send With Each Alert**: `user_id` and every field from section 4. Each field must be a key of `entity_ref` (§2). | Project `SA_ISC_FULFILLMENT_BUYER`, scenario `detect_past_due`. |
| 9 Preview | Nothing. It shows the whole alert as a person sees it, with placeholders in ‹angle brackets› for each alert's data: the row on the radar, the question sent to the agent when the alert is opened, the owning agent's answer, a card for each action, and the resolve box. | Row *Past-due purchase order line* · ‹value› ‹value label› · ‹title sent by the job›. |

A new form starts as Ongoing Situation, ranking off, 7 days, Acknowledge, and Each Person Closes
Their Own, with one row for your function and the buyer role. Change what does not fit.

### What Create Draft Saves

The form is saved as one JSON document, the entry's descriptor. **Paste From JSON** on a new radar
alert fills the form from one; fields it leaves out keep the new form's defaults. For the worked
example in §2, the approved descriptor is:

```json
{
  "radar_id": "past_due_dpas_rated_po_line",
  "display_name": "Past-due DPAS-rated purchase order line",
  "description": "A DPAS-rated purchase order line has passed its delivery date and still has quantity outstanding.",
  "purpose": "A late rated line can delay a defence programme. Ask the vendor for a new date, or expedite the line.",
  "visible_to": [{"function": "ISC", "role": "buyer"}],
  "intelligence_id": "intel_isc_open_po",
  "key_fields": ["purchase_order", "po_schedule_line"],
  "display_fields": ["purchase_order", "material"],
  "kind": "condition",
  "rank_within_type": false,
  "suppression_days": 7,
  "on_open": "Why is this line late, and what should I do about it?",
  "resolve_by": ["acknowledge"],
  "resolve_for": "person",
  "actions": [],
  "dismiss_reasons": [
    {"code": "vendor_confirmed", "label": "Vendor confirmed a new date"},
    {"code": "goods_in_transit", "label": "Goods in transit"}
  ],
  "escalation": [{"after_hours": 24, "function": "ISC", "role": "buyer"}],
  "detection": "code",
  "runs_in": "Project SA_ISC_FULFILLMENT_BUYER, scenario detect_past_due"
}
```

On every run, the lane asks the Hub for the alert's declaration (`POST /api/ingest/radar-alerts`).
For this entry it receives:

```json
{
  "subagent_id": "sa_b5_fulfillment_buyer",
  "record_type": "past_due_dpas_rated_po_line",
  "title": "Past-due DPAS-rated purchase order line",
  "key_fields": ["purchase_order", "po_schedule_line"],
  "display_fields": ["purchase_order", "material"],
  "on_open": "Why is this line late, and what should I do about it?",
  "push_mode": "replace_all",
  "suppression_days": 7,
  "dismiss_reasons": [
    {"code": "vendor_confirmed", "label": "Vendor confirmed a new date"},
    {"code": "goods_in_transit", "label": "Goods in transit"},
    {"code": "handled_outside_cockpit", "label": "Handled outside Cockpit"}
  ],
  "ranked": false
}
```

Most form fields reach the lane unchanged. Three change on the way: `kind` becomes `push_mode`
(`condition` is `replace_all`, `event` is `delta`), `rank_within_type` becomes `ranked`, and the
standard dismiss reason is added after yours. Who receives the alert, how it is resolved and its
escalation stay in the Hub; your code never sees them.

### What Submit Refuses

**Submit for Review** refuses with these messages (HTTP 400). Approval runs the same checks again and
refuses with the same text (HTTP 409), for example when the data source lost a role in the meantime.

| Message | Cause |
|---|---|
| `The ID must be lower-case words joined by underscores, for example past_due_po_line.` | |
| `The ID can be at most 64 characters.` | Also refused when you create or save the draft. |
| `Fill in <field> in section 1.` | **Name**, **What It Tells the Person** or **Why It Matters, and What the Person Should Do** is empty. |
| `Choose who receives the alert in section 2. Every row needs both a function and a role.` | |
| `The data source <id> has no Honeywell ID column, so the alert cannot be sent to anyone. Add the column on its entry in the Intelligence tab.` | Step 1 above. |
| `The data source <id> is not available to the roles in section 2. ...` (or `The action <id> ...`) | The data source or action shares no function and role with section 2, **Who Receives It**. |
| `The action <id> is not approved in the Actions tab.` | |
| `Choose how a person closes the alert in section 6: Action, Acknowledge or both. Dismiss is always available.` | Neither box is ticked. |
| `Add at least one action under Action in section 6, or clear the Action box.` | |
| `Two Dismiss reasons have the same code. Each code must be different.` | |
| `The Dismiss reason code <code> is longer than 64 characters.` | |
| `handled_outside_cockpit is added to every alert automatically. Remove it from your reasons.` | |
| `"Other" cannot be a Dismiss reason. Name the outcome a person would choose, so it can be counted.` | A reason whose code is `other` or whose text is *Other*. |
| `An alert can have at most 3 escalation steps.` | |
| `Escalation step <n>: the hours must be a whole number from 1 to 2160.` | |
| `Escalation step <n>: each step must wait longer than the step before it.` | Step hours must increase: 24, then 72. |
| `Escalation step <n>: choose a function and role, or a person.` | A role step with no role chosen, or a person step with no Honeywell ID. |
| `Escalation step <n>: <id> is not a valid Honeywell ID.` | |
| `Escalation step <n>: the data source <id> is not available to <function> <role>. ...` | People who receive an escalated copy must be allowed to see the alert's data. Add the role to the data source's entry, or escalate to another role. |
| `Escalation step <n>: <function> <role> is not in section 2. ...` | The alert has no data source, so an escalated copy can go only to a role that receives the alert. Add the role to section 2, or link a data source that the role can see. |
| `Escalation step <n>: <id> has no Cockpit account.` (or `... is <function> <role>, and the data source <id> is not available to that role.`) | The named person must have a Cockpit account whose role can see the data source. |
| `Escalation step <n>: choose a role or a person, not both.` | |
| `Not in the cockpit's lists: <values>. Only the functions, roles and tags in cockpit_function, cockpit_role and cockpit_scope_tag can be used.` | Section 2 or an escalation step names a function or role that the cockpit does not list. Choose one from the drop-down. |
| `The fields that identify one alert cannot change while alerts are open. ...` | A new version changed **Fields That Identify One Alert** while alerts of this type are open. Clear them first (*Changing the Identity Fields*). |
| `Rank Within Alert Type needs Ongoing Situation in section 5, ...` | Ranking is on and the alert is a **One-Time Event**. Only a batch that holds every open alert can rank them all. |

### What the Capability's Submit Refuses

| Message | Cause |
|---|---|
| `<id> is not an approved radar alert.` | Step 3 has not happened yet. |
| `<id> is not available to this capability's functions and roles: its Who Can Use It rows share no function and role with this capability's.` | Section 2 of the radar alert shares no function and role with the capability's **Who can use it**. |
| `The radar alert <id> uses the data source <intelligence>. Add that data source under Intelligence on this agent too.` | Only for an alert that has a data source. |
| `The radar alert <id> is closed by running <actions>. Add it under Actions on this agent too.` (or `Add them ...`) | |
| `The radar alert <id> already belongs to <agent>. Each radar alert belongs to one agent.` | Approval checks this again. |

### The Switch

A cockpit admin presses **Switch Off** on the radar alert's entry and gives a reason; **Switch On**
reverses it. The buttons appear once a version has been approved. While the alert is off, the entry
shows *Switched off by <user> — <reason>*, the Hub refuses its records (a scheduled run
fails with `radar alert '<id>' is switched off`), and its open alerts are kept off every radar.
Nothing stored is changed, and switching it on shows them again.

### Clearing Alerts

**Clear Alerts** on the radar alert's entry closes every open alert of that type, for every user, in
one step. Use it to remove alerts that should not have been sent, for example from a faulty test run.
The entry's owner or a cockpit admin can use it once a version has been approved and alerts are open.

1. Press **Clear Alerts**.
2. Type the radar alert's ID to confirm. A different value clears nothing.
3. Give a reason.

The entry then says how many alerts were cleared. What happens:

- Each open alert is closed as Superseded, the state the Hub uses when the latest check no longer
  finds an alert, and records `cleared by <user>: <reason>` in `resolved_how`. The alerts leave every
  radar at once, and no notice is shown to the people who received them.
- Alerts that were already acknowledged, dismissed or actioned are not changed. Nothing is deleted:
  every alert, its user events and its action runs stay in the history and in the counts.
- An action card opened from a cleared alert is refused with *This alert was closed by the system*.
- The next batch the capability posts brings back any alert that still holds, as new. To stop new
  alerts too, switch the alert off (above).
- The Hub writes one `radar.ClearAlerts` audit row with who cleared it, the reason and the number closed.

Once no alert of the type is open, its identity fields can change in a new version. See *Changing
the Identity Fields*.

### A Record Type That Was Declared in Code Before the Registry

The migration that added the registry created one approved entry for each record type that already
existed, so nothing that was posting stopped. Such an entry names the capability that posted it,
marked *(not added to its entry yet)* in the list, and says that it was created automatically from
code written before the page existed. Open a new version of the entry to fill in who receives it,
its source and how it is resolved, and declare it on the capability (step 4 above).

### What Each Setting Does

#### The ID Cannot Change

In practice, you cannot reverse a change to either.

The ID is the `record_type` written on every alert. The registry does not let
an approved ID change. A different ID is a different radar alert, with its own entry, and the old
alerts stay under the old one.

#### Changing the Identity Fields

The identity fields build each alert's key, which the Hub uses to tell that a finding was already
raised. The registry refuses a new version that changes them while alerts of the type are open, and
the form locks them:

```
The fields that identify one alert cannot change while alerts are open. 1 open alert(s) were created
using [purchase_order, po_schedule_line]. Changing them to [purchase_order] would raise every one of
them again as a new alert. Use Clear Alerts to close them first, then submit this version.
```

Closed alerts do not block the change. To change the fields:

1. If the capability posts often, ask a cockpit admin to switch the alert off (*The Switch*). Otherwise
   its next batch reopens the alerts that still hold, and the fields lock again.
2. Press **Clear Alerts** (*Clearing Alerts*).
3. Open a new version, change **Fields That Identify One Alert**, and submit it for approval.
4. Once it is approved, ask the admin to switch the alert on. The capability's records must now carry
   the new fields in `entity_ref`.

After the change, every finding is treated as new. A case a person dismissed or acknowledged under the
old fields can be raised again, because its old alert no longer matches. Closed alerts and their history
stay in the counts under the same ID.

#### The Identity Fields and the Row Fields Answer Different Questions

The identity fields (form section 4, **Fields That Identify One Alert**) define which findings are
the same finding. The row fields (**Fields Shown As the Alert's Label**) define the name that a
person uses for the entity. The two match for most alerts. They differ when the identity is
composite or synthetic.

The worked example is that case. A purchase order (PO) is not the finding. One PO has many schedule
lines, which fall due on different dates. The identity is therefore `purchase_order,
po_schedule_line`. A buyer who reads a queue does not think in schedule lines, so the row is
labelled with the PO and the material:

| Fields Shown As the Alert's Label | Label shown |
|---|---|
| `purchase_order, material` | `4500071388 · MAT-1001` |
| Blank, so the identity fields | `4500071388 · 10` |

The chip is the entity label on a radar row. Both display. Only the first is useful. An alert keyed
on a hash or a date bucket has the same problem. `"2026-W31"` is a correct half of a dedupe key and
a poor label for a row.

> Every row field must be a key that your alerts' `entity_ref` contains. Otherwise the lane refuses
> the alert instead of posting it:
>
> ```
> ValueError: past_due_dpas_rated_po_line: the radar row would render with NO ENTITY NAME.
> The registry entry names the row by ['purchase_order', 'material'] and this alert's
> entity_ref carries ['delivery_date', 'po_schedule_line', 'purchase_order',
> 'remaining_qty', 'vendor_name'], so ['material'] cannot be read. Add those keys to
> entity_ref, or change the entry's row fields.
> ```
>
> A key that is present with an empty value is not refused. The Hub drops an empty field from the
> label and shows the rest, and the lane logs one line per run counting the empty values.

#### Ongoing Situation or One-Time Event

Form section 5. The lane reads the choice from the registry entry, and it decides how a batch is
treated:

| | Ongoing Situation | One-Time Event |
|---|---|---|
| A batch is | Every alert of this kind that is true now | Only the alerts it contains |
| An alert absent from a batch | No longer holds, and the Hub closes it | Was not evaluated, and nothing happens |
| Your query must be | The whole population, every run, with no watermark | Anything |
| A batch may be split into chunks | No | Yes |
| A batch may be empty | Only when the job says how many rows it tested (`source_rows`, §2) | Yes |

Choose **Ongoing Situation** when your detection evaluates the whole population on every run. This
is the normal case, and the worked example uses it. The example reads every open line on the view,
regardless of what changed. A line that no longer matches was therefore received or cancelled. The
buyer stops seeing it without having to dismiss it.

Choose **One-Time Event** when a batch cannot state which alerts it did not include. Examples are an
event feed, a watermarked query, and a job that reads one region at a time.

> If you narrow an ongoing situation's query to "rows changed since last run", change the entry to
> **One-Time Event** first. Otherwise every run closes every alert that it did not re-read, and every
> request still returns 200.

#### Ranking Alerts Within the Alert Type

Form section 5, **Rank Within Alert Type**. Turn it on when the agent should tell each person which
of their alerts of this kind to work first. It is available only for an **Ongoing Situation**.

When it is on:

- **Every alert carries a rank.** Each alert carries `rank` (§2): 1 is the most important.
  Each person's alerts of this kind are numbered 1 to X, where X is how many that person has, each
  number used once. Ranks are per person: two buyers each have their own #1.
- **Every run ranks everything again.** An ongoing situation's batch holds every alert that is true
  now, both alerts already open and new ones, so each run ranks them all from scratch. The Hub updates
  the rank on alerts that are already open; their history is kept.
- **A wrong ranking is refused whole.** A repeated rank, a gap, a missing rank or a batch without
  `complete_for` is refused before anything is written (§7, *At the Batch*). The Radar keeps the last
  good ranking until a correct run arrives. `commons` checks the same rule first, and posts nothing.
- **On the Radar** each alert shows `#1`, `#2`, and so on, and alerts of the type sort by rank.
  **Sort by Rank** (offered once any alert on the person's Radar has a rank) groups alerts by type and
  lists each type #1 to #X; with the **Type** filter set to one alert type, it shows that type in rank
  order. A dismissed alert that is still true keeps its rank, because the agent does not know who
  dismissed what. So a person who dismissed #2 sees #1, #3 and #4 until the next run. An escalated
  copy shows the original person's current rank: `#1 for Sam Lee (H1)`.

A `CockpitRadar` class (§5) builds one alert from one row: `semantics(row)` never sees the person's other rows.
So with a class, `rank` must already be in the row, as a column that numbers each person's rows over
exactly the rows your detection selects. A rank column computed in the view over a wider population
leaves gaps as soon as a param narrows the rows, and the run is refused:

```
ValueError: past_due_dpas_rated_po_line: user H123456 has 3 alert(s), so their ranks must be 1 to 3,
each used once; missing: [2]. Nothing was posted.
```

When the view cannot give that number, post with `RadarLane.post` (§2) and number each person's
alerts in your own code before you post them:

```python
def ranked(alerts):
    """Number each person's alerts 1 to n, the oldest delivery date first."""
    by_person = {}
    for alert in alerts:
        by_person.setdefault(alert["user_id"], []).append(alert)
    for own in by_person.values():
        own.sort(key=lambda alert: alert["entity_ref"]["delivery_date"])
        for n, alert in enumerate(own, start=1):
            alert["rank"] = n
    return alerts
```

Do not use `priority` for this. `priority` is a band shared by every alert type on the Radar; `rank` is
the order within one type for one person.

#### How Long a Closed Alert Stays Closed

Form section 5, **Days Before a Closed Alert Can Reappear**. It sets how long a person's dismissal
holds before the same finding can appear again. Blank means that it never returns.

A suppression policy states how often you are willing to ask somebody again about a finding that
they already dismissed. The worked example uses 7. A capability that reports order variances uses
30. The reason for the difference is as follows. A dismissed order variance is much the same
variance a month later. A past-due line becomes later every day. A line dismissed on Monday as
"goods in transit" that is still open the following Monday is new information.

#### The Question That the Drill-In Sends

Form section 6, **Question Asked When the Person Opens the Alert**. It is optional, and it is
reviewed with the entry.

| The user | What your respond door is asked |
|---|---|
| Taps the row and types nothing | The entry's question |
| Types their own question | The user's question. The entry's question is ignored. |
| Taps an alert whose entry has none | "Explain what this alert is and what the user should do about it." |

The entry's question fills a blank question and never replaces a person's question. Reports follow
the same rule.

Every drill-in question is followed by the alert's details, so the agent, and the orchestrator's help
if the agent declines, sees what the person saw:

```
Why is this line late, and what should I do about it?

The radar alert the user opened:
- Alert type: Past-Due PO Line
- Title: PO 4500071388 line 10 is 11 days late — 240 of MAT-1001 from ACME CORP
- Days Late: 11
- Exposure: 18400 USD
- Priority: 3
- Rank: 1
- Record: purchase_order=4500071388, po_schedule_line=10
- Source systems: VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER
- Data as of: 2026-09-12T04:00:00
```

The value line is labelled with the record's `value_hint_label`. Lines with no value are left out.

Ask for information that the row does not already show. The title is on screen before the tap:
`PO 4500071388 line 10 is 11 days late — 240 of MAT-1001 from ACME CORP`. A question about what is
late makes your capability repeat the row. The buyer needs the reason and the next step.

> Without an entry question, what is said about the finding is decided inside a respond door's
> prompt, which is outside review and differs in every capability. Write the question on the entry.

The Hub reads the question when the alert is opened, from the entry's approved version. It is not
written on the alert, so a new approved version changes the question for alerts already on a radar.
The dismiss reasons and the row fields behave the same way.

#### The Dismiss Reasons

Form section 6, the **Dismiss** reasons (**Add a Reason**). They are the closed list that the dismiss
control displays. A stored dismissal is recorded against the code. A code therefore cannot change
once a person has used it, and changing one relabels past dismissals. Labels are display text, and
you can reword them in a new version at any time. A code is at most 64 characters.

Write reasons that a user would choose, not a generic vocabulary. With codes, a question such as "how
often is this alert dismissed as *detection is wrong*" becomes a `GROUP BY` query, not a text-mining
task. This works only if the codes distinguish outcomes that are useful to count.

The Hub adds the standard reasons to every alert, after yours. Today there is one: *Handled outside
Cockpit* (`handled_outside_cockpit`), for a finding that was right but dealt with another way. The
form lists it under your reasons, marked **Standard**, and you cannot change or remove it. Do not
declare it yourself; the registry refuses it. An alert with no reasons of its own is valid and offers
the standard reasons only.

*Other* cannot be a reason, because a catch-all counts nothing.

---

## 2 · Send the Alerts From a Scenario

Your capability's job finds the alerts and posts them. It can be one Python step in a DSS scenario.
It needs:

- the radar alert registered, approved and declared on your capability (§1);
- the three Hub variables, `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY` and
  `COCKPIT_HUB_INGEST_CREDENTIAL` (*The Three Deployment Variables*, below);
- `cap_commons`, which every capability project already has. `RadarLane` is in it.

It needs no class, no detection file and no file in your project library.

### How the Scenario Maps to the Registry

The registry entry holds every setting. The scenario sends only each alert's data. `RadarLane` reads
the entry from the Hub on every run, so a change to the entry takes effect on the next run, with no
code change.

| Registry entry (form section) | What the scenario sends for each alert |
|---|---|
| 1 ID | The first argument of `RadarLane.post`, for example `"past_due_dpas_rated_po_line"`. |
| 1 Name, What It Tells the Person, Why It Matters | Nothing. The radar shows the entry's name. |
| 2 Who Receives It | `user_id`: the Honeywell ID of the one person this alert is for. They must hold a function and role in section 2. |
| 3 Data Source (Optional) | Nothing. If one is linked, `user_id` normally comes from its Honeywell ID column. |
| 4 Fields That Identify One Alert | A key in `entity_ref` for each field, with its value. The Hub builds the alert's key from them (`dedupe_key`, below). |
| 4 Fields Shown As the Alert's Label | A key in `entity_ref` for each field. |
| 5 Ongoing Situation or One-Time Event | For an Ongoing Situation: every alert that is true now, and `source_rows`. For a One-Time Event: the new ones. |
| 5 Rank Within Alert Type | `rank` on every alert, 1 to X per person, when it is on. |
| 5 Days Before a Closed Alert Can Reappear | Nothing. The Hub applies it. |
| 6 Question Asked When the Person Opens the Alert | Nothing. The Hub sends it with the stored alert when a person opens it (§4). |
| 6 Ways to Close the Alert, Dismiss reasons, who closes it | Nothing. The Hub applies them. |
| 7 Escalation | Nothing. The Hub applies it. |
| — | `title`: one sentence about this alert. `as_of`: when the data was true, read from the data. Optional: `priority`, the four `value_*` fields, and any other value the agent needs in `entity_ref`. |

### The Scenario Step

Paste this into a Python step of a scenario, then change the names, columns and wording to your own
alert. It reads the open lines, builds one alert per late line, and posts them all with
`RadarLane.post`. The registry entry it posts against is the one in §1, *What Create Draft Saves*.

```python
"""Post every past-due DPAS-rated purchase order line as a radar alert."""
from datetime import date

import dataiku

from commons import findings
from commons.adapters.dss import post, variable
from commons.radar import RadarLane

LANE = RadarLane("sa_b5_fulfillment_buyer", config_fn=variable, post_fn=post)


def due_date(line):
    return findings.as_of(line["DELIVERY_DATE"], column="DELIVERY_DATE",
                          context=str(line["PURCHASE_ORDER"]),
                          what="this line's delivery date").date()


def as_alert(line):
    """One alert for one late line. `line` is a dict of column values."""
    po, item = str(line["PURCHASE_ORDER"]), str(line["PO_SCHEDULE_LINE"])
    due = due_date(line).isoformat()
    return {
        "user_id": line["PURCHASING_GROUP_ID"],
        "as_of": findings.as_of(line["LOADED_AT"], column="LOADED_AT", context=po),
        "title": f"PO {po} line {item} was due on {due}",
        "entity_ref": {"purchase_order": po, "po_schedule_line": item,
                       "material": line["MATERIAL_NUM_DISPLAY"], "delivery_date": due},
    }


def run(lines, today):
    """Post every late line. `lines` is every open DPAS-rated line the job read."""
    alerts = [as_alert(line) for line in lines if due_date(line) < today]
    return LANE.post("past_due_dpas_rated_po_line", alerts,
                     source_rows=len(lines),
                     source_systems=["VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER"])


lines = dataiku.Dataset("consumption_table_fulfillment_buyer").get_dataframe().to_dict("records")
print(run(lines, date.today()))
```

Each alert is a dict: `user_id`, `as_of`, `title`, `entity_ref` with every identity field, and the
optional keys (*Each Alert's Fields*, below). `findings.as_of` reads a timestamp from the data and
raises instead of falling back to a clock. The lane reads the registry entry, composes each
`dedupe_key`, checks the row fields, and posts. For a ranked alert, pass the list through `ranked()`
(*Ranking Alerts Within the Alert Type*, §1) before you post it.

| | An Ongoing Situation | A One-Time Event |
|---|---|---|
| `alerts` must be | Every alert that is true now | The new ones |
| An empty list | Needs `source_rows`, the number of rows your job tested. Zero is refused. | Is posted, and changes nothing. |

`source_rows` does the job that `BASE_PREDICATE` does for a class (§5). An empty list closes every open
alert of this kind, so the lane must know that the source was read. On a clean day, `run` above
tested 1,250 lines and found none late. The lane logs a warning and posts an empty complete batch,
which closes the open alerts:

```
past_due_dpas_rated_po_line: 1250 row(s) tested and none is an alert. Posting an empty complete
batch, which closes every open alert of this kind.
```

When the source did not load, `lines` is empty, `source_rows` is 0, and nothing is posted:

```
RuntimeError: past_due_dpas_rated_po_line is an ongoing situation and no alert was given.
Posting an empty list closes every open alert of this kind, so say how many rows were tested:
source_rows=<count>. Zero rows means the source did not load; nothing was posted.
```

### Each Alert's Fields

`user_id`, `as_of`, `title` and `entity_ref` (with every identity field of the entry) are required.
The rest are optional, and the four `value_*` keys go together: all four or none.

| Key | Notes |
|---|---|
| `user_id` | A value from your data. If yours comes from a lookup or from configuration, stop. The finding is then not addressed to anyone that the Hub can show it to. |
| `as_of` | A `datetime` read from the data, with `findings.as_of` (or `self.as_of(row)` in a class), which raises an error instead of falling back to a clock. A record with the wrong date is worse than a run that fails and gets investigated. |
| `title` | One sentence, per row. Not the alert's name, which is on the registry entry. |
| `entity_ref` | Every identity field of the entry, and the values the drill-in receives by name. See below. |
| `priority` | An integer band. The Hub sorts by `priority` ascending by default. |
| `rank` | Required when the entry has **Rank Within Alert Type** on, and refused when it is off: 1 to X among this person's alerts of the type, each used once. See *Ranking Alerts Within the Alert Type* in §1. |
| The four `value_*` | A group. The Hub refuses `value_amount` without `value_unit` and `value_hint_label`. `commons` requires all four, refuses an incomplete group first, and names the record instead of returning one line of a rejected batch. |
| Lengths | `value_unit` up to 32 characters (a short code such as `USD`, `BUOM` or `%`); `value_display` and `value_hint_label` up to 64; `user_id` up to 64; the composed `dedupe_key` up to 200. `title` has no limit, so put longer wording there. |

Any other key is refused, and the message states the fix:

```
ValueError: past_due_dpas_rated_po_line: the semantics callback returned ['buyer'], which the
ingest contract does not carry. Add it to entity_ref if the drill-in needs it.
```

`action_refs` is one of those keys. A radar record from `commons` cannot carry it. To offer an
action on an alert, propose it in the drill-in answer (§4).

### `dedupe_key`: You Do Not Write It

`dedupe_key` makes the same condition one row that is refreshed, instead of a new row on every run.
You decide what it is made of on the registry entry, with **Fields That Identify One Alert** (form
section 4). Those fields decide which alerts are the same alert, and therefore when an alert is
refreshed, closed, or kept closed after a dismissal (§3).
The Hub composes it from the values of the registry entry's identity fields in `entity_ref`, in the
entry's order, lowercased, and joined on `|`:

```
entity_ref {"purchase_order": "4500071388", "po_schedule_line": "10", ...}   ->   "4500071388|10"
```

So every identity field must be a key of `entity_ref`, with a value. The Hub refuses an alert that
lacks one, and names it:

```
entity_ref has no po_schedule_line; the registry entry identifies one alert by
[purchase_order, po_schedule_line], and each must be a key of entity_ref
```

`RadarLane` composes the same key before it posts, and raises the same problem as a `ValueError`
naming the missing field. A sent `dedupe_key` that does not match the Hub's own, ignoring case, is
refused. A job that posts without `commons` leaves `dedupe_key` out.

`key_values` is optional. Values in it are copied into `entity_ref`, and a value given in both must
be the same.

> Choose the key for what identifies the finding, not for what the finding states. The quantity, the
> date, the severity, and the age all change while the finding stays the same. If you put any of them
> in the key, every run creates a new row. The radar fills with duplicates that each look correct. A
> dismissal then applies to a record that will not exist after the next run.

### What `entity_ref` Must Carry

When a user drills in, the question carries the alert's title, summary and value as text (§1, *The Question That the Drill-In Sends*), but
only `entity_ref` holds values by name for your capability to look the finding up. It therefore
contains three kinds of value, and no others:

1. Every identity field and every row field of the registry entry. The Hub refuses an alert that
   lacks an identity field (*`dedupe_key`*, above), and the lane refuses one that lacks a row field.
2. Every value that the drill-in needs to answer about this finding, such as the vendor and the date.
3. The declared params of any action that this finding can propose, under the action's own param
   names. The respond door searches `entity_ref` for them by name.

`sa_b5_fulfillment_buyer` declares `actions: []`, so the worked example has no item 3.
A capability that proposes a transfer action uses that action's param names as its `entity_ref` keys.
One pair is easy to reverse: `dest_plant` is the plant that is short, and `source_plant` is the plant
that could supply it. If you reverse them, the action proposes moving stock in the wrong direction.
The confirmation sentence reads correctly in either direction, so the user does not notice.

Omit a key instead of sending `""`. The respond door requests a missing required param from the
user. An empty string passes the presence check with a value that nobody chose.

Every value returns as a string. The ingest route converts `entity_ref` values to strings when it
stores them, so a quantity that you send as a number returns as `"240"`. Send dates and quantities as
strings yourself, as the worked example does: a warehouse timestamp or a NumPy integer cannot be
sent as JSON.

Each run refreshes an open alert's `entity_ref`, `priority` and `value_*` fields, so a drill-in always
receives the latest run's values (§3).

### The Three Deployment Variables

`commons.adapters.dss.variable` reads the environment first, then
`dataiku.get_custom_variables()`. That call returns instance (node) variables merged with project
variables. When both levels define a variable, the project value takes precedence. The code reads
either level. The correct level depends on the value, not on the code:

| Level | For | Because |
|---|---|---|
| Node: **Administration → Settings → Global variables** | `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY`, `COCKPIT_HUB_INGEST_CREDENTIAL` | There is one Hub and one credential. Per-project values create N copies of one value, and the copies can diverge. The warehouse is not on this list. `TABLE` is resolved from the dataset, so there is no database or schema to configure. |
| Project | Your own threshold, such as `COCKPIT_B5_MIN_REMAINING_QTY` | The value is this capability's decision alone. |

| Variable | Unset means |
|---|---|
| `COCKPIT_HUB_BASE_URL` | `NotConfigured: COCKPIT_HUB_BASE_URL is not set; this capability cannot post its radar alerts` |
| `COCKPIT_DSS_API_KEY` | `NotConfigured: ... without it the request never reaches the Hub — nginx refuses it with DSS's own 401 page` |
| `COCKPIT_HUB_INGEST_CREDENTIAL` | `NotConfigured: ... the backend would refuse the batch with 401` |

The lane checks all three before any other work. A misconfigured deployment therefore fails with a
clear message, not with a 401 three stack frames deep. Optional variables: `COCKPIT_DETECT_MAX_ROWS`
(50000), `COCKPIT_HUB_TIMEOUT` (30 seconds), `COCKPIT_INGEST_CHUNK_SIZE` (500), `COCKPIT_CA_BUNDLE`
(the certificate bundle used to verify the Hub, see *Tech Enablement* §6), and any variable that you
name for your own threshold.

### The Two 401s

The body of a 401 identifies which component refused the request. An HTML (Hypertext Markup
Language) body comes from DSS, and a JSON body comes from the Hub. Neither is retryable, and both
indicate a configuration error. The two headers involved are built in one place only:
`commons.hub.HubConnection.headers()`.

### Check the Connection

Run this in a notebook in your project before the first run. It makes the same call the lane makes
first on every run, with the same variables, headers and certificate check, so it tests both
credentials, the connection and the registry in one step. Use your own capability's id.

```python
from commons.adapters.dss import post, variable
from commons.hub import HubConnection

hub = HubConnection(config_fn=variable, post_fn=post)
hub.require("check the connection")
r = hub.post("/api/ingest/radar-alerts",
             {"subagent_id": "sa_b5_fulfillment_buyer", "record_types": []})
print(r.status_code, r.body if r.status_code == 200 else r.text[:200])
```

| Result | Meaning |
|---|---|
| `200 {'alerts': [...], 'errors': []}` | The project reaches the Hub, and both credentials are right. `alerts` lists every approved radar alert your capability owns; an empty list means none is approved and declared yet (§1). |
| `401 {"detail":"Invalid or missing ingest service credential."}` | The Hub refused it: `COCKPIT_HUB_INGEST_CREDENTIAL` does not match. |
| `401 <html><head><title>401 Authorization Required</title>...` | DSS refused it: `COCKPIT_DSS_API_KEY` is wrong or unset. |
| `ConnectionError` naming `NameResolutionError`, `Failed to resolve` or `Name or service not known` | The host in `COCKPIT_HUB_BASE_URL` does not exist. Compare it character by character with the node value. |
| `SSLError` naming `CERTIFICATE_VERIFY_FAILED` | The node does not trust the Hub's internal certificate. Set `COCKPIT_CA_BUNDLE` (*Tech Enablement* §6). Never turn verification off. |
| `NotConfigured` naming a variable | That variable is not set. See the table above. |
| Anything else | Stop and send the output to the cockpit platform team. |

*Tech Enablement* §8 describes a longer diagnostic notebook for the platform team.

### What the Lane Does, in Order

Each step below is an ordering decision. If the order is wrong, nothing reports it:

1. Configuration checks: the three variables above.
2. Read the registry entry: the lane asks the Hub for the radar alert's declaration
   (`POST /api/ingest/radar-alerts`) on every run. If the alert is not registered, not approved,
   switched off or not owned by your capability, the lane raises an error with the Hub's reason
   and reads nothing. A change to the entry therefore takes effect on the next run, with no code
   change.
3. Read, for a class only (§5): one statement, with your `params(now)` and the row ceiling as a
   `LIMIT`. If the read reaches the ceiling for an ongoing situation, the lane raises an error and
   posts nothing. A truncated batch would close every alert that the truncation dropped. For a
   one-time event, the lane logs a warning and posts the batch.
4. Build: one record per alert you pass (or per row, through a class's `semantics()`), with the
   entry's identity and row fields checked for each.
5. Chunk policy: a one-time event's batch is split into chunks of 500. An ongoing situation's batch
   goes in one request, whatever its size, because a second chunk's sweep would close the first
   chunk's alerts.
6. Zero-findings check: only for an ongoing situation, and only when there are no alerts.
   `RadarLane.post` needs `source_rows`; a class counts the source itself (§5).
7. Post, accumulate the counters, and raise an error on any rejection. This step prevents a scenario
   that succeeds while the radar stays empty. The HTTP status does not show that failure, because the
   route reports per-record rejections in `errors[]` with a 200 response.

### What the Registry Entry Does

Registration is the Workbench entry (§1), not a POST request and not a migration. Every feature
reads the approved entry, among them:

- The ingest gate: records are accepted only for an approved, switched-on alert that the posting
  capability owns.
- Ranking: the ingest route checks each batch of a ranked alert (§1).
- The dismiss control: the reasons come from the entry of each alert's own kind.
- The Radar pill: it shows the entry's name.
- The chip: it shows the entry's row fields, with the identity fields as the fallback.
- The opening question: the drill-in sends the entry's question (§1, §4).
- The resolve panel: it offers what the entry declares, and one resolution closes every copy when
  the entry says so (§4).
- Escalation: the Hub copies overdue alerts to the entry's escalation steps (§4).

A change to an entry takes effect when its new version is approved. The Hub rereads the registry
within 30 seconds.

`INGEST__SELF_REGISTRATION=true` on the Hub lets a capability create a record type by posting it,
as before the registry. It is off by default and is a recovery setting for the platform team, not a
way to skip registration.

### The Schedule

Run the scenario on the same schedule as the source load. Its one step is the code in *The Scenario
Step*, above. If you want that code reviewed and versioned with your project, move the functions into
a module of your project library and keep two lines in the step:

```python
from mr_lib.radar_jobs import post_past_due
print(post_past_due())
```

With a class (§5), the step calls the lane's detector the same way: `print(detect_past_due())`.

The `print` is required. `RadarLane.post` returns the counters, but a scenario step
discards the return value. `findings.run` also logs the same counters at `INFO`, on a module logger.
Whether an `INFO` line reaches a DSS step-run-log depends on the root logger configuration in that
code environment. The library does not control that configuration. `print` always writes to the
step's stdout. Without it, a successful run writes nothing to the log, and only a failure is visible.

A complete batch is never split, whatever its size; `COCKPIT_INGEST_CHUNK_SIZE` applies only to
one-time events.

> **Before you schedule it.** Run the step once by hand. It returns the Hub's
> counters, `{'accepted': 3, 'rejected': 0, 'errors': [], 'suppressed': 0,
> 'superseded_by_type': {'past_due_dpas_rated_po_line': 0}}`, and it raises an error if anything
> failed. Check `superseded_by_type` in particular. A first run must supersede
> nothing. A nonzero number there on a first run means that your job finds fewer alerts than you intend.

---

## 3 · The Lifecycle: Who Writes Each State

| State | Written by | On |
|---|---|---|
| `New` | The ingest route | A record that did not exist |
| `Seen` | `POST /api/assistant/session` (or its `/stream` form) | The first drill-in on a `New` alert, except when an admin runs the Cockpit as the user |
| `Acknowledged` | `POST /api/radar/{id}/acknowledge` with the drill-in's `sessionId`, or the Radar list's bulk call (`POST /api/radar/bulk`). Refused when the radar alert does not offer Acknowledge. | A person |
| `Dismissed` | `POST /api/radar/{id}/dismiss` with the drill-in's `sessionId`, or the bulk call | A person, with a code from your vocabulary or the platform's |
| `Actioned` | `POST /api/actions/{id}/execute` | A successful execution, not a replay, of an action proposed in this alert's drill-in, when the entry lets that action close the alert (§4) |
| `Superseded` | The ingest route's sweep | A `replace_all` batch that did not contain this `dedupe_key` |
| `Expired` | Nothing | No event |

> `Expired` is in the enum, and nothing writes it. It is terminal. Both stores name it only to
> exclude it from suppression, together with `Superseded`. There is no expiry job. Do not design
> around it, and do not tell a user that a finding expires. It does not.

### What a Re-Detection Does to a Row

This behaviour is not obvious, and it is the reason that `suppression_days` exists.

| The row is | A re-detection |
|---|---|
| Open (`New`, `Seen`) | Refreshes it in place: title, `entity_ref`, priority, rank, the `value_*` fields, scope tags and `as_of`. The state does not change. |
| `Superseded` or `Expired` | Resets it immediately, regardless of the window |
| `Acknowledged`, `Dismissed`, `Actioned` | Resets it only after `suppression_days` have passed since the state changed. Until then, the row is unchanged, and the batch reports it as `suppressed`. It is counted separately from `accepted`, because it was not written. It is counted separately from `rejected`, because nothing was wrong with it. |

A system-terminal state resets immediately, because no person made a decision. `Superseded` is the
platform's bookkeeping: the finding stopped holding and then held again, so it is open again.
`Dismissed` is a person's judgement. If the radar shows a dismissed finding again the next morning,
users learn to ignore the radar.

A lapsed dismissal resets the existing row instead of creating a second row. The history (who closed
the row, with which code, and when) therefore stays attached to the finding. A new row would start
with no history, and nothing would report the loss.

For the worked example's line 10, with 7 days on the entry, three runs return:

| When | What happens | The run returns |
|---|---|---|
| Run 1, Monday | The line is late for the first time. | `accepted: 1` |
| Monday afternoon | The buyer dismisses it as *Goods in transit*. | |
| Run 2, Tuesday | The line is still late, and the dismissal holds. | `accepted: 0, suppressed: 1`. Nothing is swept, because a suppressed record still counts as present. |
| Run 3, eight days after the dismissal | The line is still late, and the 7 days have passed. | `accepted: 1`. The same row is back in `New`, with its history. |

### What the Sweep Closes, and What It Does Not

A `replace_all` batch names its own type in `complete_for`. After the Hub writes the records, it
supersedes every open record of that `(subagent_id, record_type)` whose `dedupe_key` the batch did not
contain. Three guards apply. Each one is necessary, because a broken run must not empty a queue:

- Another record type is not affected, and neither is another capability's type.
- A suppressed record still counts as present. The finding still holds, and a person chose to close
  the row. Treating it as absent would supersede a row that somebody dismissed on purpose. A batch
  whose records are all suppressed is still a complete batch, and it sweeps.
- A batch with any rejection does not sweep. A partial batch is not a complete set. The result
  reports the reason:
  `"1 record(s) were rejected, so this batch is not a complete set; no record type was swept"`.

> The sweep applies per type, not per user. It closes every open record of the type, across all
> owners. This is correct for `replace_all`, because the batch states that it is the complete open set
> for the type. A detection job must therefore never post a partial population. A query that narrows
> to one buyer by mistake closes every other buyer's rows and returns 200.

---

## 4 · Drill-In: What Your Capability Receives

A user clicks a radar row. The Hub sends the request to the routing tier (the orchestrator: the
platform component that picks which capability answers) with the alert's capability already named.
The tier skips its choice and calls that capability, provided the user may use it; otherwise it
routes the question as an ordinary one. The Hub anchors the session to your capability.

An alert that is already closed calls no agent: the user sees who resolved it and when.

### Where Each Part Comes From

The request is built from three places: the registry entry (§1), the alert as your scenario last
posted it (§2), and the Hub.

| Part of the request | Comes from | Who sets it |
|---|---|---|
| The question's first line | The entry's **Question Asked When the Person Opens the Alert** (`on_open`), or the user's own question, or the default sentence (§1, *The Question That the Drill-In Sends*) | You, on the registry entry |
| `Alert type` in the details | The entry's display name | You, on the registry entry |
| `Title`, the value line, `Exposure`, `Priority`, `Rank`, `Record`, `Source systems`, `Data as of` | The stored alert: `title`, the four `value_*` keys, `priority`, `rank`, `entity_ref`, `source_systems` and `as_of`, as the last run sent them | Your scenario |
| `entity_ref` | The stored alert's `entity_ref`, every value as a string | Your scenario |
| `as_of` | The stored alert's `as_of` | Your scenario |
| `subagent_id`, `inciting_subagent_id` | The capability that owns the alert | The registry |
| `user_context` | The signed-in person: Honeywell ID, role, function, profile and scope tags | The Hub |
| `history` | Empty on the drill-in. Follow-ups in the session carry up to 12 earlier turns. | The Hub |
| `memory` | Lessons approved for your capability, and the user's saved preferences. Only when memory is on. | Capability owner and user |
| `action_catalog` | The approved actions declared on your capability's entry. Only when it declares some. | The registry |
| `params.report_templates`, `params.report_person` | The approved report templates and the person's automatic inputs. Only when templates exist. | The registry |
| `session_id`, `trace_id` | New for this drill-in | The Hub |

The Hub reads the entry when the alert is opened, from its approved version. A new approved version
changes the question and the alert type for alerts already on a radar. Everything else is what the
last run stored.

Never sent to your capability: the identity fields, the row fields, who receives the alert, how it
is resolved, the dismiss reasons, the escalation chain and the data source. `summary` and
`action_refs` are not part of the record a scenario posts, so they never appear.

### The Request, for the Worked Example

The person `H123456` taps the alert that the §2 scenario posted for PO 4500071388 line 10. Your
respond door receives:

```json
{
  "trace_id": "<new>",
  "session_id": "<new>",
  "source": "record",
  "subagent_id": "sa_b5_fulfillment_buyer",
  "inciting_subagent_id": "sa_b5_fulfillment_buyer",
  "entity_ref": {
    "purchase_order": "4500071388",
    "po_schedule_line": "10",
    "material": "MAT-1001",
    "delivery_date": "2026-11-27"
  },
  "as_of": "2026-12-08T04:00:00",
  "params": {
    "question": "Why is this line late, and what should I do about it?\n\nThe radar alert the user opened:\n- Alert type: Past-due DPAS-rated purchase order line\n- Title: PO 4500071388 line 10 was due on 2026-11-27\n- Record: purchase_order=4500071388, po_schedule_line=10, material=MAT-1001, delivery_date=2026-11-27\n- Source systems: VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER\n- Data as of: 2026-12-08T04:00:00"
  },
  "pinned_specs": [],
  "history": [],
  "user_context": {
    "subject": "H123456", "role": "buyer", "function": "ISC",
    "profile_id": "supply_chain_ops", "tags": []
  }
}
```

`memory`, `action_catalog` and the report keys are added only in the cases the table names. The
scenario sent no `value_*` keys, `priority` or `rank`, so those lines are left out of the details.
An alert with them adds, for example, `- Days Late: 11` (labelled by `value_hint_label`),
`- Exposure: 18400 USD`, `- Priority: 3` and `- Rank: 1`.

### What the Model Reads

A capability built on `CockpitAgent` turns that request into these messages, in this order (the
default `brief()`; *The Agent Class*, §7):

| # | Role | Content for the worked example |
|---|---|---|
| 1 | `system` | Your `INSTRUCTIONS` with the shared guidance, then `Today is Tuesday 8 December 2026 (UTC).` |
| 2 | `system` | `The calling user's Honeywell (buyer, planner) ID is H123456.` |
| 3 | `system` | Report templates, actions, lessons and preferences, each only when the request carries them |
| 4 | `user` | `The user opened this record: {"delivery_date": "2026-11-27", "material": "MAT-1001", "po_schedule_line": "10", "purchase_order": "4500071388"}` |
| 5 | `user` | The question, exactly as in `params.question` above |

Your tools then look the finding up in your data by the `entity_ref` values. Put in `entity_ref`
every value the agent needs to find the row; a value that is only in the title reaches the model
as text and cannot be passed to a tool reliably.

The session is anchored, and the anchor does not change. Every follow-up in that session is answered
by you (`continued`), or by a capability inside the session's subject area as a guest (`guest`). An
unrelated question closes the session instead of anchoring it again.

A drill-in also writes a `Drilled` interaction row that names the session and the trace. The outcome
join uses that row as positive evidence. A finding that somebody opened is therefore distinguishable
from one that nobody opened.

### How the User Resolves the Alert

Your drill-in answer's card ends with a **Resolve This Radar Alert** section. What it offers is
declared in the registry entry (form section 6). Dismiss is always offered.

| The entry declares | The panel offers | The alert becomes |
|---|---|---|
| **Action** | **Dismiss**. Beside a proposed action, the panel reads *Run the proposed action above to resolve this alert, or dismiss it if it does not apply.* Running one of the entry's actions, proposed in your answer, resolves the alert. | `Actioned` when that action succeeds, or `Dismissed` |
| **Acknowledge** | **Acknowledge** and **Dismiss**. An action that your answer proposes can still run, but it does not resolve the alert. | `Acknowledged` or `Dismissed` |
| Both | **Acknowledge** and **Dismiss**, and running one of the entry's actions also resolves it | `Actioned`, `Acknowledged` or `Dismissed` |

An action resolves the alert only when the entry offers **Action** and lists that action. Any other
action that succeeds is recorded, but the alert stays open.

An alert that declares **Action** only, and whose answer proposes no action, leaves the user with
**Dismiss** alone. Propose one of the entry's actions (an `action` block, or a `form` block with an
`action_id`) on every drill-in of such an alert, and only when running it resolves the finding.

An entry created from a record type that was declared in code (§1) does not say how it is resolved
until a new version does. Until then the panel decides from the answer, as it did before the
registry: **Dismiss** only beside a proposed action, **Acknowledge** and **Dismiss** otherwise, and
any proposed action that succeeds resolves the alert.

The section stays on that answer until the alert is resolved, even after the user asks follow-ups,
changes the subject or opens another alert. Resolving does not end the conversation.

A resolution from an opened alert names its drill-in: Acknowledge and Dismiss send its `sessionId`
and the drill-in answer's `traceId`, and an action on a radar alert must come from that alert's
drill-in. The Hub refuses anything else, so the interaction ledger traces each resolution, in time
order, to the drill-in and the turns before it. The Radar list's bulk **Acknowledge** and **Dismiss**
are recorded with a batch id instead. Once the alert is resolved, its action cards are withdrawn and
the Hub refuses the execution.

### When an Alert Goes to More Than One Person

Your job can send the same alert to several people: one alert per person, with the same identity
values. Each person gets their own copy. Form section 6, **When the Same Alert Goes to Several
People**, decides what one person's resolution does:

| Setting | Jane runs the action, acknowledges or dismisses | Sam's copy |
|---|---|---|
| **Each Person Closes Their Own** (the default) | Closes Jane's copy. | Stays open until Sam resolves it, or a run no longer finds it. |
| **One Person Closes It for Everyone** | Closes every copy at once, in one step. | Closes too, recording that Jane resolved it, when, and how. |

With **One Person Closes It for Everyone**:

- Every copy of one alert carries the same group id: the alert's ID and its `dedupe_key`.
- Before anyone resolves it, the resolve panel says who else has it: *Also sent to Sam Lee. Resolving
  it here resolves it for them.*
- If Sam's Radar still shows the alert, its next check greys the row out with *Resolved by Jane Doe
  (E204117) on Nov 16 at 10:42 UTC: ran Expedite PO line.* The row no longer opens.
- If Sam opens it anyway, or already had it open, he sees the same line. The agent is not called, and
  his Acknowledge, Dismiss and action cards are refused.
- If two people resolve it at the same moment, the first one counts, and the second sees who resolved
  it.
- On later runs, every copy stays closed for the same number of days and reopens together. A copy
  for a new recipient of an alert that is still closed is created closed.
- Sam's interaction history records a `GroupResolved` row naming Jane, not an action of his own.

A run that no longer finds the alert closes every copy, whichever setting is chosen.

### When an Alert Is Escalated

Form section 7, **Escalation**, sends an alert that nobody closes on to someone else. Nothing in your
job changes: the Hub does it.

- **When.** A copy that is still open (New or Seen) the given number of hours after it opened is
  copied to the step's people. Each step counts from when the copy opened, so a step of 72 hours fires
  48 hours after a step of 24. A copy opens when it is created, or when a closed copy reappears.
- **Which copy.** When an alert went to several people, the Hub escalates one copy of it: the one
  that opened first.
- **To whom.** A role step goes to every Cockpit user with that function and role. A person step
  goes to one Honeywell ID. The person who already has the copy is skipped. So is anyone whose access
  (their role, or the alert's scope tags, §5) does not cover the alert's data.
- **Once.** Each person receives one copy per alert, however often the Hub checks. It shows on their
  Radar as *Escalated to you: open with Sam Lee (H1) since Nov 23, 02:05 PM UTC.* The original row
  shows *Escalated to Lee Park (H2).* On a ranked alert, the copy shows the original person's current
  rank, for example `#1 for Sam Lee (H1)`.
- **Closing.** When anyone in the chain closes their copy, the original and every escalated copy close
  together, whatever **When the Same Alert Goes to Several People** says. The others see who closed it,
  as with a group alert. If the alert later reopens and is still open after the step's hours, the
  escalated copy reopens too.
- **When it runs.** The Hub checks at most every 5 minutes, when someone opens their Radar or a job
  posts alerts. `POST /api/ingest/radar/escalate`, with the Hub's service credential, runs the check
  at once. It returns `created` and `reopened` (counts of escalated copies), `alerts` (how many radar
  alerts have escalation steps), and `skipped`: each person passed over because they cannot see the
  alert's data, with the step. A named person without a Cockpit account is not listed.

For example, an alert is set to **One Person Closes It for Everyone**, with one escalation step:
after 24 hours, to ISC · Buyer Lead. The job sends line 10 to the buyer, Jane, at 06:00 on Monday, and
to her backup, Sam, at 06:00 on Tuesday.

| When | Jane sees | Sam sees | Lee, the buyer lead, sees |
|---|---|---|---|
| Monday 06:00 | Her copy, `New` | Nothing | Nothing |
| Tuesday 06:00 | Her copy, open | His copy, `New` | Nothing |
| Tuesday, first check after 06:00 | Her copy, with *Escalated to Lee Park (H2).* | His copy | A copy of Jane's, with *Escalated to you: open with Jane Doe (H1) since ...* |
| Lee acknowledges his copy | *Resolved by Lee Park ...* | *Resolved by Lee Park ...* | His copy, `Acknowledged` |

Lee's acknowledgement closes the chain (Jane's copy and his) and, because of the setting, Sam's copy
too. With **Each Person Closes Their Own**, Sam's copy is not in the chain, so it stays open until Sam
resolves it.

---

## 5 · Optional: The `CockpitRadar` Class

Use a class only when the alert is one condition on one table or view, with one alert per row. You
declare the dataset, table, columns and filter, and write one method, `semantics(row)`, which returns
the same alert dict that §2 describes. The lane composes and runs the query, counts the source on an
empty run, and posts. Everything in §1 to §4 still applies: the class restates nothing that the
registry entry holds, and refuses at import a class that does:

```
RadarMisdeclared: past_due_dpas_rated_po_line: KEY_FIELDS is set on the radar alert's registry
entry (Workbench, Radar Alerts), not in code. Remove it from the class
```

The class lives in your project library, so it is reviewed and versioned with your code. The scenario
step then calls the lane's detector (*The Schedule*, below).

> You do not write an HTTP (Hypertext Transfer Protocol) call, a payload, SQL, or an index tuple.
> `RadarLane` connects your capability to the Hub.

### Write the Detection

The worked example in this section is a past-due purchase order line rated under DPAS (the Defense
Priorities and Allocations System). DPAS is the United States program that gives priority to
contracts for defense and space programs.

Create one folder per radar alert, beside the reports:

```
mr_lib/
    reports/
        __init__.py
        open_po_report/__init__.py
    radar/
        __init__.py                    the set and the lane
        past_due_dpas_rated_po_line/__init__.py   THIS FILE
```

This is the complete detection file. Paste it, then change the names, columns and wording to your
own alert. *The Detection Query* and *What a Finding Means*, below, explain the query and `semantics()`.

```python
"""Past-due DPAS-rated purchase order lines: one radar alert per late line."""

from datetime import timezone

from commons.adapters.dss import resolved, variable
from commons.radar import CockpitRadar, Column, Param


class PastDueDpasRatedPOLine(CockpitRadar):
    """Open purchase-order lines whose delivery date has passed."""

    SUBAGENT_ID = "sa_b5_fulfillment_buyer"
    RECORD_TYPE = "past_due_dpas_rated_po_line"

    DATASET = "consumption_table_fulfillment_buyer"
    TABLE = resolved(DATASET)
    BASE_PREDICATE = ("REMAINING_QTY_BUOM > 0 "
                      "AND UPPER(TRIM(DPAS_PRIORITY)) IN ('DO', 'DX')")
    AS_OF_COLUMN = "LOADED_AT"
    SOURCE_SYSTEMS = ["VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER"]

    COLUMNS = [
        Column("PURCHASE_ORDER", "dimension", "category"),
        Column("PO_SCHEDULE_LINE", "dimension", "category"),
        Column("MATERIAL_NUM_DISPLAY", "dimension", "category"),
        Column("VENDOR_NAME", "dimension", "category"),
        Column("DELIVERY_DATE", "dimension", "time"),
        Column("REMAINING_QTY_BUOM", "measure"),
        Column("DPAS_PRIORITY", "dimension", "category"),
        Column("PURCHASING_GROUP_ID", "dimension", "category"),
        Column("LOADED_AT", "dimension", "time"),
    ]

    PARAMS = [
        Param("due_before", "date", "DELIVERY_DATE", "<"),
        Param("min_remaining_qty", "number", "REMAINING_QTY_BUOM", ">="),
        Param("purchase_order", "string", "PURCHASE_ORDER", "="),
    ]

    def params(self, now):
        return {"due_before": now.astimezone(timezone.utc).date(),
                "min_remaining_qty": float(variable("COCKPIT_B5_MIN_REMAINING_QTY") or 0)}

    def semantics(self, row):
        po = str(row["PURCHASE_ORDER"])
        line = str(row["PO_SCHEDULE_LINE"])
        qty = float(row["REMAINING_QTY_BUOM"])
        due = self.timestamp(row, "DELIVERY_DATE", context=po, what="this finding's delivery date")
        as_of = self.as_of(row, context=po)
        late = (as_of.date() - due.date()).days

        return {
            "user_id": row["PURCHASING_GROUP_ID"],
            "as_of": as_of,
            "title": f"PO {po} line {line} is {late} days late — {qty:g} of "
                     f"{row['MATERIAL_NUM_DISPLAY']} from {row['VENDOR_NAME']}",
            "entity_ref": {
                "purchase_order": po,
                "po_schedule_line": line,
                "material": row["MATERIAL_NUM_DISPLAY"],
                "vendor_name": row["VENDOR_NAME"],
                "delivery_date": due.date().isoformat(),
                "remaining_qty": f"{qty:g}",
            },
            "priority": self._priority(late, row["DPAS_PRIORITY"]),
            "value_amount": qty,
            "value_unit": "BUOM",
            "value_hint_label": "Remaining",
            "value_display": f"{qty:g} BUOM remaining",
        }

    @staticmethod
    def _priority(late, dpas):
        """1 is the most urgent: DX before DO, and more than 7 days late before less."""
        band = 1 if str(dpas).strip().upper() == "DX" else 3
        return band if late > 7 else band + 1
```

Given this row from the view, loaded at 06:00 on 27 November 2026:

| `PURCHASE_ORDER` | `PO_SCHEDULE_LINE` | `MATERIAL_NUM_DISPLAY` | `VENDOR_NAME` | `DELIVERY_DATE` | `REMAINING_QTY_BUOM` | `DPAS_PRIORITY` | `PURCHASING_GROUP_ID` | `LOADED_AT` |
|---|---|---|---|---|---|---|---|---|
| 4500071388 | 10 | MAT-1001 | ACME CORP | 2026-11-16 | 240 | DX | H123456 | 2026-11-27 06:00:00 |

the lane posts this record. You never build it by hand; it is shown so that you know what the Hub
receives:

```json
{
  "dedupe_key": "4500071388|10",
  "user_id": "H123456",
  "record_type": "past_due_dpas_rated_po_line",
  "title": "PO 4500071388 line 10 is 11 days late — 240 of MAT-1001 from ACME CORP",
  "as_of": "2026-11-27T06:00:00",
  "subagent_id": "sa_b5_fulfillment_buyer",
  "entity_ref": {
    "purchase_order": "4500071388",
    "po_schedule_line": "10",
    "material": "MAT-1001",
    "vendor_name": "ACME CORP",
    "delivery_date": "2026-11-16",
    "remaining_qty": "240"
  },
  "value_amount": 240.0,
  "value_unit": "BUOM",
  "value_hint_label": "Remaining",
  "value_display": "240 BUOM remaining",
  "priority": 1,
  "source_systems": ["VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER"],
  "scope_tags": []
}
```

The batch around it carries `"complete_for": ["past_due_dpas_rated_po_line"]` and
`"allow_empty": false`, because the alert is an ongoing situation (§3).

| Attribute | What it is | If it is wrong |
|---|---|---|
| `SUBAGENT_ID` | Your capability's id, exactly as the registry spells it, in snake_case. | `RadarMisdeclared: ... must be snake_case` at import. `RadarLane(...)` refuses a class whose `SUBAGENT_ID` is not the lane's own id (§7). |
| `RECORD_TYPE` | The radar alert's ID from the registry. Snake_case. | `RadarMisdeclared: ... must be snake_case` at import. An ID that the registry does not hold, or that your capability does not own, stops the run with the Hub's reason (§7). |
| `SOURCE_SYSTEMS` | The system that the finding is about: the table it was read from. Not your capability, which is already sent as `subagent_id`. | A user who asks where the finding came from receives the wrong answer. |
| `SCOPE_TAGS` (optional) | Scope tags written on every alert. A person sees the alert only if they hold all of them, and an escalated copy goes only to people who do. | A tag that nobody holds hides every alert. `RadarLane.post` sends no scope tags. |

*The Detection Query*, below, covers `DATASET`, `TABLE`, `BASE_PREDICATE`, `AS_OF_COLUMN`, `COLUMNS` and `PARAMS`.

The rest of this section explains the registry entry's fields that your query and your
`semantics()` must agree with.

### The Detection Query, and the Line That Matters Most

A detection is not a report, and you declare it on your own class. It is never published and never
reaches `commons.reports.catalog()`. No model or caller can name a param on it. For that reason, it
can select columns that a report must not select, such as the owner and the load timestamp.

These lines are an excerpt from the detection file in *Write the Detection*:

```python
    DATASET = "consumption_table_fulfillment_buyer"
    TABLE = resolved(DATASET)
    BASE_PREDICATE = ("REMAINING_QTY_BUOM > 0 "
                      "AND UPPER(TRIM(DPAS_PRIORITY)) IN ('DO', 'DX')")
    AS_OF_COLUMN = "LOADED_AT"

    PARAMS = [
        Param("due_before", "date", "DELIVERY_DATE", "<"),
        Param("min_remaining_qty", "number", "REMAINING_QTY_BUOM", ">="),
        Param("purchase_order", "string", "PURCHASE_ORDER", "="),
    ]

    def params(self, now):
        return {"due_before": now.astimezone(timezone.utc).date(),
                "min_remaining_qty": float(variable("COCKPIT_B5_MIN_REMAINING_QTY") or 0)}
```

> There is no index tuple. A detection job written against the raw API (application programming
> interface) needs a line such as `(PURCHASE_ORDER, PO_SCHEDULE_LINE, ...) = range(9)`. That line
> restates the column list by position, and nothing checks that the two match. A column inserted in
> the middle shifts every read, and no error is reported. For example, `title` then quotes the vendor
> as the material, and no exception is raised. `CockpitRadar.index()` is built from `COLUMNS`, and
> `semantics()` receives a `Row` that you read by name. The error for a typo lists the declared
> columns, not only the misspelled name.

#### `BASE_PREDICATE` Is the Population, Never the Test for a Finding

This line has the largest effect of any line in this document, and it is the easiest to get wrong.
The obvious value is the condition itself, `DELIVERY_DATE < CURRENT_DATE`, and that value is the
mistake.

When a run produces no findings, `commons.findings.run` must distinguish two situations. From inside
the query, they look identical:

| | What it means | What a `replace_all` batch must do |
|---|---|---|
| A clean day | The source has rows, and none of them matched | Post an empty complete batch and close the queue |
| A broken read | The load did not run, or the query reads nothing | Refuse, and change nothing |

It distinguishes them by running your definition again without the params, with `BASE_PREDICATE`
kept, and counting the rows. `BASE_PREDICATE` is therefore the denominator. These are the two
statements the lane sends for the worked example:

```sql
-- the findings
SELECT ... FROM <view>
 WHERE REMAINING_QTY_BUOM > 0 AND UPPER(TRIM(DPAS_PRIORITY)) IN ('DO', 'DX')
   AND DELIVERY_DATE < ? AND REMAINING_QTY_BUOM >= ? LIMIT 50000

-- the second question, asked only when the first returned nothing
SELECT COUNT(*), MAX(LOADED_AT) FROM <view>
 WHERE REMAINING_QTY_BUOM > 0 AND UPPER(TRIM(DPAS_PRIORITY)) IN ('DO', 'DX')
```

If you put the past-due test in `BASE_PREDICATE`, the denominator becomes "lines already past due".
The first clean day then counts zero, and the run raises an error as if the view had stopped
loading. If you put the test in a param, as above, a clean day counts every DPAS-rated line with
quantity outstanding. None of those lines match, and the run closes the queue correctly.

> The worked example's predicate has two clauses, and the second clause keeps the queue to a
> workable size. Against the live view, lines that are past due with quantity outstanding total
> 163,192, across 852 buyers. That is 192 per buyer, which no buyer can work through. Narrowed to
> the DX and DO ratings, the total is 6,193 across 395 buyers, about 16 each. The DPAS rating is the
> business's own statement of which shortfalls are claimed under a defence allocation. It is
> therefore the correct field for that filter. A quantity threshold would mean that the declaration
> invents its own definition of "important".

> The rule: `BASE_PREDICATE` makes a row a candidate, and a param makes a candidate a finding. If the
> row must still be counted on a day when nothing is wrong, it belongs in `BASE_PREDICATE`.
>
> No check can enforce this rule. Whether a predicate defines a population or a test is a fact about
> the business, not about the SQL. For that reason, the rule is in `CockpitRadar`'s own docstring,
> which a developer has open while writing a declaration.

#### Other Fields That Are Often Set Incorrectly

| | |
|---|---|
| `TABLE` is resolved from `DATASET`, never written | `resolved(DATASET)` requests the dataset's `quotedResolvedTableName` from DSS. The name is fully qualified, correctly quoted, and specific to each node. Suppose that you write the database and schema as a literal. A bundle promoted from the design node then queries a table that does not exist there. Snowflake returns `does not exist or not authorized` for both a missing object and an object without a grant. The message therefore does not identify which case applies. `qualified()` wrote the literal and is superseded. |
| `AS_OF_COLUMN` must be in `COLUMNS` | `semantics()` reads the value from the row, so it cannot read a column that is not selected. The class refuses the declaration at import. |
| There is no `SCOPE_BINDINGS` | A scheduled job is not a user, so there is no user to filter by. `CockpitRadar` refuses a subclass that declares one. The definition that it builds always contains `scope_bindings: []`, typed. Ownership is not scoping. Each record carries its owner as `user_id`, read from the row. |
| `params()` takes `now`, and it is the run's only clock | The lane reads the clock once, and passes the same value here and to the batch's `generated_at`. A date cut-off belongs here. A record's `as_of` does not. `generated_at` describes the run, and `as_of` describes the data. |

#### Declaring `PARAMS` That You Never Pass

A scheduled run never supplies `purchase_order` above. It is declared so that a drill-in can narrow
the same definition to one PO. The declaration is the purpose. A capability can append its own
predicate at the call site, even one bound line. The count that a block (one element of a displayed
answer) states and the rows that a query returns can then differ. Either every predicate in your
project comes from one emitter, or none does.

### What a Finding Means: The One Method

`CockpitRadar` requires exactly one method from you. Given a row, the method states what the row
means. It is a method and not a mapping table. A mapping can state which column fills which key, but
it cannot write a sentence. `title` and `value_display` are sentences. This is the method from the
detection file in *Write the Detection*:

```python
    def semantics(self, row):
        po = str(row["PURCHASE_ORDER"])
        line = str(row["PO_SCHEDULE_LINE"])
        qty = float(row["REMAINING_QTY_BUOM"])
        due = self.timestamp(row, "DELIVERY_DATE", context=po, what="this finding's delivery date")
        as_of = self.as_of(row, context=po)
        late = (as_of.date() - due.date()).days

        return {
            "user_id": row["PURCHASING_GROUP_ID"],
            "as_of": as_of,
            "title": f"PO {po} line {line} is {late} days late — {qty:g} of "
                     f"{row['MATERIAL_NUM_DISPLAY']} from {row['VENDOR_NAME']}",
            "entity_ref": {
                "purchase_order": po,
                "po_schedule_line": line,
                "material": row["MATERIAL_NUM_DISPLAY"],
                "vendor_name": row["VENDOR_NAME"],
                "delivery_date": due.date().isoformat(),
                "remaining_qty": f"{qty:g}",
            },
            "priority": self._priority(late, row["DPAS_PRIORITY"]),
            "value_amount": qty,
            "value_unit": "BUOM",
            "value_hint_label": "Remaining",
            "value_display": f"{qty:g} BUOM remaining",
        }
```

#### A Second Date From the Row

A detection that compares two dates, such as a promised date and a delivery date, uses
`self.timestamp` instead of a second parser. The worked example reads the delivery date this way:

```python
        due = self.timestamp(row, "DELIVERY_DATE", context=po, what="this finding's delivery date")
```

It uses the same reader and the same rule: it raises an error instead of using a clock. `what` names
the value being read, so the message does not refer to `as_of` for a different column.

### Connect the Lane and Run It

This is the complete lane file, `mr_lib/radar/__init__.py`:

```python
"""The radar lane: everything this capability does to post findings."""

from commons.adapters.dss import post, query, variable
from commons.radar import RadarLane, types

from .past_due_dpas_rated_po_line import PastDueDpasRatedPOLine

TYPES = types(PastDueDpasRatedPOLine)

LANE = RadarLane("sa_b5_fulfillment_buyer", TYPES, config_fn=variable,
                 query_fn=query, post_fn=post)

detect_past_due = LANE.detector("past_due_dpas_rated_po_line")
detect_all = LANE.detect_all
```

`types()` refuses two detections that share an id. A list of classes can detect this, and a dict
literal cannot. Importing the class runs every check the class makes on its own declaration
(`__init_subclass__`), and `RadarLane(...)` then checks that each class's `SUBAGENT_ID` is the lane's.

`RadarLane` holds the transport, and you write nothing for it. The base URL, both credentials, both
headers, and the timeout belong to `commons.hub.HubConnection`. The report lane uses the same object.
The two lanes therefore send byte-identical requests from one implementation, not from two copies.

---

## 6 · Before You Finish

| | Check |
|---|---|
| 1 | Run it by hand. Read the counters. `superseded_by_type` must be `0` on a first run. |
| 2 | Run it twice. The second run must accept the same number and supersede nothing. If it supersedes what the first run posted, your identity values in `entity_ref` are not stable across runs. |
| 3 | Look at a row. The chip must show the entity, not the type name or the capability name. The lane refuses an alert whose `entity_ref` lacks one of the entry's row fields. |
| 4 | Drill in. The drill-in must reach your own capability with your own `entity_ref`. |
| 5 | Dismiss one record, then run again. The record must return as `suppressed`, not `accepted`, and stay off the radar (§3 shows the three runs). |
| 6 | Make one condition clear, by removing a row from the source or by narrowing the threshold. Then run again. That row must change to `Superseded` and leave the radar, and no other row may change. |
| 7 | Check the step log for a whole run. Expect `posted radar records accepted=N rejected=0 ...`. A `SWEEP SKIPPED` line at WARNING means that nothing was superseded. Every finding that stopped holding is then still open. |
| 8 | With a class only (§5): import the module in a notebook in your DSS project (`import mr_lib.radar`). That runs every check the class makes on its own declaration. Outside DSS the import stops at `resolved()`, because there is no dataset to resolve. The checks against the registry entry run on the first run (check 1). |

> **Run these against a real Hub.** You cannot verify checks 2, 5, and 6 by reading the code. All
> three test what a second run does to the records that a first run wrote.

---

## 7 · What Goes Wrong

### At Import: The Class

| Message | Cause |
|---|---|
| `RadarMisdeclared: X: COLUMNS is required` | The same message appears for every other required attribute. |
| `... KEY_FIELDS is set on the radar alert's registry entry (Workbench, Radar Alerts), not in code. Remove it from the class` | The same for `TITLE`, `DISPLAY_FIELDS`, `PUSH_MODE`, `SUPPRESSION_DAYS`, `DISMISS_REASONS` and `ON_OPEN`, including one inherited from a shared base class. |
| `... AS_OF_COLUMN 'INGESTED_AT' is not in COLUMNS. Every alert's as_of is read off the row, so it has to be selected. Declared columns: ...` | Without this check, the failure is a `KeyError` inside `semantics()` on the first scheduled run. |
| `... RECORD_TYPE must be snake_case (^[a-z][a-z0-9_]*$) and is 'Past Due PO Line'` | The same for `SUBAGENT_ID`. |
| `... BASE_PREDICATE must be a non-empty string; declare 1=1 to filter nothing. It is the population, never the test for a finding` | |
| `... COLUMNS has a duplicate name` / `... PARAMS has a duplicate name` | |
| `... every COLUMNS entry must be a Column, got ...` / `... every PARAMS entry must be a Param, got ...` | |
| `ReportMisdeclared: <column>: a dimension needs a kind ...` | Raised by `Column`: a `dimension` column needs `"category"` or `"time"` as its third value. |
| `... a detection does not write SQL. Declare TABLE, BASE_PREDICATE, COLUMNS and PARAMS` | You defined `query`. A report follows the same rule. |
| `... a detection declares no SCOPE_BINDINGS: a scheduled job is not a user and has nobody to narrow by` | Ownership is per alert, as `user_id` from the row. |
| `... semantics(row) is the one method a detection must write` | |
| `... two detections declare this id` | Raised by `types()`. A dict literal cannot detect it. |
| `... declares SUBAGENT_ID 'sa_x' but is registered on a lane for 'sa_y'` | Raised when `RadarLane(...)` is built, which is at import for a lane built at module level as in §5. |

### Before the Request Reaches the Hub

| Message | Cause |
|---|---|
| `requests.exceptions.ConnectionError: ... NameResolutionError ... Failed to resolve '<host>'` (older versions: `Name or service not known`) | The host in `COCKPIT_HUB_BASE_URL` does not exist, usually because the value was retyped with a mistake. Copy the node value exactly, then run *Check the Connection* in §2. |
| `requests.exceptions.ConnectTimeout` | The host exists, but your node cannot open a connection to it. This is a network question for the cockpit platform team, not a code error. |
| `requests.exceptions.SSLError: ... CERTIFICATE_VERIFY_FAILED` | The node does not trust the Hub's internal certificate. Set `COCKPIT_CA_BUNDLE` (*Tech Enablement* §6) or `REQUESTS_CA_BUNDLE`. Never turn verification off. |
| `NotConfigured: COCKPIT_CA_BUNDLE is set to '...', but no such file exists on this node. ...` | Point the variable at the node's certificate bundle, or remove it. |
| `requests.exceptions.ReadTimeout` | The Hub accepted the connection but did not answer within `COCKPIT_HUB_TIMEOUT` (30 seconds). |

### When the Lane Reads the Registry Entry

The lane prefixes each reason with `radar alert '<id>' cannot be posted by '<subagent>':`.

| Reason | Cause |
|---|---|
| `unknown record_type '<id>' for subagent '<subagent>'` | §1 has not been done, or the ID passed to `RadarLane.post` (or a class's `RECORD_TYPE`) is misspelled. |
| `radar alert '<id>' is registered but has no approved version yet` | A cockpit admin has not approved it. |
| `no capability declares radar alert '<id>'. Declare it on the registry entry of subagent '<subagent>' (Radar Alerts) and have that version approved.` | §1, step 4. |
| `radar alert '<id>' is owned by <capability>, not by subagent '<subagent>'` | Another capability owns it. |
| `radar alert '<id>' is switched off` | A cockpit admin switched it off. Its entry shows who and why. |

### At the Batch

| Message | Cause |
|---|---|
| Any reason in the table above, per record | The same gate, checked for every record: the alert must be registered, approved, switched on and owned by the posting capability. |
| `400 complete_for names record_type '...', which is not registered for subagent '...'` | The same gate, for the whole batch and before anything is written. A sweep cannot be partially complete. |
| `400 complete_for names record_type '...', which is declared push_mode 'delta', not 'replace_all'` | A `delta` type must not close any record. Its declaration states that a batch covers only the records it contains. |
| `400 complete_for was set but no record was accepted. Refusing to sweep: a run that failed before it produced records is indistinguishable from one that legitimately found none` | The empty-batch guard: the batch had no records, or none that were accepted or suppressed. `findings.run` sets `allow_empty` only after counting the source. |
| `value_amount requires value_unit and value_hint_label` | The `value_*` fields are a group. `commons` refuses this first, and names the record. |
| `entity_ref has no po_schedule_line; the registry entry identifies one alert by [...]` or `entity_ref has an empty po_schedule_line` | Per record. Every identity field must be a key of `entity_ref`, with a value (§2). |
| `dedupe_key '...' does not match '...', built from entity_ref by the registry entry's identity fields [...]` | Per record. Leave `dedupe_key` out; the Hub builds it (§2). |
| `warnings`: `radar alert '...' is an Ongoing Situation, but this batch does not name it in complete_for, so no open alert of it was closed` | Not a refusal. The batch was stored, but nothing was closed. Send every open alert with `complete_for`. `RadarLane` always does, and logs the warning when the Hub returns one. |
| `value_unit is 33 characters; the most it can be is 32` | Per record. The field is longer than the Hub stores (limits in §2). `commons` refuses this first. |
| `400 radar alert '...' has Rank Within Alert Type turned on, so a batch must hold every open alert of the type and name it in complete_for` | A ranked type's batch must be complete. `RadarLane` always sends `complete_for` for an ongoing situation. |
| `400 user <id> has rank 1 more than once ...` or `400 user <id> has 4 record(s) ... but no rank 3` or `400 record '...' ... has rank None` | The ranking is not 1 to X for that person. Nothing was written. |
| `rank is set, but radar alert '...' does not have Rank Within Alert Type turned on` | Per record. Remove `rank`, or turn the setting on. |
| `unknown user_id 'nobody'` | The Hub checks `INGEST__KNOWN_USERS` when it is set. Your `user_id` column does not contain the identifier that AI Cockpit uses to sign users in. |
| A 401 whose body is HTML | DSS refused it. `COCKPIT_DSS_API_KEY` is wrong or unset, and the request never reached FastAPI. |
| A 401 whose body is JSON | The Hub refused it. `COCKPIT_HUB_INGEST_CREDENTIAL` does not match. |

### In Your Own Code, Before Anything Is Posted

| Message | Cause |
|---|---|
| `dedupe_key for '...' must be composed from exactly its declared key_fields [...]; missing [...]` | `entity_ref` (or `key_values`) does not carry every identity field. |
| `... ; not declared ['material']` | Your `key_values` names a field that is not one of the entry's identity fields. Remove it from `key_values`; it can stay in `entity_ref`. |
| `key_values gives po_schedule_line='10' and entity_ref gives '20'. Send it once, in entity_ref.` | The two disagree. Drop `key_values`. |
| `the semantics callback returned ['buyer'], which the ingest contract does not carry` | Put it in `entity_ref`. |
| `<record_type>: the semantics callback must return user_id; got None` | The row has no owner. `user_id` is read from the source row, and a radar row is upserted on `(user_id, record_type, dedupe_key)`. A finding with no owner therefore has no queue to appear in. `findings.run` builds every record before it posts any. One unowned row among thousands raises an error, and nothing in the batch is posted. Fix this in `BASE_PREDICATE`, not in `semantics()`. A row that cannot produce an addressable finding is not in the population. Exclude all three ways that a VARCHAR owner column can hold no owner: `AND NULLIF(TRIM(<owner column>), '') IS NOT NULL`. `build_record` catches `NULL` and `''`, but accepts `'   '` as a real user id. That finding then goes to a queue that nobody reads. |
| `as_of must be a datetime and is '2026-09-12'. Use commons.findings.as_of` | Do not pass a string through unchanged. |
| `<record_type>: value_unit is 33 characters (...); the most the Hub stores is 32` | Shorten the field to its limit (§2), and put longer wording in `title`. |
| `<record_type>: Rank Within Alert Type is on, so the semantics callback must return rank` (or `... returned rank, but Rank Within Alert Type is off`) | `rank` must match the registry entry's setting. |
| `<record_type>: user <id> has 4 alert(s), so their ranks must be 1 to 4, each used once; ... Nothing was posted.` | The lane checks each person's ranks before posting. |
| `<context>: LOADED_AT is None; a record's as_of comes from the source row and there is nothing here to read` | The row has no timestamp. The reader raises an error instead of using a clock. |
| `<context>: DELIVERY_DATE is None; this finding's delivery date comes from the source row and there is nothing here to read` | The same reader, through `self.timestamp(row, "DELIVERY_DATE", what=...)`. Because of `what`, the message does not describe this column as "a record's as_of". |
| `past_due_dpas_rated_po_line: the radar row would render with NO ENTITY NAME. The registry entry names the row by [...] and this alert's entity_ref carries [...]` | A row field of the entry that the alert does not contain. The lane refuses it before the batch is posted. The Hub would accept it and log a warning. |
| `NotConfigured: <dataset> could not be resolved on this node. Either the dataset does not exist here -- a bundle promoted without it -- or the running identity cannot read it. DSS said: ...` | `resolved()` runs at import, so this error stops the module from loading, instead of failing the first query. |
| `NotConfigured: <dataset> cannot be resolved: this process has no dataiku, ...` | The module was imported outside DSS. Import it in a notebook in your DSS project (§6, check 8). |
| `NotConfigured: <dataset> resolved, but DSS returned no quotedResolvedTableName for it` | The dataset is on a connection that is not a database. A report or a detection cannot be built from it. The message lists the keys that DSS returned. |
| `RadarMisdeclared: <id>: this lane declares no such detection. It declares: ...` | `detector()` or `detect()` named a record type that is not in the lane's `types()`. |
| `NotConfigured: this lane was built with no query_fn, so it cannot run a declared detection` | The lane was built for `RadarLane.post` only. Pass `query_fn=query` to run a class. |
| `detection read N rows and hit the M-row ceiling, so this is a TRUNCATED read` | `COCKPIT_DETECT_MAX_ROWS` stopped the read early. The result is the first part of the population, not the whole population. Under `replace_all`, this is the most damaging failure. The short batch still states that it is complete, and the sweep closes every finding beyond the ceiling. Those findings return on the next run, so the queue alternates between two states. The lane refuses the batch. Raise `COCKPIT_DETECT_MAX_ROWS` above the real population, or narrow `BASE_PREDICATE` if the population itself is wrong. A `delta` batch states nothing about records that it does not contain. For that mode, the lane logs a warning and posts the batch. |
| `the source <table> has no open rows at all, so detection cannot tell a clean day from a broken query` | Either the view did not load, or your `BASE_PREDICATE` defines the finding instead of the population. See §5. |

### Step-Run-Log Entries That Are Not From Your Code

A DSS step-run-log starts with DSS's own logging. Some of it looks like an error and is unrelated to
your code. This entry is the one to recognize:

```
[WARN] [dku.processes.cgroups] ... applying rules: [{"secret":false,"key":"memory.max","value":"80gb"}
       to cgroup /sys/fs/cgroup/DSS/workloads
java.io.IOException: Invalid argument
    at ... CGroupHelper.applyRulesToUsedCGroups(CGroupHelper.java:190)
    at ... WrapperIsolatedProcess.start(WrapperIsolatedProcess.java:151)
```

This entry shows DSS failing to apply a memory limit before your process starts.
`WrapperIsolatedProcess.start` is the frame that DSS was preparing, so the Java stack ends where the
Python process begins. DSS logs it at `WARN` and continues without the limit. The control group
(cgroup) v2 setting `memory.max` takes a decimal byte count or the literal `max`. `80gb` has a suffix
that the kernel cannot parse, so the kernel returns `EINVAL`. This is an instance resource-control
setting for the node administrator. Nothing in a capability, a code environment, or a scenario causes
it or can fix it.

To distinguish it from a real failure, check whether the stack is Java or Python. Every error that
this guide covers raises a Python `Traceback` with `commons/` or `mr_lib/` frames. A Java stack is a
DSS platform message about DSS itself.

### Failures That Produce No Message

Each of these failures returns 200, so no error appears.

| Symptom | Cause |
|---|---|
| The radar empties overnight. | An ongoing situation on a query that does not read the whole population: a watermark, a narrowed threshold, or a ceiling that was reached. |
| The queue fills with near-duplicates. | An identity field that changes while the finding does not: a quantity, a date, an age band. |
| Rows display with no name. | A row field of the entry (or an identity field, when it has no row fields) is a key that `entity_ref` does not contain. The lane refuses this before posting, so this path does not produce it. It stays on the list because the Hub still accepts such a batch from any other producer. There, the only signal is one WARNING line per type per batch. |
| A dismissal returns the next morning. | The entry's days set to 0, or the row is being `Superseded` and reset instead of staying dismissed. |
| Everything is priority 1. | An input that cannot be parsed falls through to the default band. |
| The queue is sorted backwards. | The Hub sorts by `priority` ascending by default. Decide which end of your scale is urgent, and check the order on a screen. |
| An action succeeds and the alert stays open. | The entry does not offer **Action**, or does not list that action (§4). |

---

## 8 · Known Open Issues

- No check can enforce that `BASE_PREDICATE` defines the population. Whether a predicate is a
  population or a test is a fact about the business, not about the SQL. §5 is the only
  enforcement.
- The Hub's default radar sort is `priority` ascending. Decide which end of your scale is urgent, and
  check the order on a screen before you release.
- `POST /api/ingest/radar-alerts` with `{"subagent_id": "..."}` returns every radar alert that your
  capability owns, as the lane reads them. It requires the ingest credential.

---

# Creating an Action

Guide `creating-an-action.md`, v26. From an idea to a live write · the ordered walkthrough

This walkthrough takes an action from an initial request to a working implementation on the AI Cockpit platform. Each stage ends with a gate: a check you pass before you continue. `executor-developer.md` is the reference for anything summarised here. Read it when you reach §5.

## 0 · Decide whether this is an action

An action is a state change in a system of record, the business system that holds the authoritative data. The platform proposes the action and a human confirms it. Most requests do not meet this definition.

| If it… | Then |
|---|---|
| Answers a question or shows data | It is a subagent, not an action. A subagent is a capability (an agent registered with the platform) that answers questions. It has no write, no confirmation, and no executor (the service that performs a confirmed write). |
| Raises something for attention | It is a detection job. A detection job writes radar records, the items in a user's attention queue. |
| Runs on a schedule with no human in the loop | It is a job. Actions exist because a human confirms them. Without confirmation, the action design adds cost and no benefit. |
| Returns a set of rows a user wants to keep or open elsewhere | It is a report. A report is a stored query that runs when a user opens it, with no write and no confirmation. See `creating-a-report.md`. |
| Writes to a system of record after a person agrees | It is an action. Continue to §1. |

> An action performs exactly one write. A process that performs two writes, or decides after one write whether to perform another, is two actions or a job. The exactly-once guarantee ensures that a retry never writes twice, and it assumes a single write. The confirmation contract, in which a user confirms the exact change before it runs, also assumes a single write.

## 1 · Name it and write the descriptor

Write the descriptor before any code. The descriptor defines the action: its id, its text fields, and its parameters. Every later stage reads it.

The id has the form `act_<org>_<name>`, in lowercase snake_case. You cannot change the id after release. The platform uses it as a routing key, and every claim on an idempotency key records it, so a key reused for another action is refused. An idempotency key identifies one request, so that a retry does not write twice. Name the id after the action, not the project. A project can hold more than one action.

The descriptor has four text fields, and each one has a different reader. The most common mistake is to reuse one string in several fields:

| Field | Audience | Example |
|---|---|---|
| title | The button label | Create transfer |
| confirm_copy | The user who confirms | Transfer {qty} EA of {material} from {source_plant} to {dest_plant}. |
| instructions | The model that decides whether to propose the action | Propose when you are suggesting a transfer of material between plants. |
| result_message | The user, after the action runs | Draft transfer order {ref} created. |

Then add the remaining fields: `params` with its keys, `param_types` for each key, `required_params`, `target_system` (shown on the card as **Runs in** with that system's name, or the SAP logo when it is `SAP`), `reversible` and `reversal_path`, `owner_team`, and `visible_to`.

Each type is `string`, `integer`, `number`, `boolean` or `date`. The type is how the value is **entered**: it decides the input the user gets (a date picker for `date`, a number box for `number`) and what the RBE accepts. Optionally add `send_as` to convert a value just before it is sent. In the Workbench form this is the **Send As** choice on each parameter:

| Entered as | Sent as | Example |
|---|---|---|
| `number` | `{"type": "string", "decimals": 1}` | `2` is sent as `"2.0"` |
| `integer` | `{"type": "string", "pad": 18}` | `123456` is sent as `"000000000000123456"` |
| `integer`, `number`, `boolean` | `{"type": "string"}` | `2` is sent as `"2"` |
| `date` | `{"type": "datetime"}` (the default) | `2026-11-19` is sent as `"2026-11-19T00:00:00"` |
| `date` | `{"type": "date"}` | `2026-11-19` is sent as `"2026-11-19"` |

Without a rule a value is sent as entered, and a date as date and time. A rule that does not fit its entered type, such as `pad` on a `number`, is refused at submit. Confirmation text, the duplicate rule and the user see the entered value; only the system of record sees the converted one.

Optionally add `editable_params`: the parameters the user may change on the proposal before confirming, each one of `params`. In the Workbench action form this is the **Editable** checkbox on each parameter. Without it, every value is read-only: the user confirms exactly what the capability proposed. The Hub refuses an execution that changed a value not listed as editable. The form's **Preview** section shows the proposal, with sample values and inputs for the editable parameters, and the form a capability shows when values are missing.

Optionally add `duplicate_check`, which catches the same business transaction run twice, for example two STOs for the same material and plants. It names the parameters that make two executions the same, a window in hours (default 24) and what to do on a match:

```
"duplicate_check": { "fields": ["Material", "SupplPlant", "DestPlant", "Quantity"], "window_hours": 24, "on_match": "confirm" }
```

On a match with an execution that succeeded inside the window, `confirm` (the default) shows the user the earlier reference and a **Run Again** button, which creates another document; `reject` refuses with the earlier reference. Every field must be one of `params`. The Hub checks this before dispatch, across all users, and counts Test Runs. How it works with the card's retry key: Tech Enablement §6l. In the Workbench action form, add it with **View JSON**.

> `visible_to` controls who can run the action. It is a list of `{function, role, tags?}` scopes. A user who matches no scope is denied, so an empty list denies everyone. `"*"` as the function (**All Functions**) or the role (**All Roles**) matches any. Use an empty list for an action that is declared but not yet authorized. If the list is too permissive, only the enterprise resource planning (ERP) system protects the write. Who Can Use It alone decides; the function the entry happens to be filed under does not matter. A user can run the action only if their function has an RBE: today only `ISC` does.

Set `reversible` to `true` only when the write can be undone.

> **Gate 1.** Give the descriptor to a reviewer who does not know your capability. The reviewer must be able to say what the action does, who can run it, and what happens on failure. If `instructions` only make sense inside your subagent's context, do not share the action with other subagents. Make this decision now.

> **An SAP action skips steps 2 to 5.** If the write is an SAP OData call the confirming user's own SAP access can make, set **How It Runs** to **SAP OData** in the Executor section and fill in the service path, entity set, fixed values, the fields filled with the user's ID, and the reference and message fields (Executor Developer Package §1b). Save, then use **Test Run** on the entry to send one real request to SAP as yourself before submitting it. `dss/sap_actions/` holds entries ready to paste with **View JSON**. Each user must link their SAP account first (user menu → **Integrate SAP Account**). How sign-in, the node's SAP settings and each message fit together: Tech Enablement §6k.

## 2 · Create the project

An action has its own Dataiku project. It is not a door (an endpoint the platform calls) inside a subagent's project. Several subagents can propose the same action, so no single subagent can own it.

- A blank Dataiku DSS (Data Science Studio) project whose project key matches the action name.
- One code webapp with a Python backend, the FastAPI framework, auto-start on, and application programming interface (API) access enabled.
- Its own code environment, with a Postgres driver and no model library.
- An `external-libraries.json` that declares `CAP_COMMONS` (the shared library project) and your own library.

`executor-developer.md` is the full reference for the executor door you build in §3 to §5. The descriptor and the proposal are also covered below.

## 3 · Write the handler

Write one handler function per `action_id` and register it in a map. The handler type-checks its parameters, calls the writer once, and returns a reference.

```
def create_transfer(params, principal):
    material     = str(_require(params, "material"))
    source_plant = str(_require(params, "source_plant"))
    dest_plant   = str(_require(params, "dest_plant"))
    qty          = _whole(_require(params, "qty"))     # refuses "40", refuses True
    ...
    return Outcome(reference=..., reversible=True, message=...)
```

Type-check each parameter and refuse a wrong type. Do not cast. The role-based executor (RBE) runs one instance per business function. It has already coerced the parameters to your declared `param_types`. A value of the wrong type therefore means that an upstream component is broken, and casting it here hides that fault. Refuse a numeric string.

Refuse a boolean where you expect an integer. In Python, `isinstance(True, int)` returns `True`. Without this check, a JavaScript Object Notation (JSON) `true` arrives as a quantity of 1 on a confirmed write.

## 4 · Write the writer

The writer is one module. It is the only code in your project that can read a credential.

- Add an import guard at the top that raises an error unless `EXECUTOR_PROCESS=1`.
- `_credential(subject)` reads the credential from the platform secret store, inside the function. Never pass the credential in as an argument.
- Define three exception types, because each one produces a different result. The types are misconfigured (nothing sent), refused (the target system declined), and indeterminate (the write may have completed).
- Validate the base uniform resource locator (URL) before the call. After the call, a construction error and a connection error look the same.

Read §5 and §6 of the executor package (`executor-developer.md`) before you write the writer. The failure taxonomy in those sections decides whether a retry writes twice, and its rules are not obvious.

> **Gate 2.** The conformance checklist in the executor package passes. Confirm two checks in particular. Importing your writer without the flag raises an error. Sending the same idempotency key twice produces one write, even across a backend restart.

## 5 · The claim table

Create one claim table by hand on a real database. The claim table records each idempotency key, so that a retry does not write twice. The Hub keeps its own claim too (Tech Enablement §6l); yours is still required because it is the only one next to the write (Executor Developer Package §4). Prefix the table name with `cockpit_`. The pilot database is shared with another application. The prefix identifies the owner, so the other application's team does not drop the table.

```
CREATE TABLE IF NOT EXISTS cockpit_<your_project>_idempotency ( … );
```

`commons.idempotency` provides the schema and both stores. Use the in-memory store for tests only. A webapp redeploy erases its claims, so the first replay after a redeploy writes twice.

## 6 · Register it

Your project includes a `manifest-fragment.json`. Its `action` object is added to the RBE registry for your business function.

Your fragment is the authoritative copy. The registry copies from it, and a drift check fails when the two disagree. Edit the fragment first, then copy it to the registry. Never edit the registry first.

To add a second action, add a handler, a row in the map, and an entry in your fragment. A second action needs no change to the Hub (the AI Cockpit backend), no RBE code change, and no new endpoint. If it appears to need one, report the design problem. Do not work around it.

## 7 · Connect the subagent that proposes it

The proposing subagent is in a different project and can belong to a different team. Its owner
declares your action on its registry entry (Workbench → Capabilities → its entry → **Intelligence and
actions**) and submits it for approval. Nothing else is needed on their side:

A `CockpitAgent` needs no code for this. Every request the router sends carries `action_catalog`:
the actions this capability may propose, approved in the action registry AND declared on its
approved registry entry (Workbench → its entry → **Intelligence, Actions and Radar Alerts**). The class binds
`propose_action` to exactly those. An empty `action_catalog` means it proposes nothing. `ACTIONS`
and `ACTION_CATALOG` apply only when a request carries no `action_catalog`, as in local tests.

The model reads one tool, `propose_action`, listing each action's "when to propose it" and each
parameter's type, whether it is required, and whether the user can enter it. It proposes when the
conversation shows an action would help or when the user asks for one. It fills every value it knows;
a required value it does not know is left blank when the user can enter it on the form, and asked for
with `ask_user()` first when the user cannot. `package()` attaches the button text and the
confirmation sentence from the registry, so the model never writes them.

The Hub is the enforcement point, not the agent. It drops any action block outside that list, and it
executes only an action it offered this user, re-checking the offering capability and that no
read-only value changed.

**When the orchestrator builds the card.** Under the orchestrator workflow with `owns_actions` on, the
request's `orchestrator_owns` names `action` and the class does not bind `propose_action`. The model is
shown the same list of actions and told to recommend one in its findings, by its id, with the values
it knows. The orchestrator builds the card from every agent's findings under your capability, and the
Hub checks it as above. Your code and your registry entry do not change.

An action can be proposed in any answer, not only in a radar alert's drill-in. The confirm card tells the user how old the data behind it is. Give it the time your data was taken: add a provenance block, `env.provenance(sources=["<table>"], as_of="<ISO time>")`, to the answer that proposes the action. The card then reads "Based on data from 3h ago". Without one it reads "From an answer given …", which is only when the answer was produced.

An action proposed in a radar alert's drill-in resolves the alert (`Actioned`) when it succeeds. The
Hub refuses an execution against an alert that is already resolved. A radar alert's registry entry lists
the actions that resolve it; the capability that owns the alert must declare them too.

Check that the subagent team has not bypassed it: every proposal must be reconstructible from the
catalog the Hub returns for that capability.

## 8 · Deploy

| Item | Failure if missing |
|---|---|
| API access enabled on the webapp | Every call returns 401 before your code runs. This looks the same as a permissions problem. |
| Service key group grant on your project | A key that is valid on another project is not valid on this one. |
| `EXECUTOR_PROCESS=1` on this code environment only | If you set it anywhere else, the import guard does nothing and reports no error. |
| The claim table exists and `_connect()` connects to it | Until then, the door refuses every request instead of writing without a claim. This is safe, but it is a failure. |
| The write credential is in the secret store | A missing credential reports as a misconfigured executor, not as a refusal. |

> **Gate 3.** Confirm the action end to end and get a `succeeded` result with a real reference. Then restart your backend and send the same request again. The result must show the same reference, no second write, and one row in the claim table. This test proves the exactly-once guarantee. No unit test can prove it.

## 9 · Completion checklist

- Someone outside your team can read the descriptor and say what happens when the action fails.
- The refusal a user sees when they lack authority uses business language, not a status code.
- A misconfigured deployment reports that it is misconfigured. It does not tell the user that the ERP refused.
- `reversal_path` describes a step that a person can perform.
- Your fragment and the registry match, and the drift check passes.
- `commons.conformance.retry_key_problems` returns no problems for your door (Executor Developer Package §8).
- Record which part of Gate 3 you proved. The restart-and-replay check proves that the claim store survives a redeploy on the `succeeded` path. It does not prove the indeterminate branch, which decides whether a retry writes twice. Testing that branch needs a real system of record that times out during a write, and none has yet. Record the branch as untested, and see §5a of the executor package.

Related documents: `executor-developer.md` covers the executor door. `subagent-developer.md` covers the capability that proposes the action. If §0 identified a report, follow `creating-a-report.md` instead.

---

# Blocks

Guide `blocks.md`, v44. Every block a capability can emit · the complete catalogue

This document lists all seventeen block types. A block is one element of an answer that AI Cockpit
displays, such as a paragraph, a table, or a button. Other documents cover single blocks in more
detail. *Suggested questions* and *Email blocks* each cover one block. This document is
the only one that lists all seventeen.

Authority order: the platform's block schema →
`cap_commons/commons/{envelope,blocks}.py` → this document. Where this document and the code
disagree, the code is correct.

---

## 0 · Two ways a block gets made

A capability is an agent registered with AI Cockpit. Its response object is the envelope. A block
reaches an envelope by one of two routes. The route determines how you write the capability.

| | The capability builds it | The model calls a tool |
|---|---|---|
| How | `Envelope.table(...)`, `.action(...)`, `.form(...)` | the agent calls `show_table`, `propose_action`, … |
| Who decides it appears | You, in code | The model, during its loop |
| When to use it | A deterministic door (an endpoint the platform calls). Examples are a drill-in or a form for known missing parameters | A question whose answer you cannot write in advance |
| What can go wrong | Only errors that a test can catch | The model names a result set it never made, a chart its data cannot support, or an action outside its catalog |

A deterministic door uses no model. It reads the record it receives and checks the descriptor's
required parameters. It then emits an action block, or a form for the parameters that are missing.
If you can write the answer in code, write it in code.

Three of the seventeen blocks have no tool: `work_item`, `status`, and `provenance`. A model cannot
emit them. Only the capability's code can build them. A model reaches `form` in one way only: the
`ask_user` tool produces a form that carries a single question and no fields (§5).

---

## 1 · The block types

`type` is the field that identifies the block type. Every block is also validated against
the platform's block schema, and `package()` drops a block that fails validation.

| Block | Required | Optional | `Envelope` builder | Agent tool |
|---|---|---|---|---|
| `text` | `markdown` | (none) | `.text(body)` | `say` |
| `metric` | `label`, `value` | `unit`, `delta`, `target` | `.metric(label, value, result_set_id, unit)` | `show_metric` |
| `table` | `result_set_id` | `columns`, `sort`, `views` | `.table(result_set_id, title, views)` | `show_table` |
| `chart` | `result_set_id`, `view_spec` | `views` | `.chart(result_set_id, chart_type, title, views)` | `show_chart` |
| `work_item` | `record_id` | (none) | `.work_item(record_id)` | none |
| `action` | `action_id` | `params`, `confirm_copy` | `.action(action_id, label, params, confirm_copy)` | `propose_action` |
| `form` | `fields` | `action_id`, `prompt` | `.form(action_id, fields, prompt)` | `ask_user` (a question only, no fields) |
| `status` | `message` | `stage` | `.status_block(stage, message)` | none |
| `provenance` | `as_of` | `sources`, `source`, `reverified_at` | `.provenance(sources, as_of)` | none |
| `suggestions` | `items` | (none) | `.suggestions(items, visible)` | `suggest` |
| `email` | `subject`, `body` | `to` | `.email(subject, body, to)` | `draft_email` |
| `code` | `code` | `language`, `label` | `.code(code, language, label)` | `show_code` (only with `CODE_BLOCKS = True`) |
| `file_change` | `project_key`, `title`, `files` | per file: `before`, `reason` | `.file_change(project_key, title, files)` | `propose_file_changes` (only with a `file_change_reader`) |
| `document` | `format`, `title` | `plan` (from the capability); `file_id`, `file_name`, `media_type`, `size_bytes`, `expires_at` (added by the Hub) | `.document(plan)` | `build_document` |
| `memory_prompt` | `text` (at most 300 characters), `applies_to` (`all` or one `subagent_id`) | `applies_to_name` (added by the Hub) | none | none: only the orchestrator offers one (see below) |
| `trace_timeline` | `trace_id` | everything else the Hub's timeline holds: the question, routing, `steps` (each model and tool call), the answer, the blocks shown and the user's reactions | `.trace_timeline(block)` | `show_trace_timeline` (AgentOps only; see below) |
| `registry_change` | `registry`, `id`, `title`, `content` | `function`, `is_new`, `changes`, `problems`, `may_save`, `why_not`, `note` | `.registry_change(block)` | `propose_registry_change` (Registration Ops only; see below) |

> A capability cannot add a block type. AI Cockpit renders an unknown type as a labelled fallback,
> so the user sees a defect. A new block type is a contract change to the schema, the Hub (the
> AI Cockpit backend), and the front end. It is not a capability change.

---

## 2 · Binding the tools

On a `CockpitAgent` subclass, you do not bind the tools. The class calls `all_tools()` once per turn
from your declared `TOOLS` and `ACTIONS`, and it passes `subagent_id`. This section
describes what the class binds and why. See `agent-class.md` for the declaration.

In a capability written by hand, binding is one call per agent run.

```python
from commons.blocks import all_tools, instructions, package

tools, block_tool_names = all_tools(
    data_tools,
    action_catalog=my_action_catalog,    # optional — omit if you propose nothing
    subagent_id=SUBAGENT_ID,             # always pass it; you know it
    sources=store,                       # optional — a commons.sources.SourceStore, binds result_set_from
    include_say=True,                    # optional — False leaves say() out
)
```

Call `all_tools()` once per run, not once per process. The five core tools store the result-set ids
that the run has declared. A set of tools built at module level would share that state between
concurrent requests. One caller's answer could then appear in another caller's answer.

### Which tools you get

| Tool | Bound when | Why |
|---|---|---|
| `create_result_set` · `show_table` · `show_chart` · `show_metric` | always | The core tools. |
| `say` | `include_say=True` (the default; on `CockpitAgent`, `SAY_TOOL = True`) | Text between visuals. Without it, the model's final reply is the only text, after every other block. |
| `result_set_from` | `sources` is supplied (always, on `CockpitAgent`) | Builds a result set from a stored tool result by filters (§4). |
| `propose_action` | `action_catalog` is supplied | The tool names an action that must exist. The catalog is the list that the name is checked against. |
| `suggest` | always | It names at most your own capability, and refuses a question that still holds a placeholder. |
| `draft_email` | always | It names no item. |
| `ask_user` | always | It names no item. It asks the user one question (§5). |
| `build_document` | always | It names only result sets from the same turn. It builds a downloadable file (§5). |
| `build_report` | the request carries an approved report template for this capability | It fills a registered template; see *Creating a Report*. |
| `show_code` | `code=True` (on `CockpitAgent`, `CODE_BLOCKS = True`) | Off by default. A capability that answers business questions has no use for it, and an unrequested tool gives the model a new way to answer. |
| `propose_file_changes` | `file_changes=<reader>` (on `CockpitAgent`, `file_change_reader` returns one) | Off by default. It proposes writing to a Dataiku project library, which only a developer's assistant should do. |

> An empty `action_catalog` binds no `propose_action`, the same as passing none.

> Pass `subagent_id=`. `suggest` then accepts two shapes: a question aimed back at you, and an
> untargeted question that the platform routes. A capability never receives a list of other
> capabilities, so it can target only itself. See *Suggested questions*.

---

### The instructions your model reads

`instructions(domain_instructions)` returns your domain text with `BLOCK_INSTRUCTIONS` appended:
gather, store rows with `create_result_set`, compose, handle errors, and explain what the data
means and why it matters, not only what it shows. Two flags add guidance that is true only for some loops, so a model is never told about a
tool or a stopping rule its loop does not have:

| Flag | Adds | Pass it when |
|---|---|---|
| `stored_results=True` | How to use `result_set_from` | your loop stores tool results and passes `sources=` to `all_tools()` |
| `stops_when_composed=True` | "The turn ends after a response that only composes the answer" | your loop ends the turn that way |

`CockpitAgent` passes both (the second only while `SAY_TOOL` and `STOP_WHEN_COMPOSED` are on). A
hand-written loop passes neither and gets the same guidance as before.

---

## 3 · The loop contract

A block tool can refuse. Every block tool validates its arguments. On a failure, it returns
`{"error": "..."}` instead of a block. That return is feedback, not a block. It goes back to the
model as the tool result. The model reads it and calls the tool again with corrected arguments. It must never reach the plan (the list of blocks that the agent builds during its loop).

```python
output = BY_NAME[name].invoke(tool_call["args"])
if name in block_tool_names and "error" not in output:
    plan.append(output)
    seen = ack(output)        # what the model reads back: a short acknowledgement
else:
    seen = output             # a refusal, or a data tool's result
```

Send the model `ack(output)` for a block that joined the plan, not the block. A result set's
acknowledgement gives its id, row count and columns; any other block's is `{"ok": true, "block":
...}`. The full block would put every row back into the conversation, and every later model call
would read it again.

> Invoke the tool with the arguments, not with the whole `ToolCall`. `.invoke(tool_call)` returns a
> `ToolMessage` instead of a dict. Over a `ToolMessage`, the guard above never runs and reports no
> error. `"error" not in some_tool_message` is `True` for any content. This happens because
> iterating a pydantic model yields field pairs, not keys. Every refusal is then appended to the
> plan.
>
> `ToolMessage.status` does not solve this. Its value is `"error"` only when the arguments schema
> refused the call, for example a JSON (JavaScript Object Notation) string where a list belongs. When
> the tool body refuses, the status is `status="success"` and the content holds an error. LangChain
> treats the function as having returned normally. A loop that must invoke with the `ToolCall` has to
> parse the content and test for the `"error"` key.

> Pass every argument after `data_tools` by keyword. A value passed by position lands in the wrong
> parameter, and nothing raises an error.

---

## 4 · Result sets

`create_result_set` is not a block. It stores data that the agent has decided to display, under an
id that the block tools reference. It is in the plan. `package()` registers every result set before
any block, because blocks refer to result sets by id.

```python
create_result_set(result_set_id="shortfalls", columns=[...], rows=[...])
show_table(result_set_id="shortfalls", title="Open shortfalls")
show_metric(label="Lines short", value=412, result_set_id="shortfalls")
```

Each column is `{"name", "role", "kind", "unit"}`. `unit` is optional: set it only on a column
whose values carry one. `USD` shows as `$1,200` and `%` as `92%`; any other unit (`EA`, `days`)
is shown beside the column name. Leave it off counts and identifiers. A unit is at most 16
characters. When no column has a unit, the result set's own `unit` applies to every measure; once
any column has one, the result set's `unit` is ignored.

```python
create_result_set(result_set_id="late", rows=[...],
                  columns=[{"name": "po_number", "role": "dimension", "kind": "category"},
                           {"name": "days_late", "role": "measure"},
                           {"name": "open_value", "role": "measure", "unit": "USD"}])
```

A metric's value must come from the result set that you name. It can be a value in the set or a
count of its rows. `bool` is refused explicitly. In Python, `isinstance(True, int)` is `True`, so
a metric whose value is `true` would reach a renderer as `1`.

### `result_set_from`: rows from a tool result, without retyping them

When the loop stores a data tool's table (see `agent-class.md`, §4), the tool result carries a
`source_id`. `result_set_from` builds a result set from it in code. The model names the rows; it
does not write them out.

```python
result_set_from(result_set_id="late", source_id="t1",
                columns=["po", "line", "days_late"],
                filters=[{"column": "days_late", "op": ">", "value": 0}],
                sort_by="days_late", descending=True)
show_table(result_set_id="late")
```

| Argument | What it does |
|---|---|
| `columns` | Columns to keep, in order. Default: all. |
| `filters` | `{column, op, value}`; `op` is `=`, `!=`, `>`, `>=`, `<`, `<=`, `contains` or `in` |
| `group_by` · `aggregates` | Group, then `{column, fn}` with `fn` one of `count`, `sum`, `mean`, `min`, `max`, `nunique`. An aggregate column is named `<fn>_<column>`. |
| `sort_by` · `descending` | Sort by a column of the result. |
| `limit` | The most rows to keep. Default and maximum: 500. A larger match is cut, and the acknowledgement says `truncated`. |
| `roles` | Corrects a guessed column role: `{"po_number": "category"}`. Numbers are guessed as measures, ISO dates as time, anything else as category, from the whole stored column. |
| `units` | The unit of each column that carries one: `{"open_value": "USD"}`. Same rules as a column's `unit` above. |

The filters are the same closed set `query_attachment` uses: the model picks an operator, and no
expression is evaluated. `=` and `!=` compare numbers on a column that holds numbers, so `6`
matches a stored `6.0`; on any other column they compare text exactly, so case and leading zeros
matter. Attached files are read as text, so `query_attachment` compares text, as before. A bad column, operator or source id returns an error the model can act on.
Use `create_result_set` for values the model worked out itself.

### Charts refuse rather than substitute

`show_chart(result_set_id, chart_type, title, views)` and `Envelope.chart(...)` accept six chart
types. Each needs a result set of a certain shape.

| `chart_type` | Use it for | Needs |
|---|---|---|
| `bar` | Comparing categories | A category dimension and 1 to 6 measures. Two or more measures draw side by side. |
| `stacked_bar` | Categories whose measures add up to a whole | A category dimension and 2 to 6 measures |
| `line` | Change over time | A time dimension and 1 to 6 measures |
| `area` | Change over time where the measures add up to a whole | A time dimension and 1 to 6 measures. The series are stacked. |
| `scatter` | The relationship between two measures | 2 measures. One point per row; a dimension, if present, names the point. |
| `pie` | Shares of a whole | A category dimension, 1 measure and at most 6 rows |

A chart draws every measure in the result set, one series per measure. Create the result set with
only the measures to draw. The exceptions:

- `scatter` plots the first measure across and the second up.
- A `line` with exactly two measures draws the last as the solid line and the other as a dashed
  comparison line, and its tooltip reads "vs plan". Use it for an actual against a plan. For two
  unrelated series, add a third measure or use two charts.
- A hand-built `view_spec` that names `y` draws that one measure.

A type the data cannot support is refused, not mapped. So is a type outside the six: `column` is
refused, and the refusal says to ask for `bar`. If the tool turned one type into another, it would
render something other than what the caller asked for. `package()` shows a refused chart as a table.

### How AI Cockpit shows a table

The agent sends the rows; AI Cockpit decides how they look. A table in an answer:

- **Sorts** when the user clicks a column name: numbers largest first, text A to Z, and a third
  click returns to the order the agent sent. Missing values sort last.
- Offers **Filter Rows** when it has 10 or more rows. It keeps the rows that contain the typed text,
  as stored or as shown (`Sep 3` finds `2026-09-03`).
- Offers **Download CSV** (the visible rows, in their sorted order) at the top of the card, beside
  Pin View. It carries the stored values, not the shown ones: full-length text and plain numbers.
- Shows ISO dates as `Sep 3, 2026`, a missing value as `—`, and a column name the agent left
  unlabelled with spaces for underscores (`days_late` reads `DAYS LATE`).
- Draws the last measure, the one a bar chart plots, as a bar in each row when every value is zero
  or more.
- Draws a text column as tags when it has at most six distinct values, each 14 characters or
  shorter (a plant or status code).
- Keeps the first column in view when a wide table scrolls sideways, so put the row's identifier
  first.

A table pinned to the Dashboard on its own (Pin View) sorts the same way but shows no Filter Rows or
Download CSV. A whole answer pinned to the Dashboard keeps them.

### How AI Cockpit labels a chart

- Axis numbers are shortened (`40M`, `$500K`); hovering a bar or point shows the full value.
- Series in the legend, and axis titles, use the column's label, or its name with spaces for
  underscores.
- A category name wraps onto two lines and is cut with `…` when it still does not fit; hovering it
  shows the full name. When categories are crowded, every other one is labelled.
- ISO dates on the x axis read `Sep 1`, with the year only when the dates span more than one year.

Short category names read best. A chart that mixes measures of very different sizes (a count beside
millions of tokens) leaves the small ones too short to see: show those as a table or as separate
charts.

### The agent declares the views a block offers

A table or chart block opens in one view. The card's switch offers the table, that opening view,
and the views the block lists in `views`. Nothing else is offered: the platform does not add a view
because the data happens to fit one.

```python
show_chart("position", "bar", title="Weeks of cover by site", views=["pie", "metric"])
show_table("late", views=["bar"])
```

| `views` entry | What the user gets |
|---|---|
| `bar`, `stacked_bar`, `line`, `area`, `scatter`, `pie` | That chart, under the rules in the table above |
| `metric` | Summary figures: the total (or the average, for a percentage), the peak and the row count of the last measure |
| `table` | Always offered; listing it changes nothing |

- List a view only when it suits the data and helps the user. A list of purchase orders is a table;
  it does not need a bar view.
- A view the data cannot support is refused: the tool returns an error the model can act on, and
  `Envelope.table` and `Envelope.chart` raise `EnvelopeError`.
- With no `views`, a table offers no switch, and a chart offers the table and itself.
- AI Cockpit checks each view against the data again when it draws the card, and hides one the
  data cannot support.

### Grounding is not enforced today

Do not narrate a figure that is not in a result set. This rule still applies, but nothing in
`cap_commons` checks it.

`finish(strict=True)` and `finish()` behave the same. `strict` has no effect.

No check reports this during development. A figure that you narrate but never store looks the same
to the user as a figure that you stored.

---

## 5 · The blocks your code builds

A model cannot emit `work_item`, `status`, or `provenance`. Your code builds them. A model reaches
`form` only through `ask_user`.

`work_item` renders a stored radar alert (an item in the user's attention queue) inside the answer,
by its `record_id`. It carries nothing else. The Hub already holds the alert, and a second copy in the
envelope would have to be kept in step with it. *Creating a Radar Alert* covers how alerts are
created.

`form` collects parameters that you could not determine from the data. A form carries parameters
only. Never put a credential, or anything that grants authority, in a form. The user can edit every
form field, and a signed claim must not be editable.

`Envelope.needs_input(message, fields)` builds the form that you usually need. It sets the status to
`needs_input`, appends the form, and keeps the session open. The orchestrator is the platform
component that routes each question to one capability. Choosing that capability is called
classification. The orchestrator sets `session_action=kept`, and the Hub routes the next turn
straight back to you without classification. A drill-in uses the same route. `finish()` sets
`awaiting_response_from` from your own `subagent_id`. The capability that asks the question must
receive the answer. If a capability could set this field itself, it could name a different
capability.

A model reaches `needs_input` through the `ask_user(question)` tool, which every capability has.
The shared instructions tell the model to use it only if it has to (`agent-class.md` §7b). The
question is stored in the turn
record as `question`, so the next turn's model sees what it asked.
`package()` turns it into `Envelope.needs_input(question)`: a form with the question as its prompt,
no fields, and no `action_id`. AI Cockpit shows a form with no `action_id` as a question, with
"Reply below to continue." The user types the answer in the normal composer, and the reply comes
straight back to you with the history and any attached files still on the context. A form that
collects parameters for an action carries an `action_id` and its fields, and shows them as inputs.

`status` reports a partial or error state. `stage` is optional. The Hub also sets `title` and `retry` on the
notice it shows for a failed turn (see `debugging-orientation.md`); your code does not set them.

`provenance` is required alongside figures. `as_of` is required. `sources` names where the figures
came from.

### The code block

`code` is a piece of code for the user to copy. It runs nothing and writes nothing. AI Cockpit
shows it in a monospaced box with a **Copy** button, and the button copies exactly the code. The
code keeps its whitespace, apart from trailing blank lines, because indentation is meaning in
Python.

`label` says where the piece goes, in words a person acts on: "Project library:
`python/rebalance_lib/tools.py`" or "Code Agent editor". An answer that builds something is
usually several pieces bound for different places, and an unlabelled piece leaves the user to
work out which is which. The block allows no label. The `show_code` tool requires one.

`language` is optional, lower case: `python`, `json`, `sql`. AI Cockpit shows it beside the label.

`show_code` is bound only when you ask for it: set `CODE_BLOCKS = True` on your `CockpitAgent`
subclass, or pass `code=True` to `all_tools()`. Code blocks are not carried in the conversation
history. A follow-up turn sees what your text said about the code, not the code.

### The file_change block

`file_change` proposes creating or rewriting files in a Dataiku project library (the files the
Library Editor shows). Showing it writes nothing. AI Cockpit lists each file with its lines added
and removed and a before-and-after view, and offers **Apply to Project** and **Dismiss**.

| Field | Meaning |
|---|---|
| `project_key` | The Dataiku project whose library the files are in. |
| `title` | What the change is, in a few words. |
| `files` | One to twenty entries. Each has `path` (inside the library), `after` (the whole file as it should be), `before` (the file when the change was prepared, or null for a new file) and an optional `reason`. |

When the user applies it, the Hub writes every file as that user, so Dataiku decides whether they
may. For each file the Hub compares three versions: `before`, the file in Dataiku now, and `after`.

| The file in Dataiku now | What happens |
|---|---|
| Equals `before` | `after` is written. |
| Has other edits on different lines | Both sets of edits are kept; the result is written. |
| Has other edits on the same lines, or exists when the block says it is new | A conflict. No file in the change is written. The user can ask the agent to read the files again and propose the change on top of them. |

A change that is one `.md` file under `cockpit/plans/` and nothing else is a spec. Its button
reads **Approve for Build**. The Hub then saves the file with three lines set: `Status: approved`,
`Approved by:` the signed-in user and `Approved at:` the time. Only that button sets those lines. In
any other change the Hub keeps a spec's approval lines as they are in the project, whatever the
block carries, so an agent cannot approve a spec or alter an approval. Capability Builder proposes a
spec only as this block, never as text in its answer; when it cannot propose one, it says why and stops.

The Hub keeps what each file held, so the user can **Revert** an applied change. After
**Approve for Build**, **Apply to Project** or **Revert** succeeds, the chat tells your capability
in the user's next message (`subagent-developer.md`, §7, Situation F). Revert refuses if
a file has changed since it was applied. `AGENTIC_HUB` and `CAP_COMMONS` are never written.

Code is changed only on the development node: the node whose `env` variable is `dev` (set once
per node by a DSS administrator, `tech-enablement.md`). Where `env` is `qa`, `prod` or anything
else, or is not set, **Apply to Project** is refused and Capability Builder proposes no change;
reading a project's files still works. Make the change on the development node and deploy it.
Capability Builder reads `env` as itself when it starts a turn, not as the developer, so a developer
needs no access to the `SA_IT_COCKPIT_GUIDES` project. When a proposal or a file read is refused,
Capability Builder says what was refused and why, and asks nothing in its place. A spec is approved
only with **Approve for Build**; it never asks you to type an approval or to save a file yourself.

`propose_file_changes` is bound only when your `CockpitAgent` subclass overrides
`file_change_reader(ctx)` to return a function `read(project_key, path)`. It returns the file's
content, or `None` when the file does not exist, and raises with a message for a file that may not
be read. The tool calls it to fill `before`; it runs as the caller, like every tool. A capability
that calls `all_tools()` itself passes `file_changes=<that function>`. File contents are not carried
in the conversation history.

### A capability's own block tools

A `CockpitAgent` subclass can bind tools whose result is a block of the answer rather than data, by
overriding `block_tools(ctx)` to return them. Each returns `{"block": <type>, ...}` or
`{"error": ...}`, joins the plan in call order like the shared block tools, and must produce a block
type the Hub already knows. When the block carries a `summary` object, the model reads it in the
acknowledgement, so it can write about the block without the whole block in its context.

### The registry_change block

A proposed registry entry, or a new version of one, from Registration Ops. Showing it saves nothing.
The agent calls `POST /api/ingest/registry/check` with the user's registry pass, so the block
already says what the Workbench would say on submit.

| Field | Meaning |
|---|---|
| `registry` | `capability`, `intelligence`, `action`, `radar` or `report`. Orchestrator, platform settings and vocabulary entries cannot be proposed. |
| `id` | The entry's id in that registry (for example `subagent_id`). |
| `title` | What the change is, in a few words. |
| `content` | The whole entry as it would be saved. |
| `is_new` | True when the id has no approved version. |
| `changes` | Each field that differs from the approved version: `field` (a dotted path), `before`, `after`. |
| `problems` | What submitting would refuse, in the Workbench's words. |
| `may_save`, `why_not` | Whether the user may save it (they own the id, it is unowned, or they are a cockpit admin), and why not. |

AI Cockpit shows the changed fields (Approved and Proposed), the full entry, and the submit checks,
with **Submit for Approval**, **Save Draft** and **Dismiss**. Saving goes through the Workbench
endpoints under the user's own session, so the same permission and validation apply. **Submit for
Approval** is disabled while there are problems. Approving stays in the Workbench. All three
buttons are recorded.

### The memory_prompt block

A **Remember This?** card. Only the orchestrator offers one: its routing call notices when the user
states a lasting preference (`orchestrator-developer.md`). A capability does not emit this block;
the orchestrator removes one that a capability sends.

- At most one card per answer, after the answer and before any suggestions.
- The Hub removes every card when Use Memory is off for the user's function, while a developer
  runs the Cockpit as someone else, or when the deployment stores no memory.
- **Remember** stores the text as a confirmed saved preference; **Not Now** stores nothing. Both
  are recorded. The user can edit or delete it later under **My Memory**.

### The trace_timeline block

One answer as a timeline, for AgentOps. The Hub builds the whole block
(`POST /api/ingest/telemetry/timeline`, ingest credential); the capability passes it on unchanged.
It holds the question and how many questions came before it in the conversation, the orchestrator's
routing and candidates, and every agent the question reached, in order (`agents`): an agent that
declined or failed before the next one was tried, the agent whose answer the user saw
(`gave_answer`), and any agent called by another agent (`called_by`). Under each agent are its own
model calls (tokens, time, which tools it chose) and tool calls (arguments, rows returned, data
sources, the SQL of a semantic model query, the error, and how often that query failed in the last 7
days). It also holds the slowest step across all agents, the answer, the blocks the user was shown,
what the user did, and `run_as_by` when the question was asked through Run As (shown as a **Run As** tag). From orchestrator `2026.12.06.2` it holds `memory`: the user's memory group and the lessons and saved preferences routing, each agent and the final reply received (`memory.md`). Each agent built on `CockpitAgent` also has `saw`: the messages its model started with, word for word, with its instructions filled in from the text the Hub stores once per version. The model's own reasoning text is not recorded, so it is not shown. `writes` lists the orchestrator's write calls in order, each with what it decided (`write_answer`, `ask_agent`, `ask_user`, or `fallback` when the answer was built from the agents' findings), its time, tokens, cost and error word for word; it is empty when the agent's answer was shown as given. Their tokens and cost count in the totals.

AI Cockpit shows it as a vertical timeline with a time bar. Agents the orchestrator tried are
lettered in order (3a, 3b); an agent called by another sits inside its caller (3b.1). Arguments and SQL over five lines start
folded, with **Show All**. When the question was a reply, **Show the Conversation** asks the agent
for the whole conversation. **Show What the Agent Saw** under an agent lists, in order, each message
its model received before its first call (System, User or Agent), word for word. Messages over five
lines start folded. Later calls also read the results of its tool calls; those are in the tool steps.
Under **Final Reply**, each write call is a row (**Write Call 1**, **Write Call 2**), and the reply
names who built it: **Written by the orchestrator**, **A question from the orchestrator**, **Built
from the agents' findings because the write step failed** (with the error), **Built from the agents'
findings: no write call was left**, or **The agent's answer, shown as it gave it**.

### The Document Block

`document` is a downloadable file: an Excel workbook, a PowerPoint deck, a CSV file, a PDF, a web
page (HTML) or a Word document. Every capability has
the `build_document` tool. The shared instructions tell the model to call it only when the user asks
for a file, and to keep answering in the chat as usual. A registered report, built with `build_report`,
is the same block; see *Creating a Report*.

The model does not write the file. It sends a plan: a title, an optional kicker and subtitle, and
sections that hold headings, paragraphs, bullets, up to four metrics, a horizontal bar chart, a callout and a
table, in the order written. Tables and charts name result sets from the same turn, so figures are
never retyped. An optional `style` changes the theme (`band` or `light`), font, text size, accent
and band colours, row shading, orientation and page size. The default design follows the brand
guide; the instructions tell the model to treat it as a starting point, not a rule. The tool checks
the plan when it is called and returns any problem for the model to correct. The plan format is
`contract/v1/document-plan.schema.json`; the default design of each format is in
`docs/design-references/document-templates.md`.

| Format | What the Plan Becomes |
|---|---|
| `xlsx` | A Summary sheet for text, metrics and native charts, and one sheet per table with frozen headers and filters. |
| `pptx` | A title slide, then a slide per heading; content that does not fit continues on the next slide. Native charts; tables split across slides, at most 300 rows. |
| `csv` | Exactly one table, as raw values with column labels as the header. A plan with no table or more than one is refused; anything else in the plan is left out of the file. |
| `pdf` | A paged report with the masthead on the first page. At most 2,000 table rows. |
| `html` | One self-contained page with inline styles and charts and no scripts. Always downloaded, never shown inside AI Cockpit. At most 2,000 table rows. |
| `docx` | An editable Word document with the same content as the PDF. At most 2,000 table rows. |

The Hub builds the file when the answer arrives, under the asking user's session, and stores it for
that user only. The answer the browser receives carries the file's id, name and size instead of the
plan, and AI Cockpit shows a card with a **Download** button. The file's contents are kept for 24
hours; after that, a download rebuilds the file from its stored plan and data. Anyone other than
the user it was built for gets "Not found". Every format except CSV states who it was generated for
and when. A file over 20 MB is not built, and the answer says so.

A capability needs nothing for this beyond the current `cap_commons`: no variable, no package. The
Excel, PowerPoint, Word and PDF libraries run in the Hub.

---

## 6 · What `package()` guards

`package()` turns the plan into an envelope. It is the last check between a model's mistakes and the
user.

```python
envelope = package(ctx, SUBAGENT_ID, DISPLAY_NAME, plan,
                   action_catalog=my_action_catalog)
```

If the plan contains an `ask_user` call, `package()` returns a `needs_input` envelope with that one
question and drops every other block. A question beside a table invites the user to answer neither.

Otherwise, it drops a block that:

- names a result set the agent never created
- asks for a chart type the data cannot support
- proposes an action outside its catalog
- points a suggestion at any capability other than this one

Every drop is logged with a `reason=`, for example `unknown_action`, `no_confirm_copy`,
`foreign_target` and `unfilled_placeholder`, so one `grep reason=` finds them.

> A dropped block means the user sees less than you intended to offer. The drop is logged at WARNING,
> never at INFO, because a drop is never routine. If a block never appears in an answer, this
> log line is the only record of it.

---

# Email Blocks

Guide `email-blocks.md`, v9. A draft that the user sends · what it does and does not do

An email block is a draft email inside an answer, and the user sends it from their own mail client. A block is one element of an answer that AI Cockpit displays, such as a paragraph or a table. A capability (an agent registered with AI Cockpit) can include an email block in its answer.

Authority order: `cap_commons/commons/envelope.py` (`Envelope.email`) and
`cap_commons/commons/blocks.py` (`make_email_tool`, `package`) →
the platform's block schema → this document. Where this document and the code disagree, the code
is correct.

---

## 0 · What it is

An email block shows a draft with three fields: To, Subject, and Body. Each field has a copy button.
A link opens the user's own mail client with the fields filled in. The block sends nothing. The user
reads and edits the draft, chooses the recipients, and sends it from Outlook. The mail goes out under
the user's identity and appears in their Sent items.

```json
{"type": "email",
 "to": ["jane.doe@vendor.example"],
 "subject": "PO 4500878100 — line 20 past due",
 "body": "Hi Jane,\n\nLine 20 on PO 4500878100 was due 12 Sep...\n\nThanks,\n"}
```

---

## 1 · Why it is a block and not an action

An action is a write to a business system that the platform performs after the user confirms it. The
executor tier performs the write. It receives a signed assertion (a token that proves the user's
identity) and an idempotency key (a key that prevents a duplicate write).

| | An action | An email block |
|---|---|---|
| Goes through | the executor tier, with a signed assertion and an idempotency key | nothing, because it is part of the answer |
| Because it | changes something | changes nothing |
| Is recorded as | a transaction in the transaction chain, which tracks an action from proposal to execution | not recorded, because nothing happened |
| The user gets | a confirm dialog, then a write | a draft they can ignore |

> An email block carries no authority. Nothing in it is verified, signed, or recorded as having
> happened. It is a suggestion in prose. A capability that must send mail needs an action and a door
> (an endpoint the platform calls). That is a separate design with a separate review. Do not use
> this block to avoid that review.

The copy buttons are intentional. The user's next step happens in Outlook, such as forwarding the
draft, pasting it into a thread, or rewriting it. Outlook has the user's keyboard shortcuts and their
signature. An editor in AI Cockpit would duplicate Outlook and lose the signature.

---

## 2 · The three fields

| Field | Required | Notes |
|---|---|---|
| `subject` | yes | Stripped of surrounding whitespace. A draft with no subject leaves the user to write the subject line. |
| `body` | yes | Not stripped. Plain text, not markdown. |
| `to` | no | A list of strings. Omitted when empty. |

`to` is optional because a capability often has the message content but not the recipient. A buyer
picks the recipient from context that the assistant does not have. Set `to` only when the recipient
is certain. A wrong recipient is worse than none, because the user must notice and correct it.

`to` is a list because a message can have several recipients. If the recipients were joined into one
string, the renderer would have to split it, and a name can contain a comma.

The platform does not validate recipients as addresses. A contact from a warehouse row can be
`jane@x.com`, `Jane Doe <jane@x.com>`, or a distribution list name. Validation would refuse the last
two, which are valid in a mail client. The user sees every recipient before sending, and that review
is the check.

The subject is trimmed and the body is not. Whitespace around a subject is a typo. Whitespace inside
a body is layout, such as a blank line before a signature.

Write the body as plain text. A mail client does not render markdown, so `**bold**` appears as a word
between four asterisks.

---

## 3 · How your agent uses it

No setup is needed. On a `CockpitAgent` subclass, the class binds the tool. In a capability written
by hand, `draft_email` takes no catalog and no argument, so `all_tools()` binds it whatever you pass:

```python
tools, block_tool_names = blocks.all_tools(data_tools)   # draft_email is in there
```

A catalog is the list of items, such as actions, that a tool can name. `propose_action` depends on a
catalog: it is bound when you pass an `action_catalog`. It names an item that the platform must look up. The
catalog is the list that the name is checked against. An email draft names no item. It has no id to
check, no target to disclose, and no state to change, so it needs no catalog. (`suggest` is also bound
unconditionally, for a different reason. The only id it can name is this capability's own.
`subagent_id` is not a catalog. See `docs/suggested-questions.md`.)

`package()` passes the block through without checking it, for the same reason. The envelope builder
still refuses an empty subject or body. The envelope is the response object that a capability
returns.

Add one thing to your own instructions. The tool's description already tells the model that the tool
sends nothing, that `to` is optional, and that the body is plain text. The description cannot say
when your capability should draft an email, so add that:

```
When the answer is that somebody outside the system has to be asked -- a vendor
chased, a planner told, an approval requested -- draft the email with
draft_email() instead of telling the user to write one. Put the identifiers in
the subject so the reply threads. Leave `to` out unless the recipient is in the
data you just read.
```

---

## 4 · Building one by hand

```python
env.email(
    subject=f"PO {po} — line {line} past due",
    body=(f"Hi,\n\n"
          f"Line {line} on PO {po} was due {due:%d %b} and is still open.\n"
          f"Can you confirm a ship date?\n\n"
          f"Thanks,\n"),
    to=[vendor_contact] if vendor_contact else None,
)
```

`Envelope.email` raises `EnvelopeError` on a blank subject, a blank body, or a `to` entry that is not
a non-empty string. It passes everything else through unchanged.

---

## 5 · What the user sees

- **To**, **Subject**, and **Body**, each with its own **Copy** button. Copy uses the older
  `execCommand` method when the clipboard application programming interface (API) is unavailable.
  The clipboard API is unavailable outside a secure context and when the document is not focused.
  Both conditions occur in a webapp hosted in Dataiku DSS (Data Science Studio), inside an iframe.
- **Open in mail client**, a `mailto:` link that appears on every draft.
- A line stating that nothing is sent from AI Cockpit.

The link appears on every draft. How much of the draft the link's uniform resource locator (URL)
carries depends on the draft's length.

| Draft | The link opens | And says |
|---|---|---|
| Short | a message with recipients, subject and body | nothing extra |
| Long | a message with recipients and subject, and no body | *"the draft is too long to carry in the link, so copy the body in"* |

> Past the limit, the link omits the body on purpose. Several mail clients truncate a long `mailto:`
> URL without warning. The user then sees a message that looks complete and is not, and may only
> notice after sending. The link therefore omits the whole body, and the label states this. The body
> is never cut mid-sentence. The user still gets a new message with the recipients and subject filled
> in.

> The limit is an estimate, not a measurement. Reported practical limits are about two thousand
> characters, through the Windows protocol handler and in older clients. The code uses 1800
> characters to stay below that. No one has measured the Outlook build that this organization uses.
> The value is conservative. Below the limit, the cost is one paste. Above it, the cost is a message
> that appears complete and is not.

The body display is capped at 420px and scrolls. A fade at the bottom edge shows that the draft
continues. Copy still copies the full body.

---

## 6 · When not to use it

| Situation | Use instead |
|---|---|
| The system must send the mail | An action and a door. |
| You want to tell the user something | `say()`. Use a draft only for mail that the user will send. |
| You need a decision from the user before you can answer | A question back to the user: the model calls `ask_user()`, or your code calls `Envelope.needs_input`. See `blocks.md` §5. |
| The content is a list of rows | `show_table()`, or `build_document()` if the user wants to download it. A table pasted into a mail body cannot be sorted. |

---

## 7 · Do not depend on the mail being sent

An email block records nothing as having happened. Your capability cannot know whether the user
pressed send. Do not use an email block if your answer depends on the mail being sent. Examples are a
status that should change to "vendor contacted", or a record that should be suppressed.

---

# Suggested Questions

Guide `suggested-questions.md`, v15. What the suggestions block is · how your agent uses it

This document describes the `suggestions` block and how your agent uses it. A block is one element
of an answer that AI Cockpit displays, such as a paragraph or a table. A capability is an agent
registered with AI Cockpit.

Authority order: `cap_commons/commons/envelope.py` (`Envelope.suggestions`) and
`cap_commons/commons/blocks.py` (`make_suggest`, `all_tools`, `package`) →
the platform's block schema → this document. Where this document and the code disagree, the code
is correct.

---

## 0 · What It Is

A suggestions block holds up to three questions that the user could ask next. AI Cockpit shows them
as buttons under the answer. Clicking a button asks that question, so the user does not retype it.

```json
{"type": "suggestions", "items": [
  {"question": "Which of these lines slipped since Friday?",
   "subagent_id": "sa_isc_global_rebalance"},
  {"question": "Can another plant cover the shortage on 4500878100?"}
]}
```

Each item has a question, which is required, and a `subagent_id`, which is optional.

---

## 1 · The Two Shapes

The orchestrator is the platform component that routes each question to one capability. Choosing
that capability is called classification. A radar drill-in is a click on an item in the user's
attention queue, and it skips classification.

| | Self-targeted | Untargeted |
|---|---|---|
| Looks like | `{"question": …, "subagent_id": <your own id>}` | `{"question": …}` |
| The click goes | straight back to you, without classification, in the same way as a radar drill-in | to the orchestrator, which classifies it like a typed question |
| Use it when | the question is one that you answer | the question is not one that you answer |

These are the only two shapes. A capability may not name another capability, because it has no way
to know the other capability's id.

The browser sends only the question text, never a capability id. The Hub records the self-targeted
suggestions in each answer and looks the question up in that record for the session. A match skips
classification and goes to the recorded capability, and the orchestrator checks that the user is
allowed to reach it. Anything else is classified like a typed question. If the same question was
offered more than once, the most recent offer is used. A session keeps its last 12 turns, so a click
on an older suggestion is classified too.

A capability receives the session context that `getting-started.md` lists under "What Arrives":
the question, the session, the caller, the record and the history, and the actions it may propose.
The request contains no list of capabilities. The platform decides which capabilities a user can
see, and it never sends that list to a capability. Any other id you write is therefore a guess. A
guessed id routes the click to an unintended capability. It can also reveal a capability that the
user is not entitled to see.

> The untargeted shape is the intended mechanism for questions that another capability answers. The
> orchestrator decides which capability answers an unfamiliar question. It holds the registry (the
> list of registered capabilities) and runs the classifier. An untargeted suggestion passes the
> question to the orchestrator, which classifies it exactly as it classifies a typed question.

A self-targeted click always reaches a capability that can answer it, because you answer it. An
untargeted click can return `nothing_fit`, which uses one of the user's turns. The user has the same
risk when typing the question.

---

## 2 · The Text Is Yours to Write

You compose the question text. `package()` never compares a suggestion's text to anything, and there
is no list of approved phrasings.

This is the opposite of the rule for `propose_action`. In an action, `title` and `confirm_copy` are
reviewed strings that the model must not paraphrase. A human reads them on a button that triggers a
write. A suggestion has value only when it is worded for the current answer.

> Write the suggestion from the answer you gave. For example, the user sees three late lines on one
> purchase order. Offer a question about those lines that names that purchase order. A generic
> question does not justify a button. Suggest nothing rather than something generic.

### Filling a Placeholder

A question template can hold placeholders, such as a registry question
`Who is the planner for material <material number> at plant <plant>?` that your instructions reuse.
Any agent that offers such a question follows these rules:

1. Replace every placeholder with the actual value. Take it from your own answer first, then from the
   conversation or the record the user opened. The example becomes
   `Who is the planner for material 1001234 at plant 1017?`.
2. Use exactly one value. If there is no value, or several (for example a table of eight materials),
   leave that question out. Do not guess.
3. Never offer a question that still holds a placeholder.

The `suggest` tool and `BLOCK_INSTRUCTIONS` state this rule. The tool refuses a question that still
holds a placeholder, so the model rewrites it, and `package()` drops any that remain, with a
warning `reason=unfilled_placeholder` (`cap_commons/commons/placeholders.py`). A Mesh agent receives
the new instruction and the guard only when it restarts (§4).

---

## 3 · Connecting the Tool

`suggest` is always bound, like `draft_email`. It has no catalog. A catalog is the list of items, such
as actions, that a tool can name.

On a `CockpitAgent` subclass, you pass nothing. The class binds the tools from your declaration and
passes its own `SUBAGENT_ID` to `all_tools()`. The self-targeted shape therefore works without
setup. In a capability written by hand, pass the argument yourself:

```python
tools, block_tool_names = blocks.all_tools(
    data_tools,
    action_catalog=ACTIONS,
    subagent_id=SUBAGENT_ID,        # your own id — nothing else
)
```

`subagent_id` is not a catalog and does not control whether the tool is bound. It enables the
self-targeted shape. If you omit it, the tool is still bound, but every suggestion is untargeted and
every target is refused.

`propose_action` has a catalog because it names items that the platform must look up.
The catalog is the list that the name is checked against. A suggestion names at most this capability,
and you already have that id.

---

## 4 · What Your Instructions Need to Say

In most cases, your instructions need nothing for suggestions. `blocks.instructions()` appends
`BLOCK_INSTRUCTIONS` to every capability's own instructions, and `BLOCK_INSTRUCTIONS` already
includes the default:

> *Last, consider whether your answer opens an obvious next question, and offer it with `suggest()`.
> Write it from what you just said… Give your own `subagent_id` when it is a question you answer,
> and leave it out when it is not; you do not need to know who answers it. Suggest nothing rather
> than something generic.*

Add to your own instructions only the domain judgement that the default cannot include. Describe
what a good next question looks like in your area:

```
A buyer who has just seen a late line usually wants one of two things next:
why it is late, or what covers it. Offer whichever your answer did not already
give them.

Never suggest a question about a different purchase order than the one you
just answered about.
```

Do not restate the mechanics: that the target is optional, that guessing is worse than omitting, or
that only your own id is allowed. A second copy of a rule can become outdated, and the model reads
the tool's copy.

> A Mesh agent receives prompt changes only when it restarts. The Dataiku LLM Mesh is the
> Dataiku service for calling large language models (LLMs). A Mesh agent is a Code Agent, an agent
> defined in Python code, that the platform calls through the LLM Mesh. `blocks.instructions()` runs
> in the agent's own code, and a Code Agent keeps a fixed snapshot of that code. Pasting a new
> `cap_commons` into the Library Editor does not rebuild the snapshot: select **Restart Agent** on the
> capability's page in Workbench → **Capabilities**, or re-save the agent in DSS.

---

## 5 · The Registry's `suggested_questions`

```json
"suggested_questions": [
  "Why is this purchase order short?",
  "Can another plant cover this shortage?"
]
```

These questions do not reach a capability's `suggest` tool. The help agent reads them. The help agent
is the platform component that responds when no capability answered a user's question. It quotes
these questions verbatim. Unlike a capability, it holds the registry and can name any capability that
the user can see.

Write them as standalone questions, not as examples of your agent's phrasing:

- Write a question that a user can click with nothing else on screen. Example: *"Show my open queue
  of purchase requisitions."*
- Do not name a specific entity. The help agent drops any question that contains a token with a
  digit. Clicking *"Give me a summary for PO 3507030498"* asks about a purchase order (PO) that is
  irrelevant to this user. To refer to an entity, write a placeholder (below).
- Do not write a topic. *"Shortages"* is not a question.

### Placeholders

A placeholder stands for an entity whose value comes from the conversation.

| Rule | Example |
|---|---|
| The entity in angle brackets, in lowercase words | `<material number>` |
| The words match the column name your capability returns, with spaces for underscores | `<material number>` for column `material_number` |
| One entity per placeholder; no lists or examples inside the brackets | not `<PO, e.g. 4500…>` |

```json
"suggested_questions": [
  "Who is the planner for material <material number> at plant <plant>?",
  "Why is purchase order <po number> short?",
  "Show my open queue of purchase requisitions"
]
```

Other formats, such as `{material}`, `{{material}}`, `[Material]`, `<Material Number>` or `____`,
are refused when you submit the entry. The capability form shows this rule and an example under
**Suggested Questions**.

The help agent fills each placeholder before it offers the question. It takes the value from the
record the session started from (`entity_ref`), then from the newest of the last three answers that
showed that column. The ID the user typed fills a single remaining placeholder when the user also
wrote its first word (`material` for `<material number>`). If any placeholder has no single value,
the help agent offers the capability's next question instead.

They are also the **golden questions** for the Workbench's Evaluate. Evaluate asks each one, as every
role in `visible_to`, through the real router and checks that it reaches your capability. The router offers the same agents
it offers live, including agents filed under other functions whose Who Can Use It names yours. It also
asks two model-written rewordings of each one (silver) and three questions written from your
`not_for` (negative), which must go anywhere but your capability. Because the router never sees
these questions, a golden miss means your `description` does not cover a question you say you
answer. Changing a suggested question, `not_for` or `visible_to` gives Evaluate a new question set;
changing only the `description` scores it against the same questions.

One evaluation runs per function at a time. **Stop Run** on an unfinished evaluation closes it; the
questions scored before the stop are kept, and no overall score is given. An evaluation that has
not finished after 30 minutes shows as **Not Responding**: it was probably lost to a backend restart
or a question that never returned. It no longer blocks **Run Evaluation**, and Stop Run closes it.

---

## 6 · Building One By Hand

A door is an endpoint that the platform calls. The envelope is the response object that a capability
returns. A door that builds its own envelope, instead of running an agent, calls the builder
directly:

```python
env.suggestions(
    [{"question": "Why is this line late?", "subagent_id": SUBAGENT_ID},
     {"question": "Can another plant cover it?"}],
    visible={SUBAGENT_ID},
)
```

`visible` is the set of ids that this caller may name. For a capability, it contains only
`{its own id}`. It is a parameter, not a default, because passing none skips the check. Skipping is
correct for a caller that has already checked, and wrong for one that has not.

Here a bad target raises an error instead of being dropped. A capability that builds its own
suggestions has its own id, so any other id is a bug and should raise. (`package()` drops a bad
target instead, because the id came from a model, not a developer. The help agent also drops it,
because its answer is the last thing a user sees and must never fail.)

---

## 7 · The Limit of Three

`package()` keeps the first three suggestions and drops the rest.

A registry entry needs at least three `suggested_questions` when it is `on_demand`, and has no upper
limit; the help agent offers one of them per capability. A reader can scan three items without
deciding to read them. More than three turns the block into a menu that the user has to read through.
This adds work for a user who has not yet received a useful answer.

---

## 8 · When Not to Use It

| Situation | Use instead |
|---|---|
| You answered, and there is no natural next step | Nothing. A suggestion that changes the subject appears to avoid the question. |
| You need one more fact before you can answer | A question back to the user: the model calls `ask_user()`, or your code calls `Envelope.needs_input`. See `blocks.md` §5. This returns straight to you without classification, and a suggestion does not. |
| You want to tell the user something | `say()`. A suggestion is a button, not a statement. |
| The user wants to download data | `build_document()`, or `build_report()` for one of your registered reports. |

---

# Reading Attached Files

Guide `attached-files.md`, v5. Reading the files users attach · with or without CockpitAgent

A user can attach a table (a CSV (comma-separated values) file or an Excel workbook) or a text
document (Word, PowerPoint, PDF, Markdown or plain text) to a message. This page explains how your
capability reads it, however your capability is built. A capability is an agent
registered with AI Cockpit.

Authority order: `cap_commons/commons/attachments.py` and `document_text.py` → their checks in `cap_commons/tests/` →
this document. Where this document and the code disagree, the code is correct.

---

## 1 · Which path you are on

| Your capability | What you do | Where |
|---|---|---|
| Subclasses `CockpitAgent` | Nothing in code. Set the code environment and the three project variables. | §2, §6a, then `agent-class.md` §7b |
| Written by hand, imports `CAP_COMMONS` | Add the file tools and one prompt line. | §2, §4 and §6a |
| Does not use `CAP_COMMONS` | Call the Hub yourself over HTTP. | §2, §5 and §6a |

Whichever path, tick **Reads Files Users Attach** on your registry entry (§6a). The router sends a
turn whose point is a file only to a capability that has it ticked.

A capability written by hand already gets `ask_user` from `blocks.all_tools()`, so it can ask the
user a question. It does not get the file tools automatically. A capability that says "I can't read
the attachment content" is on that path and has not added it yet.

---

## 2 · Set up the project

**Code environment.** Add `pandas`, plus `openpyxl` for `.xlsx` files and `xlrd` for `.xls` files.
For documents, add `python-docx` (`.docx`), `python-pptx` (`.pptx`) and `pypdf` (`.pdf`); `.md` and
`.txt` need no package. Only a DSS administrator can add packages. A capability on §5 that parses the file some other way
needs whatever its parser needs instead.

**Project variables.** Three, the same ones a capability that publishes reports or radar alerts
already sets:

| Variable | Value |
|---|---|
| `COCKPIT_HUB_BASE_URL` | The Hub's base URL |
| `COCKPIT_DSS_API_KEY` | A DSS service API key. DSS checks it before the request reaches the Hub. |
| `COCKPIT_HUB_INGEST_CREDENTIAL` | The Hub's ingest credential |

The variables are read once, when the first file is read. A variable set later takes effect after
the agent restarts.

---

## 3 · What arrives

The file itself never arrives. The request carries its **outline**, as `attachments`, on every turn
of the conversation it was attached in:

```json
"attachments": [
  {
    "attachment_id": "att_5f2c…",
    "filename": "2027 Customer Demand-Forecast Sums.csv",
    "media_type": "text/csv",
    "size_bytes": 48211,
    "sheets": [ { "name": "", "columns": ["part", "plant", "qty_2027"], "row_count": 412,
                  "profile": [ { "column": "qty_2027", "kind": "number", "blank": 0, "distinct": 97,
                                 "min": 0, "max": 1200, "sum": 41870 } ] } ]
  }
]
```

A document has no sheets. Its outline carries `document` instead:

```json
{
  "attachment_id": "att_9a1e…",
  "filename": "Supplier Terms.pdf",
  "media_type": "application/pdf",
  "size_bytes": 210433,
  "sheets": [],
  "document": {
    "unit": "page", "word_count": 4310, "pictures": 3, "sections_total": 12,
    "sections": [ { "index": 1, "title": "Page 1", "words": 380 } ]
  }
}
```

| Field | Meaning |
|---|---|
| `attachment_id` | What you fetch the content with, together with the request's `session_id`. |
| `sheets` | One entry per sheet. A CSV has one, with an empty name. `columns` is the header row; a blank header is named `column_<n>`. `row_count` counts the non-blank rows below it. Empty for a document. |
| `profile` | Per column, computed by the Hub over every row when the file is attached: `kind` (`number`, `date` or `text`), `blank` and `distinct` counts, then `min`, `max` and `sum` for numbers, `earliest` and `latest` for dates, or the 5 `most_common` values for text. |
| `document` | Only for a document. The text is split into numbered sections; `unit` says what a section is. `sections` lists at most 100 of `sections_total`, each with its 1-based `index`, `title` and word count. `pictures` counts the pictures and charts in the file, which no agent can see. |

How a document is split into sections:

| File | One section per | Title |
|---|---|---|
| `.pdf` | Page (`unit: page`) | `Page 3` |
| `.pptx` | Slide, including its tables and speaker notes (`unit: slide`) | `Slide 3: <slide title>` |
| `.docx`, `.md` | Heading of the two highest levels used; deeper headings stay in the text. Tables are read in place, one row per line (`unit: section`) | The heading. Text before the first heading is `Opening`. |
| `.txt`, or a document with no headings | About 1,200 words (`unit: part`) | `Part 2` |

A section over 1,200 words is split into parts titled `<title> (part n)`.

The rules:

- A file is a `.csv`, `.xlsx`, `.xls`, `.docx`, `.pptx`, `.pdf`, `.md` or `.txt` of at most 5 MB. A
  conversation holds at most 5 files.
- Each type has its own limit, checked when the file is attached: 200,000 rows per sheet for a table;
  300 pages for a PDF, 300 slides for a presentation, and 150,000 words for any document. A file over
  its limit is refused with a sentence that gives the number and the limit.
- A PDF with no text, such as a scan, is refused when it is attached. So is a password-protected PDF.
- Only text and numbers are read. Pictures, charts drawn as pictures and scanned pages are invisible
  to every agent.
- The content is kept for 24 hours. After that the file is no longer listed, and a fetch is refused.
- `attachments` is absent when the conversation has no files.
- The router also sees the outline, and the text the user typed with it. When neither says what the
  user wants, the router asks the user before it routes to you.

### How each file reaches the model

A fixed rule by type and size decides it. The model never chooses between them.

| File | Size | What the model gets |
|---|---|---|
| Table | At most 500 rows and 20,000 cells | The whole table, as CSV text in the prompt. `query_attachment` is bound as well, for exact totals. |
| Table | Larger | The outline with its profile. It queries with `query_attachment`, whose filters and totals run over every row. |
| Document | At most 20,000 words | The whole text in the prompt, section by section under its titles. |
| Document | Larger | The outline. It searches with `read_attachment` and reads the sections the search ranks first. |

Whole files share a budget of 150,000 characters per prompt; a small file past it is read with the
tools instead. The model is also told:

- **If the message does not say what to do with a file**, ask the user (`ask_user`) before reading or
  querying it.
- **For a large document whose message does not say what to look for**, ask first, and say in the
  question that because the file is so large it will search it for the user's words and close
  variants rather than read all of it. Then say in the answer how many of its sections it read, and
  which words were found nowhere.
- **For a file with pictures**, that it cannot see them, only text and numbers, and to say so when it
  answers from that file.

---

## 4 · Written by hand, with `CAP_COMMONS`

Three changes. Each uses `commons.attachments`, which is in `CAP_COMMONS`.

### 4.1 Build the Hub connection once

At module level, next to your other setup:

```python
from commons import attachments
from commons.adapters import dss
from commons.hub import HubConnection

HUB = HubConnection(post_fn=dss.post, config_fn=dss.variable)
```

`HubConnection` reads the three variables from §2. A missing one is not an error here. The first
read fails with a sentence that names it.

### 4.2 Add the tools on a turn that has files

Where you build the tool list for a turn, before you call `blocks.all_tools()`. `ctx` is the request
body:

```python
data_tools = list(MY_TOOLS) + attachments.make_tools(ctx, HUB)
tools, block_names = blocks.all_tools(data_tools, subagent_id=SUBAGENT_ID)
```

`make_tools` returns `query_attachment` when the turn has a table file, `read_attachment` when it has
a document, both when it has both, and nothing when it has no files. Build them on every turn, not
at import. The tools belong to that turn: they read only the files on that request, with that
request's `session_id`. A capability that calls only `make_query_tool` cannot read documents.

Both are data tools. Their results go back to the model like any other tool's, and are not part of
the answer.

**`query_attachment`** queries a table: a slice of columns, filtered (`=`, `!=`, `>`, `>=`, `<`, `<=`,
`contains`, `in`), grouped and aggregated (`count`, `sum`, `mean`, `min`, `max`, `nunique`), and
sorted. Filters and totals run over every row of the file; the model is shown at most 50 result rows.
Every value is read as text. On `CockpitAgent`, a result with more rows than the model is shown keeps
every row (up to 100,000) for the answer, so a table or file built from it holds all of them. A
capability written by hand does not get this: it would need its loop to keep the result's
`_whole_table` rows and remove them before the model sees the result.

**`read_attachment`** reads a document: `read_attachment(attachment_id, section=1, count=3, search="")`.
It returns up to 5 sections from `section`, each with its number, title and text, at most 24,000
characters in all, and `next_section` to continue from. With `search`, it returns instead up to 10
sections ranked by how many of the search's words they hold, then how often. Common words such as
"the" and "what" are left out, and close variants match: "penalties" finds "penalty", "planning" finds
"planned". Each match says which words it holds and lacks, and `not_found_anywhere` names the words no
section holds.

A bad argument, an expired file or a missing variable comes back as `{"error": "<a sentence>"}`,
which the model can read and act on.

### 4.3 Tell the model the files exist

Add one message to the prompt you build, after the history and before the question:

```python
files = attachments.brief(ctx, HUB)
if files:
    messages.append({"role": "user", "content": files})
```

`brief` lists each file's id, name and outline, gives small files whole, and adds the instructions in
§3 ("How each file reaches the model"). Without the connection (`attachments.brief(ctx)`) it gives no
file whole. It is empty when the turn has no files. A small file is fetched once for the brief and
again if the model also queries it; each fetch is recorded.

Without it, the model has the tool but does not know there is anything to read.

### Reading a file in your own code

To read the whole file in a tool of your own instead of through the model:

```python
frame = attachments.load(ctx, attachment_id, HUB)               # a table: first sheet
frame = attachments.load(ctx, attachment_id, HUB, sheet="Q1")   # a named sheet
sections = attachments.load_sections(ctx, attachment_id, HUB)   # a document
```

`load()` returns a pandas DataFrame with every value as text. `load_sections()` returns the
document's sections in order, each `{"title", "text"}`, numbered as in the outline. Both raise
`attachments.AttachmentUnavailable` with a sentence you can show the user when the file expired, is
not on this request, or cannot be read.

Do not put a whole file into a prompt. 5 MB of CSV is over a million tokens.

---

## 5 · Without `CAP_COMMONS`

Fetch the content from the Hub over HTTP:

```
POST {COCKPIT_HUB_BASE_URL}/api/ingest/attachments/fetch
Authorization: Bearer {COCKPIT_DSS_API_KEY}
X-Cockpit-Ingest-Credential: {COCKPIT_HUB_INGEST_CREDENTIAL}
Content-Type: application/json

{ "attachment_id": "att_5f2c…", "session_id": "<the request's session_id>",
  "trace_id": "<the request's trace_id>" }
```

`trace_id` is optional. Send it: it is how the Hub knows which turn opened the file, which is what
Fleet Health counts and what the registry check in §6a measures. `commons.attachments` sends it for
you.

Send both headers. DSS reads `Authorization` before the request reaches the Hub. The Hub reads
`X-Cockpit-Ingest-Credential`, as the raw value with no `Bearer ` prefix.

| Status | Meaning | What to tell the user |
|---|---|---|
| 200 | The outline plus `content_base64`, the file's bytes in base64 | — |
| 401 | The credential is wrong or missing | The file cannot be read right now |
| 404 | The id is unknown, or belongs to a different conversation | The file is not available here |
| 410 | The content expired after 24 hours | Attach the file again |

Use only an `attachment_id` from the request you are answering, and that request's `session_id`.
Give the model a bounded view of the file through a tool of your own, not the file itself. For a
document, `commons.document_text.read(filename, raw)` splits the bytes into the same sections the
outline lists, if your project can import `CAP_COMMONS`.

---

## 6a · Register it, and prove it

Tick **Reads Files Users Attach** on your registry entry in the Workbench. In the fragment it is
`"reads_attachments": true`; absent means false.

**What it changes.** On a turn whose conversation has a file, the router's classifier sees, for every
capability, whether it reads attached files, and a turn that needs the file goes only to one that
does. If none of the capabilities a user can see reads files, help says so and suggests pasting the
rows or text instead.

**Submitting proves it.** When you submit an entry with the box ticked, the Hub sends your capability
one real turn through its own door: a small CSV, `cockpit-file-check.csv`, and a question about it.
The check uses a table only, so it does not prove your capability reads documents.
The submit goes through only if the Hub sees your capability fetch that file during the turn. What
your capability answers is shown to you but is not the test: an answer can be right without the file
being opened, and the file cannot be opened without the Hub seeing it.

If it fails, the refusal says what your capability answered, for example "I can't read the
attachment content here". That is usually §4.2 or §4.3 not done, or a missing variable. Fix it and
submit again, or untick the box. The check leaves nothing in anyone's conversation.

**Fleet Health keeps checking.** Its Performance view has a **Files opened** column per agent:
turns that reached the agent while the conversation had a file, and how many of those it opened a
file in. It flags an agent that is not ticked but still gets file turns ("not a reader"), and one
that is ticked and never opens a file ("never opened").

---

## 6 · Asking the user about a file

When the question does not say what to do with the file, ask rather than guess:

- A capability that calls `blocks.all_tools()` already has `ask_user`. The model calls it with one
  question, and `package()` returns `needs_input` with that question only.
- A capability that builds its own envelope calls `Envelope.needs_input(question)`. Without
  `CAP_COMMONS`, set `status` to `needs_input` and `awaiting_response_from` to your own
  `subagent_id`.

The user's reply comes straight back to you, with no classification. The file is still in
`attachments` on that turn.

---

## 7 · Test it

**Offline**, with a stand-in Hub. `make_query_tool` takes any connection, so a test passes one whose
`post_fn` returns a file you choose:

```python
import base64
from commons import attachments, findings
from commons.hub import HubConnection

CSV = b"part,plant,qty_2027\n3184709-1,1017,40\n"

def fake_post(url, payload, headers, timeout):
    return findings.Response(status_code=200,
                             body={"content_base64": base64.b64encode(CSV).decode()})

hub = HubConnection(post_fn=fake_post, base_url="http://hub",
                    dss_api_key="k", ingest_credential="c")
ctx = {"session_id": "s-1", "attachments": [
    {"attachment_id": "att_1", "filename": "f.csv",
     "sheets": [{"name": "", "columns": ["part", "plant", "qty_2027"], "row_count": 1}]}]}
tool = attachments.make_query_tool(ctx, hub)
print(tool.invoke({"attachment_id": "att_1", "columns": ["part"]}))
```

`make_read_tool` takes the same connection; return a document's bytes from `fake_post` and give the
outline a `document` entry.

**Live.** Attach a small CSV and ask a question only the file can answer, such as "which 10 parts
have the highest 2027 demand?". The answer should name parts from the file. Then attach a short
document and ask about something on its last page.

---

## 8 · When it misbehaves

| What you see | Cause |
|---|---|
| "I can't read the attachment content" | The tools are not bound. Do §4.2, then re-save the Code Agent. |
| Submit is refused: "did not open the test file" | Same causes as the two rows above and below. The refusal quotes what the capability answered. |
| File questions go to another capability, or to help | **Reads Files Users Attach** is not ticked on your registry entry (§6a). |
| The capability asks for part numbers that are in the file | The model does not know the file exists. Do §4.3. |
| A sentence naming `COCKPIT_HUB_BASE_URL`, `COCKPIT_DSS_API_KEY` or `COCKPIT_HUB_INGEST_CREDENTIAL` | That project variable is missing. Set it and restart the agent. |
| "That file has expired" | It was attached more than 24 hours ago. The user attaches it again. |
| "That file is not available in this conversation" | The id or `session_id` is not the request's own. |
| An `.xlsx` file is refused | `openpyxl` is missing from the code environment. For `.xls`, `xlrd`. |
| A `.docx`, `.pptx` or `.pdf` file is refused with "the ... package is not installed" | The Hub's code environment lacks `python-docx`, `python-pptx` or `pypdf`. |
| `read_attachment` answers with that sentence | Your capability's code environment lacks the same package (§2). |
| "The PDF has no readable text" | The PDF is a scan (images of pages). The user attaches a version with text, or pastes the text. |
| Tables are read but documents are not | The capability binds only `make_query_tool`. Use `make_tools` (§4.2) and `brief` (§4.3). |
| A file is refused with "The limit is ..." | It is over its type's limit (§3). The user attaches the part they need. |
| The answer says it searched instead of reading the whole document | The document is over 20,000 words (§3). |
| The agent asks what to do with the file | The message did not say. This is intended (§3). |
| Nothing changed after you edited `CAP_COMMONS` | A Code Agent keeps a copy of its code. Re-save it. |

---

# The Agent Reply (contract 2.0)

Guide `agent-reply.md`, v30. Findings, data with lineage, items and a trace · the second answer format

The agent reply is the second format a capability may answer in. A capability is an agent
registered with AI Cockpit. In the first format, the envelope (contract 1.0), the capability decides
what the user sees by returning blocks. In the agent reply, the capability returns what it found,
how it found it, and the order it composed the answer in, and the orchestrator builds what the user
sees from that. The orchestrator is the platform component that receives each question and calls
capabilities.

Authority order: `contract/v2/agent-reply.schema.json` → `cap_commons/commons/reply.py` →
`cap_commons/tests/reply_check.py` → this document. Where this document and the code disagree, the
code is correct.

---

## 1 · Which format you are on

| Your capability | What you return | To change |
|---|---|---|
| Subclasses `CockpitAgent` | The 2.0 reply. The class builds it; your tools and instructions do not change. | Set `CONTRACT = "1.0"` on the class to return the envelope instead |
| Written by hand | The 1.0 envelope | Build the reply with `commons.reply.Reply` (§7), or write the JSON yourself |

Both formats are accepted, and there is no date by which a hand-written capability must change. The orchestrator
reads `schema_version` on each answer:

- `"1.0"`: handled as before. Nothing in this page applies.
- `"2.0"`: checked against this contract, then shown to the user (§8).

The Workbench shows which format a capability's newest answer came in, as **Reply Format**: a column
in Fleet → Performance, and a figure under Outcome on the capability's Performance tab. It reads
`1.0`, `2.0`, or a dash when the router has read no answer from the capability in the period.
Questions asked through Run As count unless **Include Test Runs** is unticked, so a test run shows
the format straight away.

Do not send `2.0` until your platform team confirms that the orchestrator is at version `2026.11.22`
or later (`2026.11.22.2` for the trace to be stored). An older orchestrator refuses the answer as `not_an_envelope`.

### When the orchestrator writes the answer

The orchestrator may add three optional fields to the request it sends you
(`contract/v2/agent-request.schema.json`). Ignoring them is always safe: you answer as before.

| Field | Meaning | What a 2.0 agent does |
|---|---|---|
| `composer` | `"orchestrator"`: the orchestrator writes the answer the user sees | Return findings, result sets and items; leave out `layout` and `suggested_views`. A `CockpitAgent` does this for you. |
| `task` | What the orchestrator wants from you beside the user's question | Answer it along with the question |
| `earlier_findings` | What other agents found earlier in the turn: their findings and up to 200 rows of each table | Build on it instead of looking it up again |
| `orchestrator_owns` | What the orchestrator does in your place this turn. `questions`: it reads your `needs_input` reply, answers it and asks you again, or asks the user itself. `email`: it writes the email draft. `file`: it builds the file from the tables agents return. `action`: it offers the action cards. `report`: it builds registered reports | `questions`: ask for what you are missing instead of guessing; expect a second request whose `task` holds the answer. `email`: return no email item; put what the email should say, and the recipient when your data gives it, in `findings` or a table. `file`: return no document item; return every row the file should hold as result sets and say in `findings` what each holds. `action`: return no action item; recommend the action in `findings` by its id, with each value you know exactly as your data gives it. `report`: return no document item for a registered report; return each result set its template names, whole, under that exact id with the columns the template names, and give in `findings` the inputs you used and the facts its written parts should hold |

A 1.0 agent keeps answering with blocks; the orchestrator relays them as written.

---

## 2 · The reply

```json
{
  "schema_version": "2.0",
  "request_id": "req_9f2c",
  "trace_id": "f2c1-9a",
  "subagent_id": "sa_variance",
  "display_name": "Variance Review",
  "agent": {"class": "CockpitAgent", "version": "2026.11.22", "prompt_version": "3b1f0c9a7d21"},
  "status": "complete",
  "findings": "Region C carries the largest open variance for the current period.",
  "result_sets": [],
  "items": [],
  "trace": []
}
```

| Field | Content | Required |
|---|---|---|
| `schema_version` | `"2.0"` | Yes |
| `request_id`, `trace_id` | Echoed from the request | Yes |
| `session_id` | Echoed from the request | When the request has one |
| `subagent_id`, `display_name` | Your registry id and business name | Yes |
| `agent` | An object: `class` (the base class you build on), `version` (your code version), `prompt_version` (a fingerprint of your system prompt), `prompt` (the system prompt that fingerprint is of; the Hub stores it once per agent and version and shows it in Traces), `saw` (the messages your model started with, in order: each `{role, text}` with `role` `system`, `user` or `agent`, and `{"role": "system", "instructions": true}` in place of the message that is `prompt`, with `text` holding anything that follows `prompt` in that message, such as the date line; a message over 20,000 characters is cut and carries `cut: true`, 100,000 in all; shown in Traces), `tools_offered` (the tool names bound for this turn, in binding order; at most 100). Each is optional; the object is not. | Yes |
| `status` | `complete`, `partial`, `cannot_answer`, `needs_input` or `error` (§3) | Yes |
| `reason` | One sentence that says why | For every status except `complete` |
| `reason_code` | A machine-readable code for an `error` | No |
| `findings` | What you found, in plain text | A string; may be empty when there is data or an item |
| `result_sets` | The data (§4) | When there is data |
| `items` | Things you own: actions, email drafts, questions and others (§5) | When you offer one |
| `layout` | The order you composed the answer in (§8) | No |
| `as_of`, `sources` | The date of the data, and where it came from | No |
| `trace` | Every model call and tool call, in order (§6) | Yes; an empty list when you ran neither |

A reply carries no `blocks` and no `routing`. Either one is refused. A field this page does not
list is ignored.

---

## 3 · The five statuses

| Status | Meaning | What the orchestrator does |
|---|---|---|
| `complete` | You answered the question | Shows the answer |
| `partial` | You answered part of it; `reason` says what is missing | Shows the answer |
| `cannot_answer` | The question is outside what your tools and data cover; `reason` says what is missing | Tries the next capability that fits. The user does not see your reply. If every capability declines, help restates your `reason` to the user in plain business terms, so write it as what is missing, not as table or system names. |
| `needs_input` | You need the user to answer a question first; a `form` item carries it | Shows the question and sends the user's next message to you |
| `error` | The turn failed; `reason` is a sentence the user may read | Shows the failure |

`cannot_answer` is new in 2.0. Use it when another capability could answer the question. Do not use
it when you can answer part of the question (use `partial`), or when the user has only to clarify
(use `needs_input`).

A `complete` or `partial` reply must show something: findings, a result set or an item. One that
shows nothing is refused as `empty_answer` (§9).

---

## 4 · Data and lineage

A result set is the same object as in 1.0: `id`, `columns` and `rows`. Three optional fields are new.

```json
{
  "id": "variance",
  "columns": [{"name": "region", "role": "dimension", "kind": "category"},
              {"name": "variance", "role": "measure"}],
  "rows": [{"region": "region_c", "variance": 65}],
  "lineage": {"origin": "tool", "steps": ["s2"], "intelligence": ["int_open_variance"]},
  "suggested_views": [{"type": "bar", "title": "Variance by region", "views": ["pie"]}]
}
```

**`lineage`** says where the rows came from.

| Field | Content |
|---|---|
| `origin` | `tool` (a tool result), `history` (a table an earlier answer showed) or `model` (the model typed the rows itself) |
| `steps` | The ids of the tool steps in `trace` that returned the rows |
| `intelligence` | The intelligence entries the rows were read from. An intelligence entry is an approved data source in the Workbench's intelligence registry. |

Lineage is not enforced yet: a result set without it is still shown.

**`row_count`**, **`dataset_id`** and **`summary`** pass a table of more than 500 rows by reference.
A `CockpitAgent` keeps such a table in the Hub for the session (`POST /api/ingest/datasets`) and
passes `rows: []`, `row_count` (every row), `dataset_id` and `summary` (per-column figures over every
row). Only agents working in the same session can read it; the orchestrator computes over every row
in the Hub, and a file reads every row from there. Leave all three out when `rows` is the whole
table. A table with `row_count` above its rows and no `dataset_id` was passed only in part: the
orchestrator neither shows it nor computes over it. `row_count` must be a whole number.

**`suggested_views`** says how you would show the data. Each entry has a `type` (`table`, `metric`,
`bar`, `stacked_bar`, `line`, `area`, `scatter` or `pie`), an optional `title`, and optional `views`,
the other views the user may switch to.

| `suggested_views` | Result |
|---|---|
| Absent | In a reply with no `layout` (§8): a table, unless a metric item reads the result set. |
| An empty list | The result set is not shown. Use this for data that only a figure in your findings cites. |
| One or more entries | One table or chart per entry |

---

## 5 · Items

An item is something you own. The orchestrator may place it in the answer or leave it out, but it
does not edit it.

Each item has an `id` (unique in the reply), a `type`, and the fields of the 1.0 block of the same
type (see `blocks.md`).

| `type` | Required fields |
|---|---|
| `action` | `action_id` |
| `email` | `subject`, `body` |
| `form` | `prompt` or `fields` |
| `code` | `code` |
| `metric` | `label` |
| `work_item` | `record_id` |
| `suggestions` | `items` |
| `file_change` | `project_key`, `title`, `files` |
| `status` | None; `stage` and `message` as in the block |
| `provenance` | None; `sources` and `as_of` as in the block |
| `memory_prompt` | `text`, `applies_to` |
| `document` | `format`, `title`, `plan`. The plan is checked against the reply's result sets, as `blocks.md` describes for the block. The Hub builds the file from it. |
| Any other block type | None. It is carried as an item unchecked, so a block type the platform adds later needs no change to this contract. `text`, `table` and `chart` are not item types. |

The Hub still checks every action against your approved actions and the user's permissions before
it is shown or run.

---

## 6 · The trace

The trace lists what your agent did, in order: one step for each model call and one for each tool
call.

```json
[
  {"id": "s1", "kind": "model", "iteration": 1, "status": "ok",
   "started_at": "2026-08-02T08:42:09.120Z", "elapsed_ms": 910, "tokens": 1840},
  {"id": "s2", "kind": "tool", "parent": "s1", "name": "semantic_query", "version": "1.4",
   "role": "data", "status": "ok", "elapsed_ms": 2140,
   "arguments": {"question": "open variance by region"},
   "row_count": 2, "columns": ["region", "variance"],
   "intelligence": ["int_open_variance"],
   "query": {"text": "SELECT region, SUM(variance) AS variance FROM open_variance GROUP BY region",
             "dialect": "sql", "semantic_model": "variance_review"}}
]
```

| Field | Model step | Tool step |
|---|---|---|
| `id`, `kind`, `status` (`ok` or `error`), `elapsed_ms` | Required | Required |
| `started_at` | Optional | Optional |
| `error` | When it failed | When it failed |
| `iteration` | Required | No |
| `tokens`, `prompt_tokens`, `completion_tokens` | Optional | Optional: what the tool's own model calls used. Not part of the agent's model tokens. |
| `text` (the model's own text) | Optional | No |
| `name` | No | Required |
| `parent` (the model step that asked for the call) | No | Optional |
| `role` | No | `data` for a tool that reads data, `compose` for a tool that builds part of the answer |
| `version` | No | Optional |
| `arguments` (what the model passed) | No | For a data tool |
| `row_count`, `columns` | No | When the tool returned a table |
| `intelligence` | No | The intelligence entries the tool reads |
| `query` | No | **Required for a semantic query tool**: `text` (the generated query), and optionally `dialect`, `semantic_model`, `attempts` (how many queries the tool ran; `text` is the last) and `values` (when `text` is already a template with `?` placeholders) |
| `query_missing` | No | `true` when a semantic query tool reported no query |

Never put a tool's result rows in the trace. Record the row count and the column names only.

Limits: 200 steps, 4,000 characters for one step's `arguments` as JSON, 20,000 characters for a
query, and 4,000 characters for a model step's `text`. `commons.reply.Trace` cuts or drops anything
over a limit, so a trace it builds is always valid.

### Where the trace goes

From orchestrator version `2026.11.22.2` the Hub stores the trace in Postgres, in
`cockpit_collaboration_step`: one row per step, under the row for your agent's call, keyed by the
answer's `trace_id`. Each result set's `lineage` is stored with the answer. See
`debugging-orientation.md` for the queries.

- Stored: every field in the table above, including `arguments`.
- A query is stored as a template with its values held separately: `plant = '4410'` is stored as
  `plant = ?` and `["4410"]`, so the values can be masked or dropped without losing the template.
  The query text as generated is not stored.
- Never stored: result rows. The answer shown to the user is stored separately, capped at 200 rows
  per table.
- Never shown: the Hub removes the trace before the answer reaches the browser, and it is not part
  of the history sent to agents on later turns.
- Not stored: the trace of a call that timed out or crashed, because its reply never arrives.

### What `CockpitAgent` records for you

The class builds the whole reply. You change nothing.

| What | How it is filled in |
|---|---|
| Model steps | One per model call: iteration, time and tokens. The model's own text only when `TRACE_MODEL_TEXT = True`. |
| Data tool steps | Name, arguments, time, status, row count and columns. The caller's ticket is never recorded. |
| Compose tool steps | `say`, `show_table`, `result_set_from` and the other block tools: name, time and status. Their arguments are the answer itself, rows included, so they are not recorded. |
| `intelligence`, `version` | Read from the tool's LangChain `metadata`, set after the tool is defined: `open_po_lines.metadata = {"intelligence": ["int_open_lines"], "version": "1.4"}`. The `@tool` decorator does not take `metadata`; `StructuredTool.from_function(..., metadata={...})` does. |
| `query` from a Dataiku-managed tool | Recorded for you. Dataiku's Semantic Model Query tool returns its answer as text, its SQL in `sources` (an item of type `GENERATED_SQL_QUERY`, in `performedQuery`) and its rows in `artifacts` (a `RECORDS` part with `columns` and `data`). The class reads the query, the column names and the row count from there; the model never sees the sources. Other shapes are read too: any field named for SQL in the sources, the artifacts or the tool's own result, at any depth, such as `sql_queries`, leaving out a query whose `status` says it failed. So an agent that calls the tool through `commons.agent_tools.dku_semantic_model_langchain_wrapper` has its query recorded from the wrapper's `trace_attributes.sql_queries`, with no change to the wrapper. When the tool ran several queries, the last is recorded, with `attempts`. The row count is of the rows the tool handed over, which its **Max rows in Artifacts** setting limits. If a tool's step is stored with no query, `dss/notebooks/semantic_tool_result_check.py` shows where that tool returns its SQL. |
| Semantic model tool built for agents | `commons.agent_tools.dku_semantic_model_tool("<tool id>")` calls Dataiku's Semantic Model Query tool as the caller. The model reads only the answer and the rows. The class stores the rows as a table the model can show with `result_set_from`, and records the SQL, the columns, the row count and the tool's own token use on the step. Called directly, outside `CockpitAgent`, it returns the answer and rows only. The existing `dku_semantic_model_langchain_wrapper` is unchanged; move an agent to the new function after a test question on DSS. |
| Model-written SQL over your own catalog | `commons.sql_query.query_tools(catalog, run, schema, as_caller=False)` returns two tools: `describe_data` (the catalog's tables, columns, joins and definitions, for the model to read first) and `query_data(sql, purpose)`. The catalog maps plain table names to a source table, a filter and one SQL expression per column (see `agentops_lib/catalog.py`), and names its `dialect`: `postgres` or `snowflake`. `query_data` accepts one `SELECT` over those names only, wraps each name in its definition, sets a 20-second timeout in that dialect and returns up to 200 rows, stored as a table like any data tool's. In Snowflake it also refuses `IDENTIFIER()`, `TABLE('name')`, `RESULT_SCAN`, `SYSTEM$` and the history functions, and returns upper-case column names in lower case; `schema` can be `DATABASE.SCHEMA`. `run(sql, pre_statements)` is yours; build it on `dataiku.SQLExecutor2(connection=...).query_to_df(sql, pre_queries=pre_statements)` so it runs as the caller (see `agent-class.md`, Running As the Caller). With `as_caller=True` the query runs only when `CockpitAgent` passed the caller's ticket and DSS can impersonate; otherwise it returns an error and never runs as the agent. Use it for Snowflake and any data with per-user access. The tool declares `semantic_query` and `semantic_model` (`<catalog id>@<version>`), so each query, refused and failed ones included, is recorded on the step with its `purpose`. |
| `query` from your own tool | Read from the tool's result: return `"query": {"text": ..., "dialect": ..., "semantic_model": ...}` beside the rows |
| `query_missing` | Set on a step whose tool declares `metadata={"semantic_query": True}` and reported no query. Declare `"semantic_model": "<name>"` in the same `metadata` to have it recorded with each query. |
| `lineage` | A result set built with `result_set_from` names the tool step that returned its rows, and that tool's intelligence entries. One built with `create_result_set` has `origin: "model"`. |
| `findings` | Your text, joined in order |
| `suggested_views` | Each `show_table` and `show_chart` |
| `layout` | The order the model composed the answer in, so the answer looks the same as on 1.0 |
| `items` | Every other block tool |
| `agent` | `CockpitAgent`, your `VERSION` attribute when set, and a fingerprint of the system prompt |
| `cannot_answer` | A tool named `cannot_answer(reason)` is added to the model's tools. It is not offered on 1.0. |
| A failed turn | An `error` reply that still carries every step up to the failure |

A `run()` override that returns `Envelope(...).finish()` is converted too; its trace is empty unless
the override calls `compose()`.

---

## 7 · Building a reply by hand

```python
from commons.reply import Reply

reply = Reply("sa_lines", "Open Lines", ctx, agent_class="MyAgent", version="1.2")

model = reply.trace.model_step(iteration=1, elapsed_ms=910, tokens=1840)
tool = reply.trace.tool_step(
    "semantic_query", elapsed_ms=2140, parent=model, role="data",
    arguments={"question": "open lines on 4500"}, row_count=2, columns=["po", "line", "qty"],
    intelligence=["int_open_lines"],
    query={"text": "SELECT po, line, qty FROM lines WHERE po = '4500'", "dialect": "sql"})

reply.findings("Two lines are open on purchase order 4500.")
reply.result_set("lines", columns, rows, steps=[tool], intelligence=["int_open_lines"],
                 views=[{"type": "table", "title": "Open lines"}])
reply.item("email", subject="PO 4500", body="Two lines are open.")
return reply.finish()
```

- `ctx` is the request body; its ids are echoed.
- `reply.cannot_answer(reason)`, `reply.partial(reason)`, `reply.needs_input(question)` and
  `reply.error(code, reason)` set the status.
- `finish()` raises `ReplyInvalid` with every problem when the reply does not meet the contract.

Without `cap_commons`, write the JSON to the schema and check it:

```python
from commons import reply

problems = reply.validate(my_reply)   # [] when it is valid
```

Each problem is a plain sentence, for example `reason is required when status is partial`.

---

## 8 · What the user sees

When the function's orchestrator writes answers (`workflow: orchestrator`), it writes the text itself
from your findings, chooses which of your tables to show and how, places your items as given, and
offers suggested questions, preferring yours. Your `layout` and `suggested_views` are not used, and
the answer shows your name in its Agents in This Answer list. The rest of this section describes
the router workflow, every function's default.

The orchestrator turns the reply into the answer the user sees. What it shows depends on `layout`.

**With `layout`**, the answer is exactly what the layout lists, in its order. Each entry is one of:

| Entry | Shows |
|---|---|
| `{"text": "..."}` | A paragraph |
| `{"result_set_id": "variance", "view": 0}` | That result set as its first suggested view. Without `view`, a table. |
| `{"item": "i1"}` | That item |

```json
"layout": [
  {"text": "Region C carries the largest open variance."},
  {"result_set_id": "variance", "view": 0},
  {"text": "A transfer from Region C would close most of it."},
  {"item": "i1"}
]
```

`CockpitAgent` and `commons.reply.Reply` write the layout for you, in the order your agent composed
the answer. An answer from a `CockpitAgent` therefore looks the same in 2.0 as it did in 1.0: the
same blocks, in the same order.

**Without `layout`**, the order is fixed: your findings as one text block, then each suggested
view, then each item.

---

## 9 · When a reply is refused

| Refusal | Cause | Fix |
|---|---|---|
| `invalid_reply` | The reply breaks this contract. **More details** on the failed answer lists the first three problems. | Run `commons.reply.validate` on the reply |
| `empty_answer` | The reply is valid and shows nothing: no findings, every result set has `suggested_views: []`, and there are no items | Return findings, or let a result set be shown |
| `not_an_envelope` | The orchestrator is older than `2026.11.22` | Ask your platform team to update it |

Each is recorded as a failed attempt by your capability.

---

# Agent Memory

Guide `memory.md`, v8. What AI Cockpit remembers · saved preferences and lessons

This document describes what AI Cockpit remembers between questions, who controls it, and what is
recorded. It is written for users, capability owners and administrators.

Authority order: `backend-py/app/services/memory_store.py`, `memory_prompts.py` and `memory_lessons.py` →
`memory.py` → `orchestrators/rbo_core/classifier.py` (`_REMEMBER`, `memory_section`), `graph/nodes.py` (`with_card`) and `graph/wire.py` → this document. Where this document and the
code disagree, the code is correct.

---

## 0 · What Is Remembered

| Kind | What it is | Who creates it | Who sees it |
|---|---|---|---|
| Saved preference | A lasting instruction from one user, for example "Show amounts in EUR." At most 300 characters. | The user, from a **Remember This?** card the orchestrator offers, or **My Memory** | That user; administrators who can open Traces see the text sent with a question |
| Lesson | A rule for everyone in a function, for routing or for one capability. At most 300 characters. | Proposed only from a pattern validated across many turns; confirmed by a person in Workbench → **Memory**. No one can write or edit one. | The capability owner and fleet admins |

With Use Memory on, both are sent with each question (section 5). A lesson is sent only once a
person confirms it (section 7).

## 1 · Remember This?

The orchestrator offers a card when you state a lasting preference, for example "Always show
answers in USD." It shows the preference and what it applies to: **All Agents**, or one agent by
name. If your message only states the preference, the reply is a short acknowledgement with the
card; if it also asks a question, the card follows the answer.

- **Remember** saves it as a confirmed preference.
- **Not Now** saves nothing.
- The card is offered only for a preference in your latest message, and not again for one you
  already saved, whichever agent it applies to.
- An answer holds at most one card. No card appears when your function does not use memory, or
  while a developer runs the Cockpit as you.

## 2 · My Memory

Open the account menu (your name, top right) and select **My Memory**.

| Control | What it does |
|---|---|
| **Add Preference** | Saves a preference that applies to all agents. |
| **Edit** | Saves a new version; earlier versions are kept. |
| **History** | Shows every version with its date. |
| **Delete** | After confirmation, removes the preference and all its versions. |

If your function does not use memory yet, the page says so; your preferences are kept.

## 3 · Rules on What Can Be Saved

- 1 to 300 characters.
- No passwords, keys or tokens.
- Nothing is saved while running as another user.
- Only a person confirms. An agent can only offer.

## 4 · For Capability Owners

Nothing to build. Capabilities do not offer cards; the orchestrator does, and removes any card a
capability sends. See `blocks.md` (the `memory_prompt` block).

A capability built on the `Agent` class receives its own memory as `memory.items` on the request and
gives it to its model with no code (`agent-class.md`, "What `brief()` Carries"). It receives only
the lessons for itself and the user's preferences for all agents or for it, never another agent's.

## 5 · What a Question Carries

| Step | Saved preferences | Lessons |
|---|---|---|
| Routing | Those for all agents | Routing lessons for the function |
| Each agent | Those for all agents or for that agent | Lessons for that agent |
| Writing the answer | Those for all agents | None |

- **Control group.** Each month a share of users (`memory_control_percent`, 10 by default) receives
  saved preferences but no lessons, so the effect of lessons can be measured. A user stays in the
  same group for the whole month.
- **Run As.** No saved preferences are loaded while a developer runs the Cockpit as you.
- **Limits.** `facts_cap`, `routing_lessons_cap`, `agent_lessons_cap` and `memory_chars` cap what
  one question carries; the strongest lessons come first.
- **Recorded.** Each decision records the group and the ids of what was sent. Workbench → **Traces**
  shows the lessons and saved preferences each step received, by text, and under each agent
  **Show What the Agent Saw** lists the messages its model received, word for word.

## 6 · For Administrators

- **Use Memory** on the function's orchestrator entry controls whether cards appear and whether
  memory is sent with questions. It is off by default; with it off, every prompt and request is
  unchanged.
- Values such as `facts_cap` and `fact_expiry_days`: `orchestrator-developer.md` §9.
- Recorded events: Remember, Not Now, add, edit and delete, each with the preference's id and never
  its text; for lessons, confirm, reject and retire, each with the lesson's id.
  Deployment detail: `tech-enablement.md` §6x, §6y and "Added for the Lesson Review Queue".

## 7 · Lessons and the Review Queue

A lesson changes how the Cockpit answers everyone in a function. Lessons are never written by
hand: each one is proposed from a pattern validated across many turns, and nothing loads until a
person confirms it. Open Workbench → Operations → **Memory**.

The job that proposes lessons follows in a later change; until then the queue is empty.

### Who Can Do What

| Lesson applies to | Who confirms, rejects and retires it |
|---|---|
| One agent | That agent's owner, or a fleet admin |
| Routing (which agent answers) | A fleet admin only |

The queue lists only the lessons you may manage. No one can write, edit or roll back a lesson; a
lesson that is wrong is rejected or retired.

### Before Confirming

- **Evidence.** Supporting Turns, Contradicting Turns, Distinct Users and Good Outcomes (turns rated
  up). Each turn links to **Traces**; the question text is shown only to those who can open Traces.
- **Thin Evidence.** Below `lesson_min_users` users (5 by default) or `lesson_min_turns` turns (20)
  the lesson is marked **Thin Evidence**, and **Confirm** needs a written reason.
- **Check (routing lessons only).** **Run Check** routes every live agent's golden questions (the
  suggested questions on its registry entry) twice: once without and once with the lesson. The
  table shows, per group, how many questions went to the expected agent in each run:

  | Group | Which questions |
  |---|---|
  | Questions for the named agent | Questions whose expected agent is the one the lesson is about |
  | Other Questions | Every other question |
  | All Questions | Every question, when the lesson is about no one agent |

  If any group gets worse, **Confirm** is blocked; reject the lesson. Both runs appear in the eval
  history as `memory_off` and `memory_on`.
- **Agent lessons** have no offline check. Once confirmed, the lesson is sent to that agent with
  each question.

### Decisions

| Control | What it does |
|---|---|
| **Confirm** | Loads the lesson with each question. |
| **Reject** | Closes a waiting lesson without loading it. |
| **Retire** | Stops loading a confirmed lesson. Its history is kept. |

---

# Sub-Agent Developer Package

Guide `subagent-developer.md`, v63. How to build a capability for the Hub · field guide

Authority order: the platform's contract schemas take precedence, then the API (application programming interface) contract that the platform team publishes, then this document. Where this document and the contract disagree, the contract is correct. This document is the orientation and the checklist.

A capability is an agent registered with AI Cockpit. It has two doors (endpoints that the platform calls): respond answers questions, and execute writes. There are seventeen block types, and `blocks.md` is the complete catalogue. The walkthroughs are `getting-started.md`, `creating-a-report.md`, `creating-a-radar-alert.md` and `creating-an-action.md`.

This document was checked against `cap_commons/commons/{agent,blocks,reply,report_templates,manifest,envelope}.py` and the Hub's registry and gateway code. Where it and the code disagree, the code is correct.

## 1 · What You Are Building

> Declare `llm_mesh` for a new capability. The Dataiku LLM Mesh is the Dataiku service for calling large language models (LLMs). Over the Mesh, the platform calls your Code Agent in your own project by id. You build no webapp and publish no URL (uniform resource locator). `backend_api` is an HTTP transport, and it is not recommended. §6b covers both.
>
> The recommended way to build a capability is `CockpitAgent`. You declare the id, the name, the instructions, and your tools. The class provides the loop, the block binding, `package()`, the error guard, and both doors. `agent-class.md` is the reference, and step 5 of `getting-started.md` is the introduction. Everything in this document applies whether or not you use the class. It describes what a capability must provide to the platform, not how you build it. Using the class
is one of the two standards for the verification badge users see beside a capability's name
(`getting-started.md`, "The Verification Badge"); it is not required.

A capability delivers one area of insight. One team owns it, and it is delivered as one Dataiku project. It contains up to four parts, and most capabilities do not need all four:

| Part | What it is | When you need it |
|---|---|---|
| Respond door | The subagent. It receives a session context, answers only from your data, and returns its answer: the agent reply (format 2.0) from `CockpitAgent`, or an envelope (format 1.0) when written by hand (§3). | Always |
| Reports | Templates in the Report Registry that your agent fills with `build_report`, for the person who asked. No extra door. | If you offer reports (§4a) |
| Detection job | Scheduled code that finds items that need attention and sends records to the Hub (the AI Cockpit backend) | If your capability adds items to the user's queue |
| Registry entry | Your registration: id, display name, what you answer, what you are not for, how the platform reaches you, and suggested questions | Always |

> The two doors are not equivalent. Respond is a read, in your own project with your Snowflake connection. The execute door is in its own Dataiku project, for two reasons. Several capabilities can propose the same action, so no single capability owns it. A write credential must also stay separate from a read credential. You propose actions (§5), and one team owns each action. See `creating-an-action.md` if you own an action.

```html-raw
<svg width="880" height="290" viewbox="0 0 880 290" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="a" viewbox="0 0 10 10" refx="9" refy="5" markerwidth="7" markerheight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#8A8A94"/></marker></defs>
<rect class="zone" x="10" y="40" width="400" height="230"/><text class="zlab" x="20" y="32">YOUR CAPABILITY — ONE DATAIKU PROJECT, ONE TEAM</text>
<rect class="zone" x="560" y="40" width="310" height="230"/><text class="zlab" x="570" y="32">AGENTIC AI HUB</text>

<rect class="bx" x="30" y="60" width="170" height="52"/>
<text class="t1" x="115" y="81" text-anchor="middle">Respond door</text>
<text class="t2" x="115" y="97" text-anchor="middle">probabilistic · envelope out</text>

<rect class="bx2" x="30" y="128" width="170" height="52" stroke-dasharray="4 3"/>
<text class="t1" x="115" y="149" text-anchor="middle">Execute door</text>
<text class="t2" x="115" y="165" text-anchor="middle">SEPARATE PROJECT</text>

<rect class="bx" x="30" y="196" width="170" height="52"/>
<text class="t1" x="115" y="217" text-anchor="middle">Detection job</text>
<text class="t2" x="115" y="233" text-anchor="middle">scheduled · your cadence</text>

<rect class="bxg" x="235" y="128" width="155" height="52"/>
<text class="t1" x="312" y="149" text-anchor="middle">Registry entry</text>
<text class="t2" x="312" y="165" text-anchor="middle">declares all of the left</text>

<rect class="bx" x="580" y="58" width="270" height="56"/>
<text class="t1" x="715" y="80" text-anchor="middle">Routing tier → respond</text>
<text class="t2" x="715" y="96" text-anchor="middle">drill-in · Generate · questions (routed)</text>

<rect class="bx" x="580" y="128" width="270" height="52"/>
<text class="t1" x="715" y="149" text-anchor="middle">Gate + record → executor</text>
<text class="t2" x="715" y="165" text-anchor="middle">confirmed actions only</text>

<rect class="bx" x="580" y="194" width="270" height="56"/>
<text class="t1" x="715" y="216" text-anchor="middle">Ingest — radar records</text>
<text class="t2" x="715" y="232" text-anchor="middle">the ONLY way an alert exists</text>

<path class="fl" d="M580 86 L200 86"/>
<path class="fl" d="M580 154 L390 154"/>
<path class="fl" d="M200 222 L580 222"/>
<text class="t2" x="392" y="76">context in / envelope back</text>
<text class="t2" x="418" y="144">dispatch / result</text>
<text class="t2" x="420" y="214">record batches</text>
</svg>
```

*The boundary. The platform calls your capability only when a user engages with it. The Hub never calls you to render a page. You send detection records on your own schedule.*

> The boundary, in summary: you receive a session context, you answer only from your data, you declare the presentation, and you return your answer. Your tools are private to your subagent, and the router never selects them. The respond door can propose an action but can never execute one. The execute door can write but contains no model. You never see or set `routing`, because the orchestrator sets it. Your output is what the user sees. The platform relays your envelope unchanged.

## 2 · How Users Reach You (and How They Don't)

The orchestrator is the platform component that routes each question to one capability. The routing decision is called classification.

| Path | What arrives | Classified? |
|---|---|---|
| Drill-in | `source: record` + `entity_ref` from your own ingested record; the question is the opening question plus the alert's details | No. A stored lookup, always yours. |
| Generate | `source: open` + `params.report_request` naming one of your registered reports (§4a) | No. The Hub names you as the target. |
| Question / follow-up | `source: open` + `params.question` + history | Yes. Every question passes through the platform's single classification call, inside or outside a session. |

Design for these consequences:

- A follow-up in your session can still go to a different capability. If the user's question belongs to another capability, the platform switches. Your session closes, and the other subagent answers. Do not answer questions outside your registered subject; on `CockpitAgent` the model declines with `cannot_answer` and the next capability is asked. The classifier routes on your `description`, your `not_for`, the `tools` and `data_sources` you declare, and the names and descriptions of the intelligence entries and actions you declare (§6). Write all of them precisely.
- Entity inheritance: on a continued session, you receive the session's `entity_ref`. On a switched question, you do not. Bind parameters from the question text.
- History is limited by design: at most 12 turns, each with its full text and the structured record of that turn (tables, figures, offered actions, suggestions, and the question on a turn that asked one). `CockpitAgent` renders the records for the model; a hand-written capability can use `commons.history.turns(history, detail=True)`. Tables an earlier answer showed keep their first 200 rows, and `CockpitAgent` lets the model reopen them with `read_earlier_table` (`agent-class.md` §7). The Hub assembles it from its stored transcript: the current session first, topped up from earlier sessions in the same conversation, and nothing on the first turn of a conversation. Turns from an earlier session carry `earlier_session`, the date of that session, and `commons.history.turns` puts it before the first of them. A conversation is what the user sees in the chat pane: it starts on page load, **Clear** or sign-out, and can hold several sessions. Do not design answers that need more history than that.
- The router can ask the user one clarifying question before it routes, at most two in a row. Those turns never reach you. When the reply is routed to you, the question is in the history.
- Users can attach a `.csv`, `.xlsx`, `.xls`, `.docx`, `.pptx`, `.pdf`, `.md` or `.txt` file to a message. The Hub stores it for 24 hours and sends its outline (file name, and sheets, column headers and row counts, or a document's numbered sections) as `attachments` on every later turn of the session. The content never travels in the request. Read it through `commons.attachments`; on `CockpitAgent`, the `query_attachment` (tables) and `read_attachment` (documents) tools do this for you (`agent-class.md` §7b).
- The platform never calls you on page load. Radar alerts and reports use different mechanisms.
 
 Do not send a report's rows as a detection record, and do not declare a finding as a report. Choose by whether the item is a finding or a set of rows.
   - A record is pushed. Your detection job builds the finding and sends it with a POST. The Hub stores it, and the radar (the user's attention queue) renders from storage (§4).
   - A report is a template in the Report Registry. Nothing is stored in advance: the file is built when a person selects **Generate** or asks for it in the chat (§4a).
- Scope arrives from the Hub's own sign-in. `user_context` carries the caller (subject, role, function, profile_id, tags), and the orchestrator adds its verified copy as `claims`. No signed token travels with the request, so there is nothing for you to verify. Filter your queries by those claims, never by values that the model extracted. Values that an LLM extracts are query parameters only.

## 3 · What You Return: The Envelope

Every respond call returns one answer, in one of two formats. The orchestrator reads `schema_version` on each answer and accepts both.

| Format | Who returns it | What it carries |
|---|---|---|
| Agent reply, `"2.0"` | A `CockpitAgent`, by default. The class converts the envelope its loop builds; your code does not change. | What it found (`findings`), the data with where each row came from, items such as actions and email drafts, the order it composed the answer in, and a trace of every model and tool call. No blocks. Statuses `complete`, `partial`, `cannot_answer`, `needs_input`, `error`. See `agent-reply.md`. |
| Envelope, `"1.0"` | A capability written by hand, or a `CockpitAgent` with `CONTRACT = "1.0"` | The blocks to show, in order, and their result sets. This section describes it. |

An orchestrator older than `2026.11.22` refuses a 2.0 reply as `not_an_envelope`. Until yours is updated, set `CONTRACT = "1.0"` on the class.

The envelope's required fields are `schema_version`, `request_id`, `trace_id`, `subagent_id`, `display_name` and `status` (`complete · partial · error · needs_input · declined`), plus `provenance` whenever the response contains figures. `needs_input` asks the user one question and sends the reply straight back to you; `declined` says the question is not yours, and the orchestrator asks the next capability. The user interface (UI) shows `display_name`, never your raw id. If you omit it, your answer has no label. The orchestrator refuses an envelope that carries a field the contract does not list (`unknown_fields`) or shows nothing (`empty_answer`), and the Hub validates what reaches it. Neither renders part of a malformed envelope.

### The Block Types: A Closed Set

There are seventeen block types in the platform's block schema. There is no extension tier.

`blocks.md` is the complete catalogue. It lists every type, the `Envelope` builder that makes it, the agent tool that emits it, and the four that have no tool. This table is a summary, and `blocks.md` is the reference.

| type | Payload | Use for |
|---|---|---|
| text | markdown | Narration. No raw HTML. The renderer sanitises it. |
| metric | label, value, unit, delta, target | A single figure. value, delta, and target can be a string or a number. |
| table | result_set_id, columns?, sort?, views? | Refers to a result set. It never contains rows. `views` lists the other views the user may switch to. |
| chart | result_set_id, view_spec, views? | Data plus the view it opens in. `views` lists the other views the user may switch to. |
| work_item | record_id | Renders a stored queue record inside the answer. |
| action | action_id, params, confirm_copy | A proposal. It carries `action_id` only, never an executor reference. |
| form | action_id, fields[] | Collects missing action parameters. |
| status | stage, message | Partial and error states. |
| provenance | sources[], as_of | Required with figures. |
| suggestions | items[] | Follow-up questions that the user can click. Always bound. See `suggested-questions.md`. |
| email | subject, body, to? | A draft that the user sends. Always bound. See `email-blocks.md`. |
| code | code, language?, label? | A piece of code that the user copies. Bound only with `CODE_BLOCKS = True`. See `blocks.md`. |
| file_change | project_key, title, files | A proposed change to project library files that the user applies. Bound only with a `file_change_reader`. See `blocks.md`. |
| document | format, title, plan | A downloadable Excel, PowerPoint, CSV, PDF, HTML or Word file the Hub builds from the plan. Always bound (`build_document`). See `blocks.md`. |
| trace_timeline | trace_id | One answer as a timeline, built by the Hub for AgentOps. See `blocks.md`. |
| registry_change | registry, id, title, content | A proposed registry entry the user saves or submits. Registration Ops only. See `blocks.md`. |

You choose from these types. You cannot add a type. AI Cockpit renders an unknown type as a labelled fallback, so an added type appears to the user as a defect. A new type is a contract change, and the platform team must agree it first.

### Grounding: What Changed, and What Did Not

The contract rule is unchanged, and it is still the most important rule in the contract. Blocks never contain values that are absent from a referenced result set. Every figure that a user sees must come from data that you returned. The envelope builder no longer enforces the rule:

| Enforcer | Status |
|---|---|
| The envelope builder | Disabled until it is redesigned. `finish(strict=True)` now behaves the same as `finish()`. The parameter remains so that existing calls still work, but it has no effect. `UngroundedNarration` remains and is never raised. The check scanned prose and flagged identifiers and derived values incorrectly. It downgraded correct envelopes to `partial`, which is worse than no check, because the answer lost value and the cause was not reported. The replacement validates metric blocks instead of scanning prose. |

No automated check catches this error. Compute values in the result set, and narrate from the result set. Put derived figures (for example, a total that you narrated but only summed) into a result set or a metric block.

### Result Sets and View Specs

A result set contains data only, with no presentation: `id`, `columns`, `rows`, and scope reporting. Every column carries `role` (`dimension` | `measure`). Every dimension carries `kind` (`category` | `time`). These fields determine which views the data can support. With no time dimension, a line chart is not possible, and a chart block that asks for one is refused. Your `view_spec` names the view the block opens in (`type`: table · metric · bar · stacked_bar · line · area · scatter · pie, plus `resolved_by`).

You decide which views the user may switch to. A table or chart block lists them in `views`. The interface offers the table, the opening view and the listed views, and switches among them without querying you again. It offers nothing you did not list. `blocks.md` §4 has the shape each view needs.

> A chart type the data cannot support is refused, not mapped, and so is a type outside the six chart types (`column` is refused; ask for `bar`). A pie converted to a bar would render something other than what you requested.

## 4 · Detection: How Findings Appear Before Anyone Asks

A detection job runs on your schedule and sends findings to a user's radar queue, where each one is an
alert. You register the radar alert in the Workbench and declare it on your capability's entry. Your
job then posts alerts through `commons.radar.RadarLane`, in one of two ways: a `CockpitRadar` class
that declares the query, or `RadarLane.post` for alerts that your own code found.

`creating-a-radar-alert.md` is the walkthrough. This section lists the rules that most often cause errors.

Register first. The Hub refuses every record of a radar alert that is not registered, approved,
switched on and declared on your capability's approved entry (Workbench → **Radar Alerts**; walkthrough
§0a). The exception is a record type posted before the registry existed and not yet given an approved
entry, which keeps posting until its entry is approved. The registry entry holds the alert's name, identity fields, row fields, kind, ranking, dismiss reasons,
days and opening question. The lane reads it from the Hub on every run
(`POST /api/ingest/radar-alerts`), so your code restates none of it. A `CockpitRadar` class that
sets one of those values is refused at import.

Records go to `POST /api/ingest/records`. These rules are enforced:

- Upserts are idempotent on `(user_id, record_type, dedupe_key)`. A repeated detection updates the open record and never creates a new one. The Hub composes `dedupe_key` from the entry's identity fields in `entity_ref`, so every record carries each identity field there, with a value, and a sent `dedupe_key` must match (*Creating a Radar Alert* §2).
- An Ongoing Situation closes the open alerts a batch leaves out only when the batch names the alert in `complete_for`. A batch without it is stored, closes nothing, and the response carries a `warnings` line. `RadarLane` always sends `complete_for` for an Ongoing Situation.
- A closed record stays closed for the radar alert's **Days Before a Closed Alert Can Reappear** (forever if blank); a superseded one reopens on the next run that finds it. See *Creating a Radar Alert* §3. Records are never deleted. They change state.
- `user_id` is your scope decision, and it is the person's Honeywell ID. Ingest is a call between services. You decide whose queue receives a record, and that is the entitlement decision. Review it with the same care as any access control.
- `value_amount` requires `value_unit` and `value_hint_label`, and the route enforces this. `commons` also requires `value_display`: all four or none. Values from different record types cannot be compared, and the Hub never sums across types. `priority` ranks records within one user's records only.
- When the entry has **Rank Within Alert Type** on, every record carries `rank`: 1 to X among one user's records of the type, each used once, in a complete (`complete_for`) batch. A wrong ranking refuses the whole batch, before anything is written.
- The route rejects invalid records one by one and returns 200 with the reasons in `errors[]`. The valid records are written, but a complete batch with any rejection does not sweep, and `RadarLane` raises an error so the run fails visibly. A wrong ranking or a bad `complete_for` refuses the whole batch, before anything is written.

## 4a · Reports: Registered Templates

A report is a template registered in the Report Registry (Workbench → Registration → **Reports**) and
approved by a cockpit admin. The template fixes the layout; your agent supplies the data and the written
parts each time. Once a template naming your capability is approved, every request carries it and
`build_report` is bound. A person generates the report with **Generate** on the Reports screen, or by
asking your agent in the chat; the data is read as that person, and the Hub builds the file for them
alone. Your capability needs no code for the report: its data tools must return the rows each table and
chart needs, and the agent stores them under the result set IDs, with the column names, the template
names. The file is a `document` block, the same block `build_document` returns.

**When the orchestrator builds the report.** Under the orchestrator workflow with `owns_reports` on, the
request's `orchestrator_owns` names `report` and your agent is given `report_table` in place of
`build_report`. It hands over each result set the template names, whole, and gives the facts for the
written parts in its findings; the orchestrator fills the inputs, writes the written parts and builds
the report. Your data tools must return the columns the template names.

**When the orchestrator builds a file.** Under the orchestrator workflow with `owns_files` on, your
agent is not given `build_document`; the orchestrator builds the spreadsheet, deck or document from
the tables your tools return. Every table is passed on whole: one over 500 rows is kept in the Hub
for the conversation and passed by reference, and the file reads every row from there. Your
capability needs no code for this: have each data tool return the rows the user asked for, with a
filter argument for anything that could exceed 100,000 rows, the most a stored table holds.

`creating-a-report.md` is the reference and the walkthrough.

## 5 · Proposing an Action

You propose an action, and you never execute it. An `action` block carries an `action_id` and its `params`. A person confirms it, and a separate tier performs the write. Nothing that you deliver can write to a system of record.

### Where the Action Comes From

Descriptors are stored in the action registry, and your registry entry declares the ids you may propose.

A `CockpitAgent` needs no code for this. Every request the router sends carries `action_catalog`:
the actions this capability may propose, approved in the action registry AND declared on its
approved registry entry (Workbench → its entry → **Intelligence, Actions and Radar Alerts**). The class binds
`propose_action` to exactly those. An empty `action_catalog` means it proposes nothing. `ACTIONS`
and `ACTION_CATALOG` apply only when a request carries no `action_catalog`, as in local tests.

The model reads one tool, `propose_action`, listing each action's "when to propose it" and each
parameter's type, whether it is required, and whether the user can enter it. It proposes when the
conversation shows an action would help or when the user asks for one. It fills every value it knows;
a required value it does not know is left blank when the user can enter it on the form, and asked for
with `ask_user()` first when the user cannot. `package()` attaches the button text and the
confirmation sentence from the registry, so the model never writes them.

The Hub is the enforcement point, not the agent. It drops any action block outside that list, and it
executes only an action it offered this user, re-checking the offering capability and that no
read-only value changed.

**When the orchestrator builds the card.** Under the orchestrator workflow with `owns_actions` on, the
request's `orchestrator_owns` names `action` and the class does not bind `propose_action`. The model is
shown the same list of actions and told to recommend one in its findings, by its id, with the values
it knows. The orchestrator builds the card from every agent's findings under your capability, and the
Hub checks it as above. Your code and your registry entry do not change.

In a capability written by hand, pass `manifest.action_catalog(list(given.values()), list(given))`, where `given = body.get("action_catalog") or {}`, to `blocks.all_tools(data_tools, action_catalog=…, subagent_id=…)`, and the same catalog to `package()`.

> A model never writes the sentence that a person confirms. Only `instructions` and `params` are included in the tool description that a model reads. `package()` attaches `title` (the button text) and `confirm_copy` (the sentence) afterwards, from the same catalog. The button text therefore has one source. If a model could read that text, it could paraphrase it. The same rule applies to a report's `title`.

### Filling the Values

| Situation | What the agent does |
|---|---|
| Every required value is known from the conversation or your data | Proposes the action with every value filled |
| A required value is unknown and the descriptor marks it editable | Proposes with that value left out; the user enters it on the action form before confirming |
| A required value is unknown and not editable | Asks with `ask_user()` first, then proposes on the next turn |
| You could guess the value | Treats it as unknown. A guessed value on a confirmed action produces an incorrect write that the user has approved. |
| The value can be derived from verified claims, such as desk, plant entitlement, or approval level | Neither. The executor derives it from the assertion. Never mark it editable. |

A capability written by hand may still return a form block for an action; the user can edit every field on it.

> The form carries parameters. Authority comes from the signed assertion. Never put a credential, token, or connection detail in a field. Never put anything that grants authority in a field, such as a role, user id, or entitlement. The user can edit every form field, and a signed claim must not be editable. Never put an executor endpoint in a block. An action block carries `action_id` only.

Take field types from the descriptor's `param_types`. Do not infer them from the template value. A form collects text, and a numeric parameter rendered as a text field collects the wrong type.

### What Happens After You Propose

| Tier | Does |
|---|---|
| Hub | Handles confirmation, ownership of the radar alert when there is one, the duplicate rule, its claim on the card's retry key (Tech Enablement §6l), and ledger writes. It holds no descriptor and no authority map. |
| RBE | Verifies the assertion, checks the function and the action's `visible_to`, validates and converts parameters, and dispatches. It stores no state. |
| Executor | Performs one write, exactly once, with no model, in its own project, with its own credential. |

You declare the action ids you may propose in your registry entry's `actions` list (form section **Intelligence, Actions and Radar Alerts**), not in your code. Several capabilities can list the same action. The list is the only place that shows which capabilities propose an action, because the action's own entry names no proposers. The RBE decides what a subagent may invoke. It checks `visible_to` against the user, at execution time, on verified claims.

The user sees a result, not an envelope. The result is `succeeded` with a reference, or `rejected` when the system of record or the authority check refused. It is `failed` when the outcome is unknown. The result does not pass through your capability, but when it succeeds you are told (§7, Situation F).

## 6 · The Registry Entry: Your Registration

The Hub contains no hardcoded information about you. Your registry entry tells the orchestrator what
you answer, who can see you, and how to call your doors. You write it yourself in Workbench →
**Capabilities** → **New Capability**, then **Create Draft** and **Submit for Review**; a cockpit
admin approves it (`getting-started.md` step 10 lists every submit check and its message).

| Field | Rule |
|---|---|
| `subagent_id` | `sa_<org>_<capability>`, in snake_case. It cannot change. |
| `display_name`, `description` | Both required and non-empty. |
| `not_for` | Required. The questions that belong to neighbouring capabilities. An older entry may instead end its `description` with a "Not for:" clause. |
| `visible_to` | At least one entry. Each entry needs `function` and `role`, each one in the cockpit's lists. The capability is offered in every function an entry names; `function: "*"` (**All Functions**) offers it to that role in every function, and `role: "*"` (**All Roles**) to every role of that function. An entry list that names more than one function, or All Functions, is cross-functional: it is filed under IT and needs the `llm_mesh` door and a passed CockpitAgent check. Its tools then run as each user, so Dataiku limits what they read to that user's access. |
| `on_demand` | `true` by default. When it is true, `suggested_questions` is required. |
| `suggested_questions` | At least three when `on_demand` is true. An entity is written as a placeholder, e.g. `<material number>`; see `suggested-questions.md` §5. |
| `doors` | Declares the transport. Every dispatch reads the address from it. `respond` is required: `llm_mesh` with `agent_id` and `project_key`, or `backend_api` with `endpoint`. |
| `tools`, `data_sources` | Optional, and recommended. The tools that you bind and the tables that you read. |
| `intelligence` | Optional, and recommended. Ids of approved intelligence entries you read, each sharing a function and role with your `visible_to`. One of the two standards for the verification badge. |
| `actions` | Ids of approved actions you may propose. Required for every action you propose: the Hub drops any other. |
| `radar` | Ids of approved radar alerts your capability owns. See `creating-a-radar-alert.md`. |
| `reads_attachments` | Optional. `true` if you read files users attach; submit then sends a test file you must open. |

Each field has a reader:

- The classifier renders each capability as named sections: `Does:` from `description`, `Not for:` from `not_for`, `Tools:` from `tools`, `Data:` from `data_sources`, one more `Data:` line per declared intelligence entry (its name and description), and one `Actions:` line per declared, switched-on action (its title and "when to propose it"). On a turn with a file, each section also says `Reads attached files: yes` or `no`. It chooses between those sections. A vague description causes misrouted questions and switched sessions.
- The visibility filter reads `visible_to`. Each function's router serves its own entries and every other function's entries that name it or All Functions; the Hub rewrites `*` to that function before the router reads it.
- AI Cockpit offers `suggested_questions` to users as starting points. If your capability is `on_demand`, they are the only way that users discover it. A suggested question must always receive an answer.
- The transports read `doors`.

## 6a · Registry Entry Standards

The contract governs the registry entry format, but not the quality of entries. These standards define entry quality. Reviewers apply them before a capability is released.

### Identity

- `subagent_id`: `sa_<org>_<capability>`, in snake_case. The pattern is enforced, and the id can never change. It is a routing key, the session attribution, and a foreign key from radar records, pinned views, and report definitions. Renaming it disconnects user data. Correct names during review, not after release.
- `display_name`: business language. No system names, no acronyms, and never the word "agent". Users are not told that they are talking to agents.

### Routing Text

- `description`: one to three sentences on the questions that this capability answers. `not_for`, a separate field, names the neighbouring capability that users will confuse with this one. Review both whenever a related capability is added, because the classifier compares descriptions with each other.
- No overlapping subjects. When two capabilities claim the same questions, the routing result between them is unpredictable. Registry review rejects the overlap. The classifier cannot resolve it.

### Production Declarations

- Declare a door only when it works. Reports need no door: they are Report Registry templates.
- If `on_demand` is set, provide at least three `suggested_questions`. Phrase each one as a user would type it, and make each one answerable end to end today. Do not include questions for features that do not exist yet.

### Change Discipline

- Changes within v1 are additive only. You can change `display_name`, `description`, `not_for` and `suggested_questions` at any time. You can never change `subagent_id`.
- One registry entry = one team = one Dataiku project. Action descriptors are not in the registry entry. They belong to the RBE registry, and the executor project that owns each action supplies its own entry there.
- A capability is retired by a lifecycle change, not by deletion. Records, pins, and report definitions still refer to the id.

## 6b · Standing Up Your Doors

On `llm_mesh`, you build no door. The platform fetches your Code Agent by id and calls
`process()`. There is no webapp, route, or health endpoint, and the rest of this section does
not apply. Declare the transport in your registry entry and continue to §7.

### After You Change Your Project Library
A running Code Agent keeps the library code it loaded when it started. A change to your project
library reaches it only when the agent restarts. Use **Restart Agent** on your capability in
Workbench → **Capabilities** (any Workbench user who may edit the capability), or re-save the Code
Agent in DSS. Questions in progress finish first; the next one runs on the current library. A
cockpit admin, or a fleet administrator named in `REGISTRY__FLEET_ADMINS`, can restart every
capability's agent at once with **Restart All Agents** on the Capabilities list. If
any agent does not restart, a window lists each one with Dataiku's reason. Your DSS account needs
write access to your agent's project. A capability on a webapp backend is restarted from its
webapp in Dataiku.

> Over the Mesh, your tools run with the caller's DSS permissions. The platform passes the signed-in
> person's DSS ticket with each call, and `CockpitAgent` runs every tool inside DSS's
> `TicketImpersonationContext` (`agent-class.md` §4). A connection with its own stored credentials
> still reads as those credentials. With no ticket, or on a DSS without `TicketImpersonationContext`,
> every tool call is refused; a tool never runs as the agent. A capability written by hand gets the
> ticket in `query["context"]["dkuCallerTicket"]` and must apply it itself.

### The HTTP Alternative

This transport is not recommended. Use `llm_mesh`. On `backend_api`, your webapp is a FastAPI application with three routes. The platform calls one of them. The other two let the platform check that your webapp is running without invoking your capability.

| Route | Method | Returns |
|---|---|---|
| `/respond` | POST | An envelope. The session context arrives as the raw JSON (JavaScript Object Notation) body. |
| `/health` | GET | `{"status": "ok"}`. Keep it fast, with no dependencies. |
| `/__ping` | GET | `{"ok": true}`. DSS checks this route about every 300 ms and expects a 200. |

```
from fastapi import FastAPI, Request

from variance.respond import respond

app = FastAPI()


@app.get("/__ping")
def ping():
    return {"ok": True}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/respond")
async def respond_endpoint(request: Request):
    return respond(await request.json())
```

> Keep hosting separate from the capability. The route reads the body and returns a dict, and a plain function does the work. This separation lets you run the capability in a notebook without deploying. It also limits a hosting change to about nine lines instead of your whole project. Webapp backends run as a single instance, with no deployment lifecycle and no scaling. Expect the hosting to change.

> A webapp backend is not a library. It cannot be imported from lib/python/, so your tests cannot import the backend file. Keep the capability functions in the project library, and have the backend import and call them.

### What cap_commons Gives You

| Call | What it does |
|---|---|
| Envelope(subagent_id, display_name, ctx) | Starts the envelope and copies `request_id`, `trace_id`, and `session_id` from the context. Always pass `ctx`. |
| Column(name, role, kind=None) | Rejects an unknown role, and requires `kind` on a dimension. |
| ResultSet(id, columns, rows) | Rows are positional lists. It raises an error if a row's width does not match the columns. |
| text · table · chart · metric · email · code · file_change · document · suggestions · work_item · action · form · status_block · provenance · trace_timeline | One call per block, in the order you want the blocks rendered. `action(action_id, label, params, confirm_copy)` takes the title and confirmation sentence from the request's `action_catalog`. |
| needs_input(message, fields=None) | Turns the envelope into one question back to the user; the reply comes straight back to you. |
| error(code, message) | Converts the envelope to an error envelope. |
| finish(strict=False) | The final call. Returns the dict. `strict` has no effect. See §3. |

- The builder is intentionally stricter than the schema in several places. `chart()` raises an error if the result set's shape does not fit the chart type. `action()` requires `confirm_copy`, although the schema marks it optional. The Hub no longer holds the descriptor, so the block is the only source of that sentence.
- Optional fields are omitted when absent, never sent as null.

### How the Platform Calls You

| Element | Convention |
|---|---|
| Endpoint | Read whole from the registry. It is not built from your id. |
| Authorization | A DSS service key. It shows that the service may call you. It never shows for which user. Do not filter anything by it. The user is in `claims` and `user_context` in the body. |
| Body | The request, unchanged. No wrapper. |
| Timeout | None by default on the current orchestrator: it waits for your answer, and neither tier retries. A cockpit admin can set a limit per transport in the function's orchestrator entry (`http_timeout_seconds`, `mesh_timeout_seconds`). The older HTTP orchestrator uses 30 seconds. A user waits for every respond turn and sees rotating wait messages meanwhile, so keep answers fast. |
| Accepted response | HTTP 200 only. A 201 or 204 is a failed dispatch. |

> A dispatch can fail in four ways, and your capability sees none of them. The first is a status other than 200. The second is a body that is not valid JSON, and the third is a body that is not a JSON object. The fourth is a body that contains a `routing` key: only the orchestrator may set that field.
>
> After dispatch, the orchestrator checks the answer itself. It refuses a 1.0 envelope that carries a field the contract does not list (`unknown_fields`) or shows nothing (`empty_answer`), and checks a 2.0 reply against the whole reply contract (`invalid_reply`). It does not check a 1.0 envelope's blocks against the schema; the Hub validates what it receives and refuses an invalid answer. A `CockpitAgent` checks its own 2.0 reply before it leaves. For a hand-written envelope, run the schema validator yourself.

### Errors Are Envelopes, Not Exceptions

Nothing wraps a handler written by hand. An unhandled exception becomes a FastAPI 500, which the platform records as `bad_status` with the status 500, attributed to your capability. The actual cause is not reported. (`CockpitAgent.handle()` catches it for you and answers `capability_error`.) Catch your own failures and return an error envelope, which is a normal 200 response:

```
@app.post("/respond")
async def respond_endpoint(request: Request):
    ctx = await request.json()
    try:
        return respond(ctx)
    except Exception:
        env = Envelope("sa_yours", "Your Capability", ctx)
        env.error("source_unavailable",
                  "The variance view has not refreshed today.")
        return env.finish()
```

Build error envelopes with the same builder as successful ones. A hand-built error dict can omit a required field. A malformed error envelope fails Hub validation. The user then sees a generic gateway failure, and the real cause is lost.

Never catch a failure and return the envelope with no blocks. The router refuses an answer that shows nothing as `empty_answer` (no blocks, or only a blank text, status or form block, on any status except `declined`), and the turn is recorded as your capability's failure. When a data read fails, return an error envelope. When there is nothing to report, say so in a text block.

## 6c · Two Signature Traps and the Drop Log

### Pass the Catalog by Keyword

```
all_tools(data_tools, action_catalog=None, subagent_id=None,
          code=False, include_say=True, sources=None, file_changes=None,
          reports=None, cannot_answer=False)
package(ctx, subagent_id, display_name, plan, action_catalog=None)
```

A loop written by hand passes at least `subagent_id` (your own id, so `suggest` can target you) and
`sources` (a `commons.sources.SourceStore`, which binds `result_set_from`). `all_tools` returns
`(tools, block_tool_names)`.

> Pass every argument after `data_tools` by keyword. A value passed by position lands in the wrong parameter, and nothing raises an error.

The action catalog is optional. A capability with no actions receives no `propose_action` tool.

### The Drop Log

`package()` drops a block instead of failing the answer, so the rest of the answer still renders. Every block it drops is logged at WARNING with a `reason=` value. An action block is dropped as `reason=unknown_action` when its id is not in the action catalog you passed (the line lists the ids that are), and as `reason=no_confirm_copy` when its entry has no confirmation sentence. A suggestion is dropped as `reason=foreign_target` when it targets another capability, and as `reason=unfilled_placeholder` when it still holds a placeholder.

The level is WARNING, not INFO, because a dropped block means that the user sees less than you intended to offer. A drop is never routine.

## 7 · Worked Examples: What You Receive and What You Write

Each situation shows what your capability receives and what it returns. The shapes follow the contract. The ids and values are examples.

> Read every respond call in this order. ① Verify nothing: the Hub signed the person in, and the orchestrator puts its verified copy of the caller in `claims`. Read `claims` (or `user_context`), and filter every query by them. ② Read `source`, which identifies the situation. ③ Bind parameters from `entity_ref` if present, else from `params`, else from the question text. ④ Read `history` last, for conversation context only, never for scope.
> Build every envelope in this order (a `CockpitAgent` does this for you and returns it as the 2.0 reply). ① Run your queries, and build `result_sets[]` with `role`/`kind` on every column. ② Write `blocks[]` in reading order. ③ Set `status` accurately. ④ Attach `provenance` if any figure appears. ⑤ Copy `trace_id`, and set `subagent_id` + `display_name`. You never set `session_id` or `routing`.

### Situation A: Drill-In on Your Own Record

A buyer opens a radar alert that your detection job ingested the previous night. This is a deterministic path. No classification occurred, and the record is always yours.

```
{
  "trace_id": "f2c1-9a", "session_id": "s-7f2a", "source": "record", "subagent_id": "sa_variance",
  "entity_ref": { "po_number": "4500123987", "line": "10" },
  "params": { "question": "Why is this line late, and what should I do about it?\n\nThe radar alert the user opened:\n- Alert type: Past-due purchase order line\n- …" },
  "as_of": "2026-08-11T06:15:00Z",
  "history": [], "pinned_specs": [], "action_catalog": { "…": "…" },
  "user_context": { "subject": "H123456", "role": "buyer", "function": "ISC",
                    "profile_id": "supply_chain_ops", "tags": ["desk:direct"] },
  "claims": { "sub": "H123456", "role": "buyer", "function": "ISC",
              "profile_id": "supply_chain_ops", "tags": ["desk:direct"] }
}
```

Reading the request: `params.question` is the alert's opening question followed by the alert as the radar showed it. `source: record` + `entity_ref` → bind your query to the purchase order (PO) and line, filter it by the claims, and ignore history. The Hub does not read `entity_ref`. It is exactly what your detection job wrote on the record.

You write an envelope with a result set, narration, a chart, an action proposal, and provenance. Every number in the text comes from the result set. The chart proposes `bar`, because there is a category dimension and no time dimension. The action carries `action_id` only.

### Situation B: Follow-Up in Your Session (Continued)

In the same session, the buyer asks "why is Plant A so high?" The question went to the platform. The classifier chose `stay`, and the question returned to you. You cannot tell the difference, and you do not need to. `entity_ref` is present, so the session continued, and "Plant A" resolves against the context that your previous turn established. Scope still comes from claims, never from history text. If you need a figure that you do not have, return what you have with `status: "partial"`. Add a `status` block that states what is missing.

### Situation C: A Switched Question Arrives At You

```
{
  "session_id": "s-9d11", "source": "open", "subagent_id": "sa_variance",
  "entity_ref": {},
  "params": { "question": "which POs have variance over 25k this month?" },
  "history": [], "user_context": { "…": "…" }
}
```

Reading the request: empty `entity_ref` and no history → bind every parameter from the question text. "over 25k" and "this month" become query parameters. Values that an LLM extracts are parameters, never scope. The routing information is set after your capability returns.

### Situation D: You Need a Missing Action Parameter

```
"blocks": [
  { "type": "text", "markdown": "A transfer would clear this, but two source plants qualify." },
  { "type": "form", "action_id": "act_create_transfer",
    "fields": [ { "name": "source_plant", "label": "Source plant", "type": "text" } ] }
]
```

Never propose an `action` block with placeholder or invented parameter values.

### Situation E: Your Detection Job Writes (Ingest)

This is the batch that `RadarLane` posts for the worked example in *Creating a Radar Alert* §2. You
never build it by hand; `RadarLane` does.

```
{
  "schema_version": "1.0", "batch_id": "df782dd5-feb0-4ee8-95ed-e446242b1ef6",
  "subagent_id": "sa_b5_fulfillment_buyer", "generated_at": "2026-11-27T07:00:00+00:00",
  "complete_for": ["past_due_dpas_rated_po_line"], "allow_empty": false,
  "records": [{
    "dedupe_key": "4500071388|10",
    "user_id": "H123456",
    "record_type": "past_due_dpas_rated_po_line",
    "title": "PO 4500071388 line 10 is 11 days late — 240 of MAT-1001 from ACME CORP",
    "as_of": "2026-11-27T06:00:00",
    "subagent_id": "sa_b5_fulfillment_buyer",
    "entity_ref": { "purchase_order": "4500071388", "po_schedule_line": "10",
                    "material": "MAT-1001", "vendor_name": "ACME CORP",
                    "delivery_date": "2026-11-16", "remaining_qty": "240" },
    "value_amount": 240.0, "value_unit": "BUOM", "value_hint_label": "Remaining",
    "value_display": "240 BUOM remaining",
    "priority": 1,
    "source_systems": ["VW_ISC_BUYER_FULFILLMENT_OPEN_PURCHASE_ORDER"], "scope_tags": []
  }]
}
```

The `entity_ref` that you write here is exactly what your respond door receives on a drill-in
(Situation A). Design it as your own future input. *Creating a Radar Alert* §4 shows the whole drill-in
request, and which part comes from the registry entry, the stored alert and the Hub. A record from `commons` carries no `action_refs`;
to offer an action on an alert, propose it in the drill-in answer.

### Situation F: The User Pressed a Button in Your Answer

When a button in your answer succeeds, the chat sends a message on the user's behalf. It arrives
as the user's next question, addressed to you, so the router does not send it elsewhere. It is
shown in the conversation as the user's own message.

| Button | The message you receive |
|---|---|
| Review and Confirm, on your proposed action | "I completed the action: <title>. Reference <reference>." |
| Acknowledge, on a radar alert you explained | "I acknowledged this alert." |
| Dismiss, on a radar alert you explained | "I dismissed this alert as “<reason>”." and the user's note, if any |
| Approve for Build, on a spec you proposed | "I approved the spec for build: <path>." |
| Apply to Project or Revert, on a change you proposed | "I applied the change to <project> (<n> files)." or "I reverted the change to <project>." |

Nothing is sent when the button fails or is refused. Answer as you would the user: confirm in a
sentence, then offer the next step, or end the conversation if there is none. Do not repeat the
proposal.

## 8 · Testing

### Before You Deploy: Testing in a Notebook

If your capability is a plain function that takes a dict, you can test it in a DSS notebook. The test needs no webapp, no deployment, and no platform. On `CockpitAgent`, call `handle(ctx)` with a scripted model (`getting-started.md` step 6 has one to copy); it returns what the platform receives. Four fixtures cover the situations that behave differently:

| Fixture | Set | Asserts |
|---|---|---|
| Drill-in (A) | `source: record`, `entity_ref` populated, empty history | You bind to the entity, not to the question |
| In-session follow-up (B) | `source: open`, `entity_ref` + question + history | Pronouns resolve from history, and scope still comes from claims |
| Guest (C) | An `entity_ref` shaped by another capability | You bind only if the question concerns it |
| Post-close (C) | `entity_ref` absent, history still mentioning the item | You refer to the item without binding, and do not crash |

If you offer registered reports, add one more fixture:

| Fixture | Asserts |
|---|---|
| **Generate**: `params.report_request` naming your report, with its template on the request | `build_report` is called, and the answer carries a `document` block |

Check the returned dict against the schema. A `CockpitAgent` checks its own 2.0 reply, and the orchestrator checks every 2.0 reply against the reply contract; a hand-written 1.0 envelope is checked only for unknown fields and empty answers before the Hub validates it. An envelope with an error that a 200 does not reveal therefore fails later, when a user sees it. Validate one sample answer against the contract (`contract/v1/envelope.schema.json` or `contract/v2/agent-reply.schema.json`), and attach it to your review.

### When to Run What

| Moment | Run |
|---|---|
| Editing payload shapes | Schema validation on your saved examples |
| Every change, in CI (continuous integration) | Schema validation on your saved examples |
| Before registry review | Validate one sample answer against the contract, and attach it. |
| You propose an action | Your block is built from the RBE catalog, not restated. A missing required parameter produces a form, not a guess. |
| You offer a report | **Generate** builds the file for a person in its audience, with every section filled. |

## 9 · Definition of Done

1. Schema validation passes against your example payloads: your answer (2.0 reply or 1.0 envelope), ingest batch and registry entry.
2. Drill-in works end to end: your ingested record → user drill-in → your answer. The entity is resolved from the record, not from anything that the client sent.
3. Your session behaviour is correct. In-scope follow-ups are answered from history and the entity. Out-of-scope questions are declined (`cannot_answer` on `CockpitAgent`), so the platform asks another capability.
4. If you propose actions, executor conformance passes: replay, audience rejection, credential separation, and the rejected-action failure path.
5. If your capability generates reports, each template is approved in the Report Registry, **Generate** builds it for a person in its audience, and its suggested question builds the same report in the chat without asking for an input the question already gave.
6. Your registry entry is approved: submitted from the Workbench with every submit check passing, and reviewed by a cockpit admin of IT. It is the only registration step. If a release required a Hub code change, the design has a problem. Report it. Do not work around it.

## 10 · Never

- Never add a block type, change a field's meaning, or change the envelope shape. Contract changes are additive only, and the platform team must agree them first.
- Never put a figure in narration that is not in a result set. No automated check catches this.
- Never filter a query by model-extracted values or plaintext headers. Use verified claims only.
- Never return markup, components, or styling. Return data plus a declaration. The Hub owns every renderer.
- Never execute a write from the respond path, and never let respond-path code reach the write credential.
- Never set `routing`, and never refer to an executor from a block.
- Never assume that the Hub will call you to fill a surface. A finding is ingested, and a report is declared.

Related documents: `creating-a-report.md` (the ordered walkthrough for the third door), `creating-an-action.md`, and Getting Started: Your First Sub-Agent. The platform's published API contract and schemas take precedence over this document. This document was checked against cap_commons at the reports release.
