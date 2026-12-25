# Lesson 2: call it from Python

**Model:** `qwen3.5:9b` in Ollama, thinking off, on an Apple M3 Pro with 18 GB memory. **Date:** 2026-12-24.

**Script:** [chat.py](chat.py). Run one experiment at a time from the project folder:

```bash
uv run lessons/02-call-it-from-python/chat.py hello
```

The script uses the `openai` package, but only as a client. It talks to Ollama on this machine, not to OpenAI.

## What I learned
- **The model remembers nothing between calls.** The program resends the chat each time, and pays for those tokens each time.
- **The system prompt is just another message.** Its wording can decide whether the answer is right.
- **With thinking off, the model needs room to work before its verdict.** Asking for short working probably made it miss mistakes.
- **Temperature 0 makes answers repeatable, not correct.**
- **Trimmed messages are gone, and the model can't tell.** Which messages we keep matters more than how many.
- **Change one thing at a time, and check that the change was sent.** The tokens-in count showed when an edit hadn't been saved.

## Results

### `hello`: one message
| Run | Tokens in | Tokens out | Time |
|---|---|---|---|
| 1 | 19 | 101 | 7.7 s |
| 2 | 19 | 70 | 2.5 s |
| 3 | 19 | 48 | 5.9 s |

Runs 1 and 3 took about 4 seconds longer than their length explains. The likely cause is Ollama loading the model again after it had been idle. `ollama ps` shows when a model will be unloaded.

### `memory`: with and without the earlier messages
I changed the name to Sophie and ran it three times.

| What was sent | Tokens in | Knew the name |
|---|---|---|
| Question only | 17 | 0 of 3 |
| Whole chat | 39 | 3 of 3 |

### `system`: three system prompts
Each prompt was asked whether a faulty and a correct explanation of "20% off $180" were right. The faulty one has two mistakes: it says half is 10%, and that 90 × 2 = 36.

| System prompt | Runs | Caught the faulty one | Passed the correct one | Tokens out (faulty) |
|---|---|---|---|---|
| Plain | 5 | 0 of 5* | 5 of 5 | 165–1,200 |
| Pirate, one short sentence | 5 | 0 of 5 | 5 of 5 | 11–24 |
| Checker: work out each line, then give a verdict | 2 | 2 of 2 | 2 of 2 | 945–1,200 |
| Checker with "one sentence" added and "work it out yourself" lost by accident | 2 | 0 of 2 | 1 of 2 | 58–64 |
| Checker with "one sentence" added | 1 | 0 of 1 | 1 of 1 | 56 |

\* Once, it said "correct" first, then worked for 1,200 tokens and found that both steps were wrong. It contradicted its own opening, and wrongly called half "5%".

- The plain prompt usually said "Yes" first, then invented reasons to support it.
- The one-sentence limit is the likely cause of the last failure, but that is only one run.
- The original checker also passed the correct explanation. That answers lesson 1's open question for this example, in two runs.

### `temperature`: five runs at each setting
| Temperature | Names for a coffee shop on the moon |
|---|---|
| 0 | Lunar Roast, five times |
| 1 | Lunar Roast, Lunar Bean (twice), Lunar Brew & Bloom, Lunar Roast & Rise |

Every name started with "Lunar", so temperature 1 varied the likely answers but didn't find very different ones.

### `context`: find a secret word from the start of the chat
The chat has 22 messages before the question. The word is in the first one.

| Messages kept | Tokens in | Found the word |
|---|---|---|
| All 22 | 280 | Yes, in both runs |
| Last 6 | 97 | No, and it said so |
| First 2 and last 4 (my change) | 96 | Yes |

The last two rows cost almost the same. Only the choice of messages was different. The question also said "If you don't know, say so", which may be why it didn't guess.

## For the agent
- Always keep the system prompt and the original request. Trim or summarise the middle.
- Let the model work first, then ask for a short verdict.
- Try a low temperature for tool requests and code edits.
- Cap every reply, and check whether it was cut off.

## Still open
- Is the one-sentence limit really what broke the checker? Run that version more times.
- Would temperature 0 make the plain prompt give the same wrong answer every time?
- What is Qwen's real context limit in Ollama? `ollama ps` says 4,096 tokens, but in a test Claude ran, it recalled a word from the start of a 6,399-token chat.

## Next
Lesson 3: ask Qwen, Gemma and a cloud model the same questions, and score them.
