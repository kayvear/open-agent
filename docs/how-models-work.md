# How an open-weight model works

A plain-language reference, written on 2026-12-28 from our questions during lesson 7. It uses Gemma 3 1B, which is on my Mac, and compares it with Gemma 4 31B and Ergo. Examples marked "toy" are made up.

**In one line:** text goes in, rounds of calculation use the weights, and a guess for the next token comes out. Change the weights and you change the guesses.

## 1. What you download
| Component | What it is | For Gemma 3 1B |
|---|---|---|
| Weights | Numbers learned in training | `model.safetensors`, 2.6 GB, from Hugging Face |
| Settings | The model's shape, such as 26 layers | `config.json`, from Hugging Face |
| Tokenizer | Turns text into token IDs and back | `tokenizer.json`, from Hugging Face |
| Formula (architecture) | The calculation steps, in order | Code that comes with MLX |
| Calculator | Does the maths on the chip | MLX, a Python package from PyPI |

- The first three are what people call "the model". They only work together: Gemma's weights are useless in Ergo's formula.
- The calculator isn't specific to one model. MLX runs **and trains** models. Ollama only runs them.
- **Open weight** means you can download the weights. You usually don't get the training text or everything needed to repeat the training.
- With a closed model, all five stay on the company's or its partners' computers.

The files are in `~/.cache/huggingface/hub/models--mlx-community--gemma-3-1b-it-bf16`. When a script prints `Fetching 9 files: 100%` and `0.00B`, it is only checking that they are there.

## 2. Weights
A weight answers: **if this input goes up by 1, how much does the result change?**

Toy: `price = size × 2,000 + bedrooms × 10,000`

- The inputs change with every house. The weights stay the same.
- A large weight matters a lot, a small one a little, 0 means ignore, and a negative one lowers the result.
- Nobody types weights in. Training guesses, measures the error, nudges the weights and repeats.
- The weights are a summary of the examples. The examples themselves aren't kept.

**How can one set of weights cover every subject?**
- **A weight's place gives it its meaning,** like a cell in a spreadsheet. The same number elsewhere does a different job.
- **An input of 0 silences its weights.** The words you type decide which weights matter.
- **Many weights do small, general jobs** that are reused, such as linking "of" to the next word.

So a fact like "Rome" isn't stored in one place. It comes from a pattern across many weights. We can say what a single weight does, but usually not what it means.

## 3. Tokens and the word table
**Tokens are pieces that build words,** like Lego bricks. Gemma knows 262,144 of them, which can build practically any word, name or code.

| Text | Tokens and IDs |
|---|---|
| The bike squeaks | `The` 818, ` bike` 12406, ` sque` 25452, `aks` 5896 |
| derailleur | `der` 1128, `ail` 917, `leur` 22133 |

- More tokens would cost more weights, and rare ones would learn badly. Fewer would split words into more pieces and take longer.
- The tokenizer has no weights. An ID is only a label.
- The ID picks a row in the **word table**. That row is a list of 1,152 numbers, which *are* weights.

Think of that list as a **card** describing the token. Its length is the model's **width**, or "numbers per token".

```text
" bike" → 12406 → row 12,406 of the word table → a card of 1,152 numbers → layer 0
```

## 4. Layers
A layer is one round of updating every card. Gemma 3 1B has 26, in a line. Each has two steps:

1. **Attention: words look at earlier words.** In "The bike squeaks because it needs", the card for "it" takes most from "bike".
2. **MLP: each word is worked on alone,** using patterns learned in training, such as "bike + squeaks → needs repair".

- Each step **adds** to the card instead of replacing it. That is why slightly damaging one layer often does little harm.
- Every layer has the same steps and number of weights, but **its own weight values**.
- Later layers build on what earlier ones worked out.
- After the last layer, the card for the last word is used to score all 262,144 tokens. One is chosen, added to the text, and it all runs again.

## 5. Inside an MLP
MLP stands for **multilayer perceptron**. A perceptron is a 1950s name for a unit that multiplies inputs by weights and adds them up. "Multilayer" means its own stages, not the model's 26 layers.

Toy, with 4 numbers per card. After attention, "squeaks" in "The bike squeaks" has bike 1, person 0, noise 1, needs repair 0.

