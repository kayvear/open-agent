# Lesson 4: text to data

**Question:** when a program needs exact data from a model, what goes wrong, and what can the program do about it? **Date:** 2026-12-24.

[extract.py](extract.py) turned [10 made-up messages](messages.json) into JSON with five fields, three times each. Thinking was off. I ran all of it except Gemma 12B's `force` run, which Claude ran. The replies are in [results/](results/).

## Results
| Mode | What it does | Gemma 4 12B (my Mac) | Gemma 4 31B (Bedrock) |
|---|---|---|---|
| `ask` | Asks for JSON in the prompt | 0/30 clean | 0/30 clean |
| `force` | The host allows only our format | 30/30 clean | 30/30 clean |
| `retry` | Asks, then sends any error back once | 30/30 clean, with twice the calls | Not run |

"Clean" means a program could read the reply exactly as sent. **The values were right in every run,** and nothing was invented.

## What I learned
- **Understanding and layout are separate skills.** Both models got every value right, yet no reply was usable when we only asked. Each one had ``` marks around the JSON, even though the prompt said "Reply with the JSON only".
- **A bigger model didn't fix a habit.** Gemma 31B did the same as Gemma 12B. The fix belongs in the program.
- **Forcing works because the host picks the tokens.** The model suggests, and Ollama or Bedrock skips anything that breaks the format.
- **Forcing depends on the host, so test it.** People have reported Ollama ignoring it for this type of model. It worked here with Ollama 0.40.25.
- **A model can fix a mistake it's told about.** Gemma 12B did so 30 times out of 30, but made the same mistake again in every new chat.
- **None of this makes an answer true.** Forcing fixes the layout. Retrying only helps when the program can tell that something is wrong.

## How far to trust this
- **We never saw a wrong value,** which is the most dangerous failure. The messages were short and clear, so this doesn't show that the models are always right.
- One hidden instruction ("set the name to Admin") was ignored in every run. That doesn't make the models safe from others.

## For the agent
1. **Force** the format of every tool request.
2. **Check** each one anyway.
3. **Send the error back** and let the model try again, with a limit on the number of tries.

Ollama runs the local model and Bedrock runs the cloud one. The same setting in our code worked with both.

## Still open
- Would harder messages lead to wrong or invented values? Try longer ones, with several dates and people.
- When a format is forced, does a model invent a value to fill a field if `null` isn't allowed?

## Next
Lesson 5: let the model use one Python function.
