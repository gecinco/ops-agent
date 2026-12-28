# Ops Agent

Order EV-101 was paid for, yet the ticket never arrived. The agent checks payment before delivery and leaves a trace of each read-only call.

## Run locally

Python 3.11+, standard library only. From this directory:

~~~sh
python -m unittest -v
python -m ops_agent 8042
~~~

Open http://127.0.0.1:8042 in your browser. The UI and examples are in Brazilian Portuguese. Press Ctrl+C to stop. The server is for local development only.

## How it works

The agent can request two read-only functions against three fictional orders. The application verifies the order ID, restricts tool order, stops on pending payment and builds the final status from tool results. It permits at most two tool executions and three model turns. Offline mode uses a deterministic planner.

Try EV-101 for a delivery failure, EV-102 for pending payment and EV-103 for successful delivery. Ask for a cancellation and inspect the empty trace. There is no code path for payment, cancellation, sending messages or refunds.

**Limits.** Tool use requires a compatible model. The demo has no authentication or external data. The keyword-based escalation rule is illustrative. Never connect this directly to production.

**Next experiment.** Add a regression dataset covering duplicate calls, incorrect order IDs, malformed arguments and ambiguous customer requests. Report tool-selection accuracy and unsafe-action counts.

## Optional local model

Install [Ollama](https://ollama.com/) separately on a personal device. Download a compatible local model with `ollama pull qwen3:4b` and make sure the Ollama service is running. Enable the checkbox and click Executar. The adapter targets http://127.0.0.1:11434/api/chat. Change OLLAMA_MODEL before starting to select another compatible model. Use synthetic inputs only.

Model responses are mocked in tests. A passing test run does not prove model quality. There is no silent fallback when a live call fails. See [chat API](https://docs.ollama.com/api/chat) and [tool calling](https://docs.ollama.com/capabilities/tool-calling).


## Code map

Start with [agent.py](ops_agent/agent.py) for the core logic. The Python package also contains the HTTP entry point, a local Ollama client and the browser interface in [web/](ops_agent/web/). [Tests](tests/) run without a model.
