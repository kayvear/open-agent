# Open Agent

A hands-on project that experiments with open-weight models and uses them to build a small coding agent. It covers prompting, tool use, fine-tuning, memory and model comparisons. See the [plan and results](docs/plan.md).

**Guides**
- [How an open-weight model works](docs/how-models-work.md): weights, tokens, layers and fine-tuning
- [Which model for which job](docs/model-guide.md)
- [Choosing a model](docs/choosing-a-model.md): open or closed, small or large, where it runs, and when to tune

**The agent** can list, read and edit files in one folder, and run commands. It shows you every edit and command, and asks first.

## Set up
1. Install [uv](https://docs.astral.sh/uv/).
2. For the cloud models, copy `.env.example` to `.env` and put your OpenRouter key in it.
3. For the local model, install Ollama and run `ollama pull gemma4:12b`.

## Run
From this folder, using the practice project:

```bash
uv run --env-file .env open-agent playground
```

Add `--model` to choose another model. Each run is a new chat.

| Name | Model | Where |
|---|---|---|
| `gemma31` (default) | Gemma 4 31B | Cloud |
| `gemma12` | Gemma 4 12B | This machine |
| `ergo` | Ergo 1.0 | Cloud, and costs much more |

With a cloud model, any file the agent reads is sent to OpenRouter and Amazon Bedrock. Use `gemma12` for private code. It doesn't need `--env-file .env`.

The file tools can't read or edit anything outside the folder you give it, or any `.env` file. **Commands can do both once you say yes, so read each one first.** They don't receive your OpenRouter key, they stop after 60 seconds, and their output goes to the model. Other private files inside the folder can be read, so keep them out.

## Test
### Score a model
Five small coding tasks, each on a fresh copy. You approve every edit and command, and hidden checks score the result.

```bash
uv run --env-file .env evals/coding/run.py
```

Add `--model ergo` to change the model, or task numbers such as `3 4` to run only some. Results are saved in `evals/coding/results/`.

### Test the agent itself
```bash
uv run pytest
```

The tests use a fake model, so they are free and work offline. The playground has its own test, which fails on purpose: fixing it is the agent's first job.
