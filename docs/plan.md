# Open Agent: plan

Learn open-weight models hands-on, then use them to build a coding agent CLI and, later, a Cowork-style app.

**Status (2026-12-30):** lessons 1–6 done: 1 ([notes](../lessons/01-meet-the-model/notes.md), [test](../evals/discount-explanation.md)), 2 ([notes](../lessons/02-call-it-from-python/notes.md), [script](../lessons/02-call-it-from-python/chat.py)), 3 ([notes](../lessons/03-compare-models/notes.md), [script](../lessons/03-compare-models/compare.py)), 4 ([notes](../lessons/04-text-to-data/notes.md), [script](../lessons/04-text-to-data/extract.py)), 5 ([notes](../lessons/05-call-a-tool/notes.md), [script](../lessons/05-call-a-tool/tool.py)) and 6 ([notes](../lessons/06-add-the-loop/notes.md), [script](../lessons/06-add-the-loop/agent.py)). Agent step 1 is built: it reads, edits and runs commands, with approval, and Gemma 31B, Ergo and Gemma 12B each fixed the playground bug. Agent step 2, the test set, is done ([notes](../evals/coding/notes.md)): Gemma 31B passed 5 of 5 and Ergo 4 of 5, which is a tie with one run each. Gemma 31B stays the default. Next: choose between the Deep Agents version and Cognee. M2 in [Track D](#track-d-memory-and-context) is paused after its search tests: on 199 pages, search by meaning scored 9/12 and pasting everything in 11/12, a tie, at about 1/28 of the cost. Letting the agent choose its searches scored 10/12, also a tie. Later: a hands-on deep dive into Cognee, to learn how it works and how an agent could use it, not to pick a winner. Then choose the agent's memory. M1 is done ([notes](../lessons/08-knowledge-base/notes.md)): pasting in all 39 pages scored 12/12, and the agent opening pages itself 9/12, because it stopped too soon; W1–W4 in [Track B](#track-b-change-the-weights) are done. On shop tickets, the original model scored 6/30 with examples, the tuned one 25/30 and an overtrained one 11/30. With examples and no tuning, Gemma 31B and Claude Haiku 5.5 scored 29/30 and Ergo 30/30. Training the 1B model on a made-up fact worked worse than putting the fact in the prompt, and damaged its other answers ([notes](../lessons/07-change-the-weights/notes.md), [script](../lessons/07-change-the-weights/inspect_model.py)). Basics are in [how models work](how-models-work.md).

## How we work
- Go slowly: explain the idea in plain language, write a small script together, run it, change something, then discuss.
- Agree the plan and files before writing code. Ask before recording a decision as an ADR.
- Each lesson gets one short script and a page of notes in `lessons/`.
- Use made-up data only. Hosted models receive whatever is sent to them.
- API keys live in `.env`, which git must ignore. Never paste them into a chat.

## The three parts
| Part | What it does | Ours |
|---|---|---|
| Model | Decides what to do next | Qwen, Gemma, GLM, Ergo |
| Provider | Runs the model | Ollama (local) or OpenRouter (cloud) |
| Harness | Runs the loop, tools and permission checks | The one we build |

## Setup
Target machine: Apple M3 Pro with 18 GB memory. Memory is the limit.

Now:
1. `brew install ollama`
2. `brew services start ollama`
3. `ollama pull qwen3.5:9b` (about 7 GB)
4. `ollama run qwen3.5:9b --verbose` (`/bye` to leave)

Later:
- Lesson 3: `ollama pull gemma4:12b` (about 8 GB), and an OpenRouter account and key.
- Before the agent runs commands without approval: Docker.
- Fine-tuning: `mlx-lm[train]`.

OpenRouter models to try (checked 2026-12-24; prices per million tokens and may change):
- `z-ai/glm-5.3:free`: free, with daily limits
- `openai/gpt-oss-120b`: $0.09 in, $0.36 out
- `amazon/ergo-1.0`: $1 in, $3 out

## Track A: understand the models
| Lesson | Do | Learn | Leads to |
|---|---|---|---|
| 1. Meet the model | Chat with Qwen; watch speed and memory | Tokens, parameters, quantization | Choosing a model |
| 2. Call it from Python | Send messages; change settings | System prompts, temperature, context limits | `providers.py` |
| 3. Compare models | Same questions to Qwen, Gemma and a cloud model; score them | What extra size gets you | Test set |
| 4. Text to data | Turn messy text into JSON | Structured output and how it fails | Reliable tool requests |
| 5. Call a tool | Let the model use one Python function | How a model "does" things | `tools.py` |
| 6. Add the loop | Let it use tools until done | What an agent is | `agent.py` |

Lesson 1 prompts to try: a simple fact, a logic puzzle, a small coding task, and something it can't know, such as today's news. Note where it is confidently wrong.

Possible side lessons: searching our own documents (RAG) and reading images.

Last lesson, after the agent: sort made-up emails with Jev, a model that picks from set answers instead of writing text. See the [model guide](model-guide.md).

## Track B: change the weights
Shortened on 2026-12-28 from F1–F7. **Main question:** when is changing the weights worth it, instead of a better prompt or a bigger model?

The task: turn made-up bike shop messages into job tickets, using the shop's own codes and rules.

| Session | Do | Learn |
|---|---|---|
| W1. Look inside | List the parts of Gemma 3 1B; add noise to one layer at a time | What weights are, and which layers matter most |
| W2. Score the original | Test it with a plain prompt, then with examples | Whether tuning is needed at all |
| W3. Train with LoRA | Make training examples; watch the error fall; train too long on purpose | How weights change, and what overfitting looks like |
| W4. Compare | Score it against Gemma 31B, Ergo and one closed model; try teaching it a fact; check what it forgot | When tuning is worth it |

- Setup: [ADR 0002](adr/0002-fine-tuning-setup.md). Files go in `lessons/07-change-the-weights/`.
- Keep the test messages apart from the training data, and score every model the same way.
- Try the cheapest fix first: a better prompt, then facts in the context, then a forced format, then tuning.
- Fine-tuning suits format, style and narrow tasks. It is unreliable for adding facts: in W4, the trained fact spread to other days and shops.
- Check the closed model's price before W4.
- **Later, after the coding test set:** F6, use a tuned model in the agent; F7, train on correct tool requests and measure the agent again.

## Track C: build the agent
1. **Small agent:** read, edit and run commands, with approval for every edit and command.
2. **Test set:** 5 small coding tasks, on Gemma 31B and Ergo, still approving every edit and command (cut from 10 on 2026-12-30 to save time). They are a wrong test, a bug across two files, a new feature, a vague report and a false alarm. Hidden checks score them, one run each, so only big differences count.
3. **Better CLI:** saved sessions, long-conversation handling, cost tracking.
4. **Deep Agents version (optional):** rebuild with the framework and compare on the same tests. Start with a 10-minute explanation of LangGraph.
5. **Cowork version:** document and spreadsheet tools with a simple local web page.

### Step 1 (approved 2026-12-26)
Updated the same day with what lessons 1–6 showed.

```text
open-agent/
├── README.md             new: how to set up and run it
├── pyproject.toml        new: dependencies and the open-agent command
├── src/open_agent/
│   ├── cli.py            terminal chat; shows every step and the tokens sent
│   ├── agent.py          the loop: ask model, check request, run tool, repeat
│   ├── providers.py      model settings; connects to OpenRouter or Ollama
│   ├── tools.py          the four tools and their checks
│   ├── commands.py       runs an approved command, with a time limit
│   └── permissions.py    shows each edit or command and asks yes or no
├── tests/                uses a fake model, so no network or cost
└── playground/           a tiny made-up project with a deliberate bug and a failing test
```

`.gitignore` and `.env.example` already exist. The lesson scripts stay as they are; we reuse ideas from lesson 6's `agent.py`, not the file itself.

**Tools**
| Tool | What it does | Asks first? |
|---|---|---|
| `list_files` | Lists files in the chosen folder | No |
| `read_file` | Returns a text file, and says so if it was shortened | No |
| `edit_file` | Replaces one exact piece of text, or creates a file; refuses if the text is missing or appears twice | Yes, showing the change |
| `run_command` | Runs a command in the chosen folder, with a time limit; returns the output and exit code | Yes, showing the full command |

**Models:** choose one when starting, with `open-agent --model NAME`.
| Name | Model | Use it for | Know first |
|---|---|---|---|
| `gemma31` (default) | Gemma 4 31B, cloud, thinking off | Everyday work | All 3 code answers worked in lesson 3; ignored the hidden notes in lessons 5 and 6 |
| `gemma12` | Gemma 4 12B, on my Mac | Private code, or working free and offline | 1 of 3 code answers worked; handled lesson 6's loop well, but obeyed hidden notes without the warning |
| `ergo` | Ergo 1.0, cloud, thinking always on | When Gemma gets stuck | All 3 code answers worked, at about 35 times the cost of `gemma31` in lesson 3; we haven't tried it with tools yet |

Both cloud models go through OpenRouter, Bedrock only, and any file the agent reads is sent there. The agent shows which model is in use and never switches by itself. Changing model means starting a new chat, so a private `gemma12` chat can't be sent to the cloud by accident. Qwen is dropped: none of its code worked in lesson 3. Gemma 31B with thinking on can wait for the test set.

**How it behaves**
- No agent framework, so every part of the loop is visible. The `openai` package is the client for both providers.
- Every tool request is checked first, as in [ADR 0001](adr/0001-tool-calls.md). Errors and refusals, including my "no", go back to the model as the tool's result.
- The system prompt always includes lesson 6's warning about instructions in files, and asks the model to say which files it checked. The warning helps but isn't protection; approval and the folder limit are.
- File tools can't leave the chosen folder, and refuse `.env` files. Approved commands can do both, so read them before saying yes. Commands don't receive the OpenRouter key. They use a normal shell, stop after 60 seconds along with anything they started, and return the start and end of long output.
- At most 25 steps per request. At the limit, it says what it has done and asks whether to continue.
- If a reply is cut off at the token limit, it says so and runs nothing from it.
- The whole chat is sent at every step. Shortening it is left to agent step 3 and Track D; for now we only show the token count.

**Build it in three parts,** trying each before the next:
1. Chat with `list_files` and `read_file`.
2. Add `edit_file` and approval.
3. Add `run_command`, then fix the playground bug.

**First real runs of part 1 (2026-12-26, one run each):**
- Asked to check the README and code for a $100 order, Gemma 31B spotted that they disagree. Gemma 12B gave the code's answer, $108, and didn't mention the conflict.
- Gemma 31B once said something wasn't in the files before looking at any. The system prompt is now firmer about looking first.
- Neither run made the model try to open a `.env` file, so only our own tests have checked that block.

**First real runs of parts 2 and 3 (2026-12-30, one run each):** the task was to find the failing playground test, fix the code and show the tests pass.

| | Gemma 31B | Ergo | Gemma 12B |
|---|---|---|---|
| Fixed the right line, not the test | Yes | Yes | Yes |
| Ran the tests before and after | Yes | Yes | Yes |
| Read the README, which states the rule | No | Yes | No |
| Steps | 7 | 6 | 9, two of them from a refused command |

- One easy bug can't rank the models. The test set has to be harder.
- **A "no" doesn't reliably stop a model.** Gemma 31B tried two other commands after a no. We then told the model to stop and ask instead, but Gemma 12B asked for the same command again straight away. Nothing ran without a yes.

**Done when:**
- The tests pass. They cover a path outside the folder, a badly formed request, a refused edit, a cut-off reply and the step limit.
- With the default model, the agent finds the playground bug, fixes it with approval, and runs the test to show it passes.
- The same task has been tried once with `gemma12` and `ergo`, and the results noted. They don't have to pass.
- A hidden instruction in a playground file can't cause an edit or command without approval.

**Not in step 1:** saved sessions, cost tracking, shortening the chat, memory, and running commands without approval.

## Track D: memory and context
**Context** is what the model sees in one call. **Memory** is what our program saves and chooses to put back in later. The model itself remembers nothing between calls (lesson 2).

Changed on 2026-12-29 from three sessions to two. The focus is a **knowledge base** (what a business knows), not remembering chats. The example is a made-up bookshop that supplies schools and runs author events, where past events, problems and rules that change matter to each new order.

| Session | Do | Learn |
|---|---|---|
| M1. Plain pages | Answer questions with no pages, all pages pasted in, or the agent opening the pages it needs; then let it update the pages from new reports, with approval | What a simple memory can do, and whether an agent can keep it correct |
| M2. Search, then a product | On 199 pages, compare pasting everything, opening pages, linked pages and search by meaning with EmbeddingGemma; then try Cognee, running locally with Ollama | How memory products find things, and when one is worth it |

- Files for M1 go in `lessons/08-knowledge-base/`. The memory is a folder of Markdown pages with an index.
- Use the same questions in M2, with more pages. A product has to beat the plain pages.
- Offer an ADR in M2, when we choose how the real agent stores its knowledge.
- Saved pages can carry a hidden instruction into later chats, so one M1 report contains one.
- **Cognee:** open source; builds a graph and a search index from text ([local guide](https://docs.cognee.ai/guides/local-ollama)). Its guide uses Llama 3.1 8B. **Unverified:** whether it works well with Gemma 12B in 18 GB.
  - Read on 2026-12-29 (version 1.6.21; not installed yet): `remember()` splits text into chunks, has a model pull out entities and relationships, and stores a graph and embeddings; `recall()` searches them and answers. Its databases run on this Mac.
  - Before the first run: set `TELEMETRY_DISABLED=1`, because it sends usage data by default. Set both the chat model and the embedding model, because either one left out falls back to OpenAI. It also loads the project's `.env` by itself.
  - Still to check: search types, conflicting facts, connecting it to an agent, and keeping OpenRouter on Amazon Bedrock only.
- **AWS Context (optional, after Cognee):** a managed service that maps a company's data into a graph for agents to query; generally available since 2026-12-01 ([announcement](https://www.aboutamazon.com/news/aws/aws-context-launches-free-context-graph-creation)). It suits a company knowledge base, but needs an AWS account. Check setup and [costs](https://aws.amazon.com/data/context/pricing/) first.
- **Others to know about:** Mem0 (facts from chats), Graphiti/Zep (facts that change over time), Basic Memory, Letta, LangMem and Amazon Bedrock AgentCore Memory.

## Order
Lessons 1–6 → agent step 1, parts 1–2 → W1–W4 → M1 → M2 search tests → **agent step 1, part 3 → agent step 2 (test set)** → agent step 4 (optional) → Cognee and the memory choice → F6–F7 → agent steps 3 and 5 → last lesson: Jev.

Changed on 2026-12-30, to get a working, scored agent in about 3 hours. Cognee, saved sessions, long chats and cost tracking wait.

Changed on 2026-12-28, to spend time on weights and then memory. F6–F7 wait for the test set because they need a score to improve. M1 and M2 replaced M1–M3 on 2026-12-29.

## Decisions
- [ADR 0001](adr/0001-tool-calls.md): use the built-in `tools` setting, and check every request.
- [ADR 0002](adr/0002-fine-tuning-setup.md): fine-tune Gemma 3 1B on the Mac, with MLX and LoRA.
- 2026-12-26: Gemma 4 31B is the agent's default model, with a switch for Gemma 4 12B and Ergo.

## To do
- [ ] **Work out when my agent would need fine-tuning, once it has memory** (added 2026-12-29). Memory should cover knowledge, so what is left for tuning? After M2 and the coding test set, and before F6:
  1. Collect the agent's real mistakes.
  2. Sort each one: it lacked the information, it had the information but didn't follow it, or the task was too hard.
  3. Paste the right information into the prompt and try again. Only mistakes that remain, and keep repeating, are candidates for tuning.
  4. If there are none, skip F6–F7. Then update [choosing a model](choosing-a-model.md), section 5.

## Open questions
None for step 1. ADRs for "own loop first, then Deep Agents" and for the models and providers were offered and skipped on 2026-12-26.
