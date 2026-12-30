# LangGraph and its suite: a background read

**Question:** should LangGraph join the [plan](plan.md)? **Checked:** 2026-12-29. **Read time:** about 15 minutes; section 1 is enough to decide.

I read documentation, package pages and source code. I didn't install or run anything. "The makers say" marks a claim from LangChain, the company behind the suite.

## 1. Summary

**What it is.** LangGraph is a free Python library for running agents as a set of steps. Think of a board game: the board shows the allowed moves, and the game can be put away and picked up later. Its main value is saving progress after each step and pausing for a person.

**What it isn't.** It isn't a model, and it doesn't make a model smarter. It doesn't write your prompts or tools either.

**Is it worth learning for this project?** A small part, later. Your agent already has the loop, the tool checks and the approval. LangGraph would mainly add saved sessions and pauses that survive closing the program. The first is a small job in plain Python, and you don't need the second yet.

**Recommendation: not yet, then only this part.**
- Keep your own loop through the Cognee deep dive, the memory choice, running commands, and the test set.
- Then do **two short LangGraph sessions just before agent step 4**, the Deep Agents version. Deep Agents is built on LangGraph, so they explain what is underneath it.
- Skip LangMem, the hosted products and multi-agent designs for now.

**Why wait for the test set?** Without scores, you couldn't tell whether a framework helped or only moved the code around.

**Two things to know before trying it with your models:**
1. LangChain's Ollama connector has an open bug, reported with Gemma 4 12B: the model isn't told which tool a result came from. Section 4 has a way around it.
2. Restricting OpenRouter to Amazon Bedrock looks supported, but nobody has tested it with your setup.

## 2. What is in the suite

Think of a car. LangGraph is the engine and gearbox. LangChain is the standard set of parts. Deep Agents is a finished car. LangSmith is the garage with the diagnostic screen, free for light use and paid beyond that.

```text
Deep Agents   a ready-made agent: file tools, sub-agents, context handling
    ↓ built on
LangChain     a standard agent loop, plus connectors to models and tools
    ↓ built on
LangGraph     runs steps, saves progress, pauses, streams

LangSmith     separate: records runs, scores them, hosts agents
```

### The free libraries

All are MIT licensed, run on your Mac, and need no account.

