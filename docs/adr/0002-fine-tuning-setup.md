# ADR 0002: fine-tune Gemma 3 1B on the Mac, with MLX and LoRA

**Status:** accepted. **Date:** 2026-12-28.

## Context
We want to learn when changing a model's weights is worth it, by doing it. The machine is an Apple M3 Pro with 18 GB of memory. Training needs much more memory than chatting, and Ollama only runs models.

The plan named Qwen3.5 0.8B. MLX has open reports of [slow training](https://github.com/ml-explore/mlx-lm/issues/1956) and [crashes](https://github.com/ml-explore/mlx-lm/issues/1185) with Qwen3.5.

## Decision
1. Train `mlx-community/gemma-3-1b-it-bf16`, a 2.6 GB download.
2. Use Apple's `mlx-lm`, fixed at version 0.32.2.
3. Use LoRA: leave the original weights alone and train a small set of extra ones.
4. Use made-up data only.

## Other options
- **Qwen3.5 0.8B.** The original choice, dropped because of the reports above.
- **Qwen3 0.6B.** Avoids the part blamed for the slow training, but we already use Gemma elsewhere.
- **Gemma 3 270M.** Quicker to train, but may be too weak for the task.
- **Gemma 4 E2B or 12B.** Newer and stronger, but a tight fit or too big to train here.
- **Ergo in the cloud.** Allowed by its licence, but it has 1.1 trillion parameters, far more than we need for learning.
- **Train every weight.** Needs more memory, and the result is a whole new model instead of a small add-on.

## Consequences
- Training is quick enough to repeat: a trial of 30 steps on very short examples took 15 seconds and about 3.6 GB. Real data will take longer.
- The result can be switched on and off, because the original model isn't changed.
- A 1B model is weak at reasoning, so our results may not apply to larger models.
- Gemma 3 has Google's own licence terms, to read before any commercial use.
- Moving a tuned model into Ollama is untested. MLX's guide doesn't list Gemma for that export.
