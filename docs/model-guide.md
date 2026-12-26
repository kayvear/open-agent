# Which model for which job

A personal reference for choosing smaller and open models. **Checked 2026-12-24.** Prices are US dollars per million tokens (in / out) on OpenRouter, and change often.

**Tried** means I've used it for this project. Everything else is based on what the maker or OpenRouter says, so test it before relying on it.

## Start with the job
1. **Can ordinary code do it?** Sums, dates, exact matches and fixed rules don't need a model.
2. **Is the answer one of a fixed set?** Use a decision model (Jev).
3. **Is it one narrow, repeated task?** Try a small specialist, such as OCR, translation or extraction.
4. **Is it writing, explaining or open-ended?** Use a general model, starting with a local one.
5. **Does it take many steps and tools?** Use a larger agent model.

Private data is a reason to stay local. Cloud models receive everything you send.

## Pick by use case
| Job | Example | Model to try | Where | Price | Tried |
|---|---|---|---|---|---|
| Classify, route, yes/no, score | Sort emails into billing, support or spam | **Jev 1.14** (TypeSafe) | Cloud | $0.042 / free | No |
| General chat, private drafts | Summarise a personal note | **Qwen3.5 9B** (Alibaba) | Local, 7.6 GB | Free | Lessons 1–3 |
| General chat, second opinion | Check another model's explanation | **Gemma 4 12B** (Google) | Local, 7.7 GB | Free | Lessons 1, 3 |
| Everyday cloud work, small coding tasks | Write and check a short function | **Gemma 4 31B** (Google) | Cloud | $0.14 / $0.40 on Bedrock | Lesson 3 |
| Read text from images and scans | Turn a receipt photo into text | **GLM-OCR** (Z.ai) | Local, 2.7 GB | Free | No |
| Search by meaning | Find the note about "late buses" without those words | **EmbeddingGemma** (Google) | Local, 0.6 GB | Free | No |
| Translate | Translate a message, with a fixed list of terms | **TranslateGemma 4B** (Google) | Local, 3.3 GB | Free | No |
| | Same, with 33 language pairs | **Hy-MT2 7B** (Tencent) | Cloud | $0.074 / $0.295 | No |
| Web page to structured data | Pull product details from HTML as JSON | **Schematron V2 Small** (Inference.net) | Cloud | $0.05 / $0.23 | No |
| Check content against a policy | Flag messages that break written rules | **gpt-oss-safeguard 20B** (OpenAI) | Cloud (14 GB is too tight locally) | $0.17 / $0.36 | No |
| Cheap all-rounder, images, coding agents | Everyday agent work | **DeepSeek V4.1 Flash** (DeepSeek) | Cloud | $0.02 / $0.10 | No |
| Long agent and software tasks | Fix a bug across several files | **Ergo 1.0** (Amazon) | Cloud | $1 / $3 | Lesson 3, small task only |
| Coding and long agent tasks, cheaper | Same tasks as Ergo | **Beam 1.0** (Reflection AI) | Cloud | $0.125 / $0.40 | No |

## Jev: decisions, not text
Jev isn't a chat model. You send it some information and one or more questions, and it returns typed answers with probabilities.

| Question type | Asks | Example |
|---|---|---|
| Choice | Which one of these? | Is this email billing, support or spam? |
| Noul | Is this true? | Does this email need a reply today? |
| Score | Where on this scale? | How urgent is it, from low to critical? |
| Box | Where in this image? | Where is the product in this photo? |

**You choose the options in advance, but there's no training step.** You describe them in the request, so they are easy to change.

**Good for:** email and ticket sorting, choosing which model or tool to use, ranking, and checking another model's answer.

**Not for:** writing replies, explaining its choice, arithmetic, counting or comparing dates. Irrelevant detail in the input can also make it less accurate.

**Use the probability.** For example, act automatically above a level you've tested, and ask a person below it. A typed answer always fits the format, but it can still be wrong.

**Combine it with other models.** Jev decides that an email is a billing question, code looks up the account, and a chat model drafts the reply.