| Piece | What it does | Version (release date) |
|---|---|---|
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/overview.md) | Runs an agent as connected steps | [1.3.6](https://pypi.org/project/langgraph/) (2026-12-22) |
| [LangChain](https://docs.langchain.com/oss/python/langchain/overview.md) | Ready-made agent loop (`create_agent`) and model connectors | [1.7.1](https://pypi.org/project/langchain/) (2026-12-21) |
| [Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview.md) | Full agent: file tools, sub-agents, summaries of long chats | [0.7.58](https://pypi.org/project/deepagents/) (2026-12-27) |
| [Deep Agents Code](https://docs.langchain.com/oss/deepagents/code/overview.md) | A finished terminal coding agent, built on Deep Agents | [0.2.30](https://pypi.org/project/deepagents-code/) (2026-12-23) |
| [LangMem](https://langchain-ai.github.io/langmem/) | Pulls facts out of chats and stores them | [0.0.30](https://pypi.org/project/langmem/) (2025-10-27) |

You can use LangGraph without LangChain's agent or connectors. It still installs `langchain-core`, which in turn installs the LangSmith client. That client stays quiet unless tracing is turned on.

### The commercial side: LangSmith

LangSmith records and scores agent runs, and is now also the name for the whole commercial platform. Using the cloud version needs an account and sends data to LangChain.

| Piece | What it does | Cost on the [price page](https://www.langchain.com/pricing) |
|---|---|---|
| [Tracing](https://docs.langchain.com/langsmith/observability.md) and evaluation | Records each step, and scores runs | Free for one person up to 5,000 recorded runs a month, then pay as you go |
| [Agent Server](https://docs.langchain.com/langsmith/deploy-overview.md) | Hosts agents online | Cloud needs Plus: $39 per person per month. One small server is included |
| [Studio](https://docs.langchain.com/langsmith/studio.md) | A web page that draws your graph and lets you step through it | Free |
| [Managed Agents](https://docs.langchain.com/langsmith/python/managed-agents-overview.md) (beta) | Runs Deep Agents for you | Free for new users until 12/31, according to the page; later price not found |
| [Fleet](https://docs.langchain.com/langsmith/fleet/index.md) | Builds agents without code | Small monthly allowance, then usage |
| [Engine](https://docs.langchain.com/langsmith/engine.md) | Reads recorded runs and suggests fixes | About $7–45 per run |

There are also paid sandboxes (safe places to run code) and a gateway for model calls. None of it is needed for your project.

**Names to watch for in older articles:**
- The hosted product used to be called LangGraph Platform. The docs now call it **LangSmith Agent Server**.
- Managed Agents, Fleet, Engine and Deep Agents Code may not appear in them at all.
- LangMem still exists, but its last release was 14 months ago. Its code repository still gets small maintenance changes. Current documentation points to LangGraph's own stores and Deep Agents' memory files instead.

### What leaves your Mac

| You use | What is sent |
|---|---|
| LangGraph with Ollama, tracing off | Nothing to LangChain, as far as I can tell from the docs |
| LangGraph with OpenRouter | The same as today: chat and files go to OpenRouter and Bedrock |
| LangSmith cloud tracing | Prompts, file contents and replies also go to LangSmith. Normal recordings are kept 14 days |
| `langgraph dev`, the local test server | A usage event per command. Turn it off with `LANGGRAPH_CLI_NO_ANALYTICS=1` |
| Studio with a local server | The makers say your data stays between your browser and your Mac |

If you try it, set `LANGSMITH_TRACING=false` first. The docs disagree about Studio: the [data page](https://docs.langchain.com/langsmith/telemetry-and-local-data.md) says it works without an account, but the [Studio guide](https://docs.langchain.com/oss/python/langgraph/studio.md) asks for an account and key. The [server behind `langgraph dev`](https://pypi.org/project/langgraph-api/) also has a more restrictive licence (Elastic 2.0). You can skip all three.

## 3. The core ideas, next to your own agent

| Idea | In your agent today | What LangGraph adds |
|---|---|---|
| State | `self.messages`, a list | Named fields, with rules for updating each |
| Nodes and edges | Lines inside `run()` | Separate steps with drawn connections |
| Saving progress | None | A save after every step |
| Approval | `input()` waits for y or n | A pause that can last for days |
| Memory | None yet | A place to keep facts between chats |
| Streaming | A line per step, through `say` | Live words and step updates |
| Several agents | None | One graph used inside another |

### State
**Like** the shared whiteboard in a workshop. Everyone reads it, and everyone adds to it.

[State](https://docs.langchain.com/oss/python/langgraph/graph-api-state.md) is the data passed from step to step. Each field can have a rule, such as "add to the list" rather than "replace it".

**Yours:** `self.messages` in [agent.py](../src/open_agent/agent.py) is your state. One list is enough for now.

### Nodes and edges
**Like** stations in a kitchen, and the paths between them.

A node is a function that does one job. An edge says what comes next. A conditional edge chooses: "if the model asked for a tool, go to tools; otherwise finish".

**Yours:** you have the same graph, written as a `while` loop:

```text
start → ask model → tool requested? ── yes → check and run tool ─┐
            ↑                └── no → finish                     │
            └────────────────────────────────────────────────────┘
```

The loop is easier to read at this size. Drawing it helps when there are many branches.

**Watch out:** your agent stops at 25 steps and asks. LangGraph's [default limit](https://docs.langchain.com/oss/python/langgraph/graph-api.md) is 10,007 steps, and then it raises an error. You would set your own. Asking the model and running a tool count as two steps, so your 25 is roughly 50 there.

### Saving progress
**Like** a save point in a game.

A [checkpointer](https://docs.langchain.com/oss/python/langgraph/checkpointers.md) stores the state after each step, under a chat ID. You can stop, restart and continue. You can also go back to an earlier save. A version that uses SQLite, a database in one local file, suits a Mac.

**Yours:** missing. Closing the program loses the chat. Saving `self.messages` to a file after each step would cover most of it, but you would have to handle a crash halfway through a tool yourself.

**Watch out:**
- Going back restores the chat, **not your project files**. An edit stays made. Git is still your undo.
- The save file holds everything the agent read, unencrypted by default. Keep it out of git.

### Pausing for approval
**Like** leaving a form on someone's desk. Work stops until they sign, even if that is tomorrow.

Calling [`interrupt()`](https://docs.langchain.com/oss/python/langgraph/interrupts.md) saves the state and stops. Your answer starts it again later, even after a restart.

**Yours:** `approve_edit` shows the change and waits. For one person at one terminal, that is simpler and does the job. The difference matters when the approver is elsewhere, such as in the web page planned for step 5.

**Watch out, because this one could bite you.** After a pause, LangGraph runs the whole node **again from the top**. Your loop handles several tool requests in one go. If you copied that into one node, approving a second command would run the first one twice. The fix is one tool request per node, with nothing risky before the pause.

### Memory
**Like** a notebook (this chat) and a filing cabinet (every chat).

The notebook is the saved state. The cabinet is a [store](https://docs.langchain.com/oss/python/langgraph/stores.md), where you save small records and look them up, optionally by meaning.

**Yours:** missing in the agent, but lesson 8 tested the important part. A store gives you a place to keep facts. It doesn't solve your real problem: **finding every page that matters, and noticing an old rule**. Search in lesson 8 had the same limits.

**LangMem** adds a model that decides what to save from a chat. Your focus is what a business knows, not remembering chats, so it is a poor match. **Deep Agents** instead keeps memory [as files](https://docs.langchain.com/oss/python/deepagents/memory.md) that the agent reads and edits, which is close to your M1 pages.

### Streaming
**Like** watching a cook work, rather than waiting for the plate.

[Streaming](https://docs.langchain.com/oss/python/langgraph/streaming.md) shows words as they are written, or each step as it finishes.

**Yours:** you show each step, but not words as they arrive. The `openai` client can stream words without LangGraph. That fits step 3, the better CLI.

### Several agents
**Like** a manager who hands jobs to specialists.

A graph can be a node inside another graph. A helper can then read 20 files and return one short summary.

**Yours:** missing, and not needed. Even the [makers' guide](https://docs.langchain.com/oss/python/langchain/multi-agent/index.md) says one agent with the right tools and prompt can often do as well.

## 4. Would it work with your models?

A LangGraph node is ordinary Python, so there are two routes:

- **Route A: keep your `openai` client.** Call it inside a node, using your existing [providers.py](../src/open_agent/providers.py). Your Bedrock and thinking-off settings stay exactly as they are.
- **Route B: use LangChain's connectors.** Deep Agents needs this route, because it expects a LangChain model.

**Use Route A for the two learning sessions.** It removes most of the unknowns below.

| Setup | Documented or seen in the code | Not verified |
|---|---|---|
| Gemma 31B, OpenRouter | [Bedrock's listing](https://openrouter.ai/google/gemma-4-31b-it) for this model includes tool use, at $0.14 in and $0.40 out per million tokens | How well it does inside LangGraph or Deep Agents |
| Bedrock only | The [OpenRouter connector](https://docs.langchain.com/oss/python/integrations/chat/openrouter.md) has `openrouter_provider={"only": [...]}`, and its code passes this on unchanged. It is marked beta | That `amazon-bedrock` holds on every call. Check the provider named in each reply |
| Thinking off, OpenRouter | The connector documents `reasoning={"effort": "none"}` | Whether that matches your `{"enabled": False}` setting |
| Ergo | The connector's code returns `reasoning_details`, which your agent also has to do | Any real run |
| Gemma 12B, Ollama | The [Ollama connector](https://docs.langchain.com/oss/python/integrations/chat/ollama.md) supports tools, and `reasoning=False` turns thinking off | Quality and speed in 18 GB with a larger prompt |

### Known problems
- **Tool results lose their name.** With `ChatOllama`, each result reaches the model without saying which tool produced it. The [report](https://github.com/langchain-ai/langchain/issues/41085) used Gemma 4 12B. It is still open, and I saw no fix in the main code today. Route A doesn't use this connector.
- **Gemma may stop thinking with a long prompt and complex tools.** This was [reported](https://github.com/langchain-ai/langchain/issues/36569) with Gemma 4 26B through Deep Agents, and one person saw it with 31B through OpenRouter. It was closed as a likely model or Ollama issue. You run with thinking off, so it matters only if you turn it on.
- **Context may be small on your Mac.** Ollama's [defaults](https://docs.ollama.com/context-length.md) give 4,000 tokens with under 24 GB of graphics memory, and suggest at least 64,000 for agents. That is likely too much for 18 GB. I couldn't confirm your current setting, because no model was loaded. **This could affect your own agent too.**
- **Gemma isn't on Deep Agents' lists.** The makers' [suggested models](https://docs.langchain.com/oss/python/deepagents/models.md) and test results include other open-weight models, but not Gemma. A poor score at step 4 might be the model, not the framework.

## 5. Downsides, and when a plain loop is better

**Honest downsides**
- **More to learn.** State rules, checkpoints and re-running nodes are new ideas, and none of them are about coding agents.
- **Harder to see inside.** Your whole package is about 400 lines, and you can read all of it. With a framework, some behaviour lives in someone else's code.
- **It changes often.** By my count, LangGraph had 49 full releases in 2026 and Deep Agents had 106. LangGraph promises no breaking changes before 2.0. Deep Agents is still below 1.0.
- **Old tutorials mislead.** For example, `create_react_agent` is [deprecated](https://docs.langchain.com/oss/python/releases/langgraph-v1.md), yet LangMem's own front page still uses it.
- **More to keep updated.** LangGraph's [security page](https://github.com/langchain-ai/langgraph/security/advisories) lists 14 problems since October 2025, several in the save-progress code. All list fixed versions.
- **A pull towards the paid platform.** Many guides lead to LangSmith. You can ignore it, but you have to notice.

**What others say.** Anthropic, which sells a competing agent toolkit, [advises](https://www.anthropic.com/engineering/building-effective-agents) starting with direct model calls, and understanding the code under any framework you use. A [LangChain post](https://www.langchain.com/blog/how-to-think-about-agent-frameworks) by Harrison Chase says the hard part is giving the model the right context, and that ready-made agent designs can get in the way. It presents LangGraph as the low-level answer to that. Lesson 8 points the same way: the misses were about finding the right pages.

| A plain loop is better when | LangGraph earns its place when |
|---|---|
| One person uses it at one terminal | Approval may come hours later, or from someone else |
| Jobs take minutes | Jobs take hours and must survive a crash |
| There is one path: ask, check, run, repeat | There are many branches or parallel steps |
| You want to see everything | A team needs one shared structure |

Today, your agent is entirely in the left column.

**Main alternatives**
| Name | In a few words |
|---|---|
| [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) | A light agent loop with handoffs |
| [Pydantic AI](https://pydantic.dev/docs/ai/overview/) | Typed agents. You already use Pydantic for tool checks |
| [smolagents](https://huggingface.co/docs/smolagents/index) | Small, and close to open-weight models |
| [Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) | The closest rival to Deep Agents, built around Claude |
| [Temporal](https://temporal.io/) | Saves and resumes long jobs of any kind, not only agents |

I checked that these are current, but didn't compare them in depth.

## 6. Where it could go in the plan

| Option | What you do | Replaces | Delays |
|---|---|---|---|
| **A. Skip it** | Keep the plan. Meet LangGraph only through Deep Agents at step 4 | Nothing | Nothing |
| **B. Two sessions before step 4** (recommended) | Learn the parts under Deep Agents, then do step 4 as planned | Nothing | Steps 4 and 5, and Jev, by two sessions |
| **C. Rebuild now** | Move your agent to LangGraph before running commands | The hand-written loop, and saved sessions in step 3 | Running commands, the test set and everything after |

**Why B**
- It keeps your decision to build your own loop first, so you understand what a framework does.
- Your own `run_command` and saved sessions will exist by then, so you can compare like with like.
- It stays small, and you can stop after the first session.

**Why not C:** the agent can't run commands yet. A rewrite would delay the most useful missing piece, with no scores to show whether it helped.

**When A is better:** if you are short on time when step 4 arrives. Deep Agents works without knowing LangGraph.

**Change your mind earlier if** you need approvals from another device, or jobs that run for hours.

**Suggested plan changes**, if you choose B:
1. In Track C, add before step 4: "3b. LangGraph basics: two sessions. Rebuild the loop as a graph, then add saving and approval."
2. In Order, change "agent steps 3–5" to "agent step 3 → LangGraph basics → agent steps 4–5".
3. In Track D, mark LangMem as "looked at, not a match: it remembers chats, and its last release was October 2025".
4. In step 4, note that Gemma 12B needs the Ollama bug checked first.

Choosing B or C is a design decision, so it's worth deciding whether to record it as an ADR.

## 7. A short learning path

This is for Option B. Use made-up data, the playground project and tracing off.

| Session | Goal | Build | Teaches |
|---|---|---|---|
| **1. The loop as a graph** | See your own loop in LangGraph's shape | Two nodes, "ask model" and "run tool", with one choice between them. Reuse your tools. Start with your fake model, then try Gemma 31B by Route A | State, nodes, edges and the step limit |
| **2. Stop and continue** | See what saving and pausing really give you | Add a SQLite save file and approval for commands. Close the program during a question, reopen it and answer. Then put two commands in one node on purpose, and watch the first run twice | Checkpoints, chat IDs, `interrupt()` and the re-run trap |
| **3. Deep Agents** (already step 4) | Decide which agent to keep | The same agent in Deep Agents, scored on your test set | What a ready-made agent adds, hides and costs in tokens |

**After session 2, ask:** did it remove code I found hard to write? If not, stop there.

**For session 3:**
- Before the full test set, run one task and compare the tokens in the first call with your agent's. Deep Agents adds its own instructions and tools.
- Turn on approval for edits and commands. The docs warn that its [local shell](https://docs.langchain.com/oss/python/deepagents/backends.md) gives unrestricted access to your Mac, including `.env` files. Its [file permission rules](https://docs.langchain.com/oss/python/deepagents/permissions.md) don't cover shell commands.

## 8. Sources, and what I couldn't confirm

All checked on 2026-12-29. The makers' own pages describe features well, but aren't neutral about whether you need them.

**From the makers**
- How the pieces fit: [frameworks, runtimes and harnesses](https://docs.langchain.com/oss/python/concepts/products.md), [persistence](https://docs.langchain.com/oss/python/langgraph/persistence.md), [version policy](https://docs.langchain.com/oss/python/versioning.md)
- LangSmith: [prices](https://www.langchain.com/pricing), [telemetry and local data](https://docs.langchain.com/langsmith/telemetry-and-local-data.md), [running the server yourself](https://docs.langchain.com/langsmith/deploy-standalone-server.md)
- Code: [LangGraph](https://github.com/langchain-ai/langgraph), [LangChain](https://github.com/langchain-ai/langchain), [Deep Agents](https://github.com/langchain-ai/deepagents), [LangMem](https://github.com/langchain-ai/langmem)
- Connectors: [OpenRouter code](https://github.com/langchain-ai/langchain/blob/master/libs/partners/openrouter/langchain_openrouter/chat_models.py), [Ollama code](https://github.com/langchain-ai/langchain/blob/master/libs/partners/ollama/langchain_ollama/chat_models.py)

**From others**
- [OpenRouter provider settings](https://openrouter.ai/docs/guides/routing/provider-selection), [Ollama context length](https://docs.ollama.com/context-length.md), and Anthropic's advice in section 5
- Versions, dates and licences came from PyPI, linked in section 2.

**My own reasoning, not a source:** the double-run example applied to your loop, the "about 50 steps" figure, and that going back doesn't undo file edits. The first follows directly from the documented re-run rule.

**Couldn't confirm**
- Any behaviour with your models, because I ran nothing.
- The price per extra recorded run, and what Managed Agents costs after the free period.
- Whether Studio works without an account.
- How many tokens Deep Agents adds to each call.
- The makers' [benchmark results](https://docs.langchain.com/oss/python/deepagents/benchmarks.md) for Deep Agents. They ran the tests themselves, and Gemma wasn't included.

**Questions for you**
1. Do you want LangGraph for this agent, or because it's useful to know for work? If it's for work, Option B could come sooner.
2. Will the step 5 web page need approvals from another device? That is the strongest reason to use LangGraph.
3. What context length does Ollama give Gemma 12B? While it is loaded, `ollama ps` shows it. This is worth checking for your own agent, whatever you decide here.
