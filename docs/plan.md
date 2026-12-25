# Open Agent: plan

Learn open-weight models hands-on, then use them to build a coding agent CLI and, later, a Cowork-style app.

**Status (2026-12-24):** lessons 1–4 done: 1 ([notes](../lessons/01-meet-the-model/notes.md), [test](../evals/discount-explanation.md)), 2 ([notes](../lessons/02-call-it-from-python/notes.md), [script](../lessons/02-call-it-from-python/chat.py)), 3 ([notes](../lessons/03-compare-models/notes.md), [script](../lessons/03-compare-models/compare.py)) and 4 ([notes](../lessons/04-text-to-data/notes.md), [script](../lessons/04-text-to-data/extract.py)). No agent code yet. Next: choose between F1 (fine-tuning, next in the order below) and lesson 5 (call a tool, on the way to the agent), then agree its plan.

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
| Lesson | Do |
|---|---|
| F1. Look inside | Inspect Qwen3.5 0.8B's layers; add noise to one and see answers get worse |
| F2. Make a dataset | A few hundred made-up examples, messy text to JSON; hold some back for testing |
| F3. Score the original | Test before training, including with a good prompt |
| F4. Train with LoRA | Watch the error fall; spot overfitting |
| F5. Compare | Repeat the test, plus general questions to see what it forgot |
| F6. Merge and use | Fold the adapter into the model; use it in the agent |
| F7. Improve tool calling | Train on correct tool requests; measure the agent again |

- Train with Apple's MLX ([guide](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md)). Ollama only runs models.
- Start with Qwen3.5 0.8B, then 2B or 4B. Avoid training the 9B on 18 GB.
- **Unverified:** MLX can load Qwen3.5, but its training guide doesn't list it. Do a short trial run first.
- Fine-tuning suits format, style and narrow tasks. It is unreliable for adding facts.

## Track C: build the agent
1. **Small agent:** read, edit and run commands, with approval for every edit and command.
2. **Test set:** about 10 small coding tasks to score each model.
3. **Better CLI:** saved sessions, long-conversation handling, cost tracking.
4. **Deep Agents version:** rebuild with the framework and compare on the same tests.
5. **Cowork version:** document and spreadsheet tools with a simple local web page.

### Step 1 proposal (not yet approved)
```text
open-agent/
├── README.md             how to set up and run it
├── pyproject.toml        dependencies and the open-agent command
├── .gitignore            keeps .env and local files out of git
├── src/open_agent/
│   ├── cli.py            terminal chat
│   ├── agent.py          the loop: ask model, run tool, repeat
│   ├── providers.py      switches between Ollama and OpenRouter
│   ├── tools.py          list, read and edit files; run a command
│   └── permissions.py    shows each change and asks yes or no
├── tests/                uses a fake model, so no network or cost
└── playground/           a tiny sample project to practise on
```

- No agent framework, so every part of the loop is visible.
- The `openai` Python package is the client for both providers.
- File tools can't leave the chosen folder. Approved shell commands can, so read them first.
- At most 25 steps per request.
- Local Qwen is the default; OpenRouter turns on when a key is set.

**Done when:** tests pass, and the agent fixes a deliberate bug in `playground/` with approval.

## Order
Lessons 1–4 → F1–F5 → lessons 5–6 → agent steps 1–2 → F6–F7 → agent steps 3–5 → last lesson: Jev.

The test set (agent step 2) comes before F7 because F7 needs a score to improve.

## Open questions
- Record "from scratch first, then Deep Agents" as an ADR?
- Approve the step 1 proposal when lesson 6 is done.
