# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=2,<3"]
# ///
"""Lesson 2: call the model from Python.

Usage: uv run chat.py {hello,memory,system,temperature,context} [--think]
"""

import argparse
import time

from openai import OpenAI

MODEL = "qwen3.5:9b"
MAX_TOKENS = 1200  # stops a runaway answer
THINKING_MAX_TOKENS = 3000  # thinking counts towards the cap, so allow more

# Ollama ignores the key, but the client insists on having one.
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=180)
think = False


def user(text):
    return {"role": "user", "content": text}


def assistant(text):
    return {"role": "assistant", "content": text}


def ask(messages, label, **settings):
    """Send the whole message list, then print the reply and what it cost."""
    if not think:
        settings["reasoning_effort"] = "none"
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        max_tokens=THINKING_MAX_TOKENS if think else MAX_TOKENS,
        **settings,
    )
    seconds = time.perf_counter() - start
    choice, usage = response.choices[0], response.usage
    print(f"\n--- {label} ---\n{choice.message.content or '(no answer)'}")
    print(f"[{usage.prompt_tokens} tokens in, {usage.completion_tokens} out, {seconds:.1f} s]")
    if choice.finish_reason == "length":
        print("[cut off: it reached the token cap]")


def hello():
    ask([user("What is the capital of India?")], "one message")


def memory():
    first = user("My name is Sophie.")
    question = user("What is my name?")
    ask([question], "question only")
    ask([first, assistant("Nice to meet you, Asha."), question], "whole chat resent")


FAULTY = """Find the price after 20% off $180:
- Find 10% by cutting it in half: 180 / 2 = 90
- Double it to get 20%: 90 x 2 = 36
- Take it away: 180 - 36 = 144"""

CORRECT = """Find the price after 20% off $180:
- Find 10% by dividing by ten: 180 / 10 = 18
- Double it to get 20%: 18 x 2 = 36
- Take it away: 180 - 36 = 144"""


def system():
    prompts = {
        "plain": "You are a helpful assistant.",
        "pirate": "You are a pirate. Answer in one short sentence.",
        "checker": "Check each line one at a time, working out the calculation yourself. "
        "Only after checking every line, say whether the explanation is correct. "
        "Keep each check to one sentence.",
    }
    for name, prompt in prompts.items():
        for kind, text in (("faulty", FAULTY), ("correct", CORRECT)):
            question = user(f"{text}\n\nIs this explanation correct?")
            ask([{"role": "system", "content": prompt}, question], f"{name}, {kind} explanation")


def temperature():
    question = user("Invent a name for a coffee shop on the moon. Reply with the name only.")
    for value in (0, 1):
        for run in range(1, 6):
            ask([question], f"temperature {value}, run {run}", temperature=value)


def context():
    chat = [user("The secret word is PAPAYA. Remember it."), assistant("OK.")]
    for number in range(1, 11):
        chat += [user(f"Note {number}: the bus was late again."), assistant("Noted.")]
    question = user("What is the secret word? If you don't know, say so.")
    ask(chat + [question], "whole chat")
    ask(chat[-6:] + [question], "last 6 messages only")


EXPERIMENTS = {f.__name__: f for f in (hello, memory, system, temperature, context)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lesson 2: call the model from Python.")
    parser.add_argument("experiment", choices=EXPERIMENTS)
    parser.add_argument("--think", action="store_true", help="let the model think first (slower)")
    args = parser.parse_args()
    think = args.think
    EXPERIMENTS[args.experiment]()
