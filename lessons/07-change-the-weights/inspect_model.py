# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["mlx-lm[train]==0.32.2"]
# ///
"""Lesson 7, part W1: look inside a small model, then damage it.

Run from the project folder:
  uv run lessons/07-change-the-weights/inspect_model.py parts
  uv run lessons/07-change-the-weights/inspect_model.py next "The capital of Italy is"
  uv run lessons/07-change-the-weights/inspect_model.py damage --layer 12
  uv run lessons/07-change-the-weights/inspect_model.py layers

Damage happens only in memory. The model's file on disk is never changed.
"""

import argparse

import mlx.core as mx
import mlx.nn as nn
from mlx.utils import tree_flatten, tree_unflatten
from mlx_lm import generate, load

MODEL = "mlx-community/gemma-3-1b-it-bf16"
AMOUNTS = [0, 0.25, 0.5, 1, 2]  # noise, compared with the usual size of the weights it is added to
QUESTIONS = [
    "What is the capital of Italy? Answer in one word.",
    "What is 7 + 5? Answer with the number only.",
    "Write one short sentence about a bicycle.",
]
# Ordinary text for measuring surprise: how badly the model guesses each next word.
PASSAGE = (
    "The bicycle shop opens at nine in the morning. Most customers bring in a bike with a flat tyre or worn brakes. "
    "The mechanic looks at it, explains what is wrong, and says how much the repair will cost. "
    "If the customer agrees, the work is usually finished by the end of the day."
)

GROUPS = {
    "embed_tokens": "Turn words into numbers",
    "lm_head": "Turn numbers back into words",
    "self_attn": "Attention: look back at earlier words",
    "mlp": "MLP: work on each word in turn",
    "norm": "Keep the numbers in a steady range",
}


def parts(model, tokenizer, args):
    """What is in the file?"""
    weights = tree_flatten(model.parameters())
    counts = dict.fromkeys(GROUPS.values(), 0)
    for name, values in weights:
        counts[next(text for key, text in GROUPS.items() if key in name)] += values.size
    total = sum(counts.values())
    print(f"{MODEL}\n{len(model.layers)} layers, {total / 1e6:,.0f} million weights, 2 bytes each = {total * 2 / 1e9:.1f} GB\n")
    for text, count in counts.items():
        print(f"  {text:<40} {count / 1e6:>7.1f} million  {count / total:>5.1%}")
    if mx.array_equal(model.model.embed_tokens.weight, model.lm_head.weight):
        print("\nThe two word tables are copies of each other, so the model has fewer different weights than the total.")
    name, values = next((n, v) for n, v in weights if "layers.12.mlp.up_proj" in n)
    print(f"\nEight of the {values.size / 1e6:.1f} million weights in {name}:")
    print(" ", ", ".join(f"{x:.4f}" for x in values[0, :8].tolist()))


def next_words(model, tokenizer, args):
    """What does the model do with the weights? Give every possible next token a probability."""
    tokens = tokenizer.encode(args.text)
    chances = mx.softmax(model(mx.array([tokens]))[0, -1].astype(mx.float32))
    best = mx.argsort(-chances)[:8].tolist()
    print(f"{args.text!r} is {len(tokens)} tokens. Most likely next tokens, out of {chances.size:,}:\n")
    for token in best:
        print(f"  {chances[token].item():>6.1%}  {tokenizer.decode([token])!r}")


def surprise(model, tokenizer):
    """Average error when guessing each next token of PASSAGE. Lower is better."""
    tokens = mx.array([tokenizer.encode(PASSAGE)])
    scores = model(tokens[:, :-1]).astype(mx.float32)
    return nn.losses.cross_entropy(scores, tokens[:, 1:], reduction="mean").item()


def add_noise(layer, amount):
    """Add random numbers to one layer's weight tables. Returns the originals, so they can be put back."""
    originals = [(name, w) for name, w in tree_flatten(layer.parameters()) if w.ndim == 2]
    mx.random.seed(0)  # the same noise every time, so runs can be compared
    noisy = [
        (name, (w.astype(mx.float32) + amount * mx.std(w.astype(mx.float32)) * mx.random.normal(w.shape)).astype(w.dtype))
        for name, w in originals
    ]
    layer.update(tree_unflatten(noisy))
    return tree_unflatten(originals)


def damage(model, tokenizer, args):
    """Add more and more noise to one layer, and watch the answers."""
    layer = model.layers[args.layer]
    for amount in AMOUNTS:
        originals = add_noise(layer, amount)
        print(f"\n=== Layer {args.layer}, noise {amount:g}  (surprise {surprise(model, tokenizer):.2f}, lower is better)")
        for question in QUESTIONS:
            prompt = tokenizer.apply_chat_template([{"role": "user", "content": question}], add_generation_prompt=True)
            answer = generate(model, tokenizer, prompt=prompt, max_tokens=30)
            print(f"  {question}\n    -> {' '.join(answer.split()) or '(nothing)'}")
        layer.update(originals)


def layers(model, tokenizer, args):
    """Damage each layer in turn by the same amount. Which ones matter most?"""
    healthy = surprise(model, tokenizer)
    print(f"No damage: surprise {healthy:.2f}. Each row below damages one layer only (noise {args.noise:g}).\n")
    for number, layer in enumerate(model.layers):
        originals = add_noise(layer, args.noise)
        score = surprise(model, tokenizer)
        layer.update(originals)
        print(f"  Layer {number:>2}  {score:>6.2f}  {'#' * min(60, max(0, round((score - healthy) * 5)))}", flush=True)
    print(f"\nAll layers put back: surprise {surprise(model, tokenizer):.2f}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Look inside a small model, then damage it.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("parts", help="what is in the file").set_defaults(run=parts)
    command = commands.add_parser("next", help="the most likely next words")
    command.add_argument("text")
    command.set_defaults(run=next_words)
    command = commands.add_parser("damage", help="add more and more noise to one layer")
    command.add_argument("--layer", type=int, default=12, choices=range(26), metavar="0-25")
    command.set_defaults(run=damage)
    command = commands.add_parser("layers", help="damage each layer in turn")
    command.add_argument("--noise", type=float, default=1)
    command.set_defaults(run=layers)
    args = parser.parse_args()
    model, tokenizer = load(MODEL)
    tokenizer.add_eos_token("<end_of_turn>")  # Gemma ends each answer with this; without it, answers run on
    args.run(model, tokenizer, args)