In OpenRouter's own test, Jev sorted 1,000 support tickets for about $0.02, against $0.09 for a small chat model and $2.88 for a large one. The tests were small, and OpenRouter sells access to all three.

It uses a different API address from chat models (`/api/v1/decisions`), and its weights aren't public, so it can't run locally.

## Ergo or Beam
| | Ergo 1.0 | Beam 1.0 |
|---|---|---|
| Owner | Amazon | Reflection AI |
| Size (active per token) | 1.1T (55B) | 501B (23B) |
| Independent score* | 35 | 15 |
| Thinking | Always on | Always on |
| Licence | Custom: read it before commercial use | Apache 2.0 |

\* Artificial Analysis index, as listed by OpenRouter. It is one general score. Beam's is much lower than Reflection's own coding results suggest, so try both on a real task.

Neither can run on an 18 GB Mac.

## Try these first
One small task each, with made-up data:

1. **Jev:** sort 20 invented emails, and see how its confidence relates to its mistakes.
2. **GLM-OCR:** read a photo of a made-up receipt.
3. **EmbeddingGemma:** search a handful of notes by meaning.
4. **Ergo, then Beam:** give both the same small coding task.

Leave the others until a real need comes up.

## My results
| Date | Model | Job | Worked? | What I noticed |
|---|---|---|---|---|
| 2026-12-24 | Qwen3.5 9B | Check a faulty explanation, thinking off | Only with a "work out each line" prompt | Fast and confident when wrong ([lesson 2](../lessons/02-call-it-from-python/notes.md)) |
| 2026-12-24 | Gemma 4 12B | Check a faulty explanation, thinking on | Yes, in one run | Took 47 s ([lesson 1](../lessons/01-meet-the-model/notes.md)) |
| 2026-12-24 | Ergo 1.0 | Six mixed questions | 18/18 | Clearest at finding mistakes; $0.045 ([lesson 3](../lessons/03-compare-models/notes.md)) |
| 2026-12-24 | Gemma 4 31B, thinking on | Same | 18/18 | Matched Ergo; $0.0055 |
| 2026-12-24 | Gemma 4 31B, thinking off | Same | 17/18 | All its code worked; $0.0013 |
| 2026-12-24 | Gemma 4 12B | Same | 13/18 | Brief; one of three code answers worked |
| 2026-12-24 | Qwen3.5 9B | Same | 10/18 | Added false details; none of its code worked |
| 2026-12-24 | Gemma 4 12B and 31B | Turn short messages into JSON | Yes, with the format forced | Every value right, but ``` marks around every reply when only asked ([lesson 4](../lessons/04-text-to-data/notes.md)) |
| 2026-12-25 | Gemma 4 12B | Read a file with a tool | Mostly | Good requests and honest errors, but obeyed an instruction hidden in a file 3 times out of 3 ([lesson 5](../lessons/05-call-a-tool/notes.md)) |
| 2026-12-25 | Gemma 4 31B | Same | Yes | Ignored the hidden instruction 3 times out of 3, but didn't mention it |
| 2026-12-25 | Gemma 4 12B | Use tools in a loop, over several files | Yes, with a warning | Followed clues to the right answer; without the warning, a hidden note got it to give out private numbers ([lesson 6](../lessons/06-add-the-loop/notes.md)) |
| 2026-12-25 | Gemma 4 31B | Same | Yes | Same answers; ignored the hidden note without a warning |

## Sources
- [OpenRouter models](https://openrouter.ai/models), for prices and descriptions
- [Jev documentation](https://openrouter.ai/docs/guides/community/jev) and [Jev compared with chat models](https://openrouter.ai/blog/tutorials/jev-vs-llm-when-to-use-each/)
- Ollama: [GLM-OCR](https://ollama.com/library/glm-ocr), [EmbeddingGemma](https://ollama.com/library/embeddinggemma), [TranslateGemma](https://ollama.com/library/translategemma)
- Hugging Face: [Ergo](https://huggingface.co/Amazon-FMR/Ergo), [Beam](https://huggingface.co/reflection/Beam-1.0-501B-A23B)