| Step | What happens |
|---|---|
| Expand | "Noisy bike?" scores 1×1 + 0×(−2) + 1×1 = **2**. "Noisy person?" scores 1×(−2) + 0×1 + 1×1 = **−1** |
| Drop | Negative scores become 0, so only "noisy bike" fires |
| Shrink | "Noisy bike" has a weight of 0.5 towards "needs repair": 2 × 0.5 = 1 |
| Add | The card now says needs repair **1** |

For "The baby cries", the same weights leave "needs repair" at 0. The input changed, not the weights.

Gemma 3 1B does this with 6,912 checkers per layer. It has three grids of 1,152 × 6,912, about 8 million weights each: one expands, one shrinks, and one works like a dimmer switch for each checker. Real checkers rarely have tidy meanings, and negative scores are softened rather than cut to 0.

## 6. Where "1 billion weights" comes from
To count a grid's weights, multiply rows by columns.

**Gemma 3 1B**
| Part | Sum | Weights |
|---|---|---|
| Word table | 262,144 tokens × 1,152 | 302 million |
| Layers | 26 × 26.8 million | 698 million |
| **Total** | | **1,000 million = 1B** |

**Gemma 4 31B**
| Part | Sum | Weights |
|---|---|---|
| Word table | 262,144 tokens × 5,376 | 1,409 million |
| Layers | 60 × 488 million | 29,286 million |
| Image part | Lets it read pictures | 577 million |
| **Total** | | **31,273 million = 31B** |

**Ergo 1.0**
| Part | Sum | Weights |
|---|---|---|
| Word tables | 2 × 262,144 tokens × 8,192 | 4,295 million |
| Layers | 64 × 17,207 million | 1,101,256 million |
| **Total** | | **1,105,551 million = 1,106B** |

**Inside one layer, on average**
| | Gemma 3 1B | Gemma 4 31B | Ergo |
|---|---|---|---|
| Attention | 2.9 million | 141 million | 151 million |
| MLP or experts | 23.9 million | 347 million | 17,056 million |
| **Total** | **26.8 million** | **488 million** | **17,207 million** |

- The per-layer figures are rounded averages, so sums may be slightly off.
- `inspect_model.py parts` shows 1,302 million, because MLX keeps a second copy of the word table.

**Three ways to make a model bigger**
1. **Wider cards.** Twice the width means about four times the weights in a layer, because the grids grow in both directions.
2. **More layers.**
3. **More experts.** Almost every Ergo layer has 256 small MLPs instead of one. Each token uses 8 of them, so about 55 billion weights are active per token.

**Size on disk** also depends on precision. Gemma uses 2 bytes per weight and Ergo about half a byte, which is **quantization**.

## 7. What fine-tuning changes
Only the weights. The settings, tokenizer, formula and calculator stay the same. With LoRA, even the original weights stay, and a small extra set is trained beside them.

- It starts from weights that already work, and nudges them with our own examples.
- Because weights are shared, getting better at one thing can quietly make another worse. Always test both.
- Tuned weights only fit the model they were trained on.

## 8. When to use what
The fuller answer, with our test results, is in [choosing a model](choosing-a-model.md).

**Open or closed?** Start with a good cloud model, open or closed, unless the data must stay with you, the task is narrow and repeated many times, it must work offline, the model mustn't change, or you want to alter it freely.

**Change the weights?** Try the cheapest fix first: a better prompt with examples, then facts in the context, then a forced format, then fine-tuning. In short: **missing facts → context; wrong behaviour → maybe weights.**

## Quick reference
| Word | Meaning |
|---|---|
| Weight | A learned number: how strongly one number affects another |
| Token | A piece of text with an ID |
| Width | How many numbers describe each token |
| Layer | One round of attention, then MLP |
| Attention | Words gathering information from earlier words |
| MLP | Working on each word using learned patterns |
| Expert | One of many small MLPs, of which only a few are used per token |
| Surprise (loss) | How badly the model guesses the next token; lower is better |
| LoRA | Training a small extra set of weights and leaving the originals alone |

## Sources
Counted from the published files, except where noted: [Gemma 3 1B](https://huggingface.co/mlx-community/gemma-3-1b-it-bf16) (the copy on my Mac), [Gemma 4 31B](https://huggingface.co/google/gemma-4-31B-it) and [Ergo](https://huggingface.co/Amazon-FMR/Ergo). Ergo's 55 billion active weights is from its maker.
