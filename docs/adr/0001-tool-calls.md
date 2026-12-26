# ADR 0001: use the built-in `tools` setting, and check every request

**Status:** accepted. **Date:** 2026-12-25.

## Context
The agent needs models to ask for actions, such as reading a file. A model can only write text, so our program has to recognise a request, decide whether to allow it, and carry it out.

In lesson 4, no reply was usable as sent when we only asked for JSON in the prompt. The values were right, but we also learned that a correct layout doesn't make a request sensible or safe.

## Decision
1. Describe tools with the `tools` setting in the `openai` package, for both Ollama and OpenRouter.
2. Treat every tool request as untrusted. Before running it, our code checks the tool's name, its arguments (with Pydantic) and whether the action is allowed.
3. Send a refusal or error back to the model as the tool's result.

## Other options
- **Our own JSON format, using `response_format`.** It worked in lesson 4, but we would have to design the format and teach it to each model.
- **An agent framework.** It would hide the parts we want to learn. The plan already leaves this until later.

## Consequences
- The same code should work with both providers, and tools are described in one place.
- We depend on each host turning the model's text into tool requests correctly, so we test each model and host.
- Checking a request doesn't protect us from instructions hidden in a file. Limits on what tools can do, and approval for risky actions, are still needed.

## Still open
Lesson 4 suggested forcing the format of every tool request. The `tools` setting has a `strict` option for this, but we haven't tested whether our hosts follow it. We start without it and will revisit this if badly formed requests turn up.
