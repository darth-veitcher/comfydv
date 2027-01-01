# comfydv

**Quality-of-life nodes for ComfyUI.**

![Chat Completion in action](docs/assets/ollama_chat.png)

## What is this

comfydv is a node pack for [ComfyUI](https://github.com/comfyanonymous/ComfyUI). It is for ComfyUI users, and you do not need to know Python to use it. It has two parts:

- **Utility nodes.** Format String builds text from a template and adds an input socket for each variable as you type. Random Choice selects one input with a seed. Circuit Breaker stops a queue run cleanly.
- **Local LLM nodes.** They chat with a model on your own computer, through [Ollama](https://ollama.com) or [llama.cpp](https://github.com/ggml-org/llama.cpp). One client node selects the backend, and all the other nodes operate with both.

Each node has unit tests. The tests of the LLM nodes also run against a real Ollama server.

## What you can do

| Task | Node or command | Section |
|---|---|---|
| Install comfydv | ComfyUI Manager: search for `comfydv` | [Install](#install) |
| Test the next release | `git checkout develop` in `custom_nodes/comfydv` | [Install](#install) |
| Use comfydv in your own Python program | `pip install comfydv` | [Install](#install) |
| Build text from a template | **Format String** | [Build text from a template](#build-text-from-a-template) |
| Select one input at random | **Random Choice** | [Select one input at random](#select-one-input-at-random) |
| Stop a run when a check fails | **Circuit Breaker** | [Stop a run when a check fails](#stop-a-run-when-a-check-fails) |
| Chat with a local model | **Ollama Client** → **Chat Completion** | [Chat with a local model](#chat-with-a-local-model) |
| Get typed fields from a model | **Chat Completion** with `structured_output` | [Get typed fields from a model](#get-typed-fields-from-a-model) |
| Ask a model about an image | **Chat Completion** with `image` | [Ask a model about an image](#ask-a-model-about-an-image) |
| Load and unload a model | **LLM Load Model** → **LLM Unload Model** | [Control model memory](#control-model-memory) |
| Change how the model generates text | **Ollama Option** nodes | [Change how the model generates text](#change-how-the-model-generates-text) |
| Continue a conversation | `updated_history` → `history` | [Continue a conversation](#continue-a-conversation) |
| Use llama.cpp | **LlamaCpp Client** | [Use llama.cpp instead of Ollama](#use-llamacpp-instead-of-ollama) |
| Connect to a server that needs a password | **Ollama Header** nodes | [Connect to a server that needs a password](#connect-to-a-server-that-needs-a-password) |
| Open an old workflow | Open it. Replace the nodes from before 0.2.0 | [Open a workflow from an older version](#open-a-workflow-from-an-older-version) |
| Control telemetry | Set an environment variable | [Control telemetry](#control-telemetry) |

## Install

**With ComfyUI Manager** (recommended): search for `comfydv`. Click **Install**.

**By hand:**

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/darth-veitcher/comfydv.git
```

Run this command with the Python of ComfyUI, from the same directory:

```bash
pip install -r comfydv/requirements.txt
```

Restart ComfyUI. The nodes are in the node menu under **dv/string_operations**, **dv/utils**, **dv/ollama** and **dv/llamacpp**.

ComfyUI Manager installs the Python packages from `requirements.txt` for you: `jinja2`, `pydantic`, `pydantic-ai-slim` and `pydantic-ai-harness`.

**Choose a version:**

- ComfyUI Manager installs the last release. The Manager calls it **latest**.
- A `git clone` gets the `main` branch. `main` changes only when a release pull request merges. Usually, it has the code of the last release.
- To test the next release, use an install that you made with `git clone`. Run `git checkout develop` in `custom_nodes/comfydv`. Then run `pip install -r requirements.txt` again. Restart ComfyUI. `develop` can contain work that is not finished.

**As a Python package:** comfydv is also on PyPI. ComfyUI does not load nodes from a package that pip installs. Use the package to use comfydv's Python code, for example the LLM providers, in your own program.

```bash
pip install comfydv        # the last release
pip install --pre comfydv  # the last pre-release, from develop
```

A pre-release has a version like `0.2.0.dev2`: the second pre-release before `0.2.0`. For pip, `0.2.0.dev2` is a lower version than `0.2.0`. pip installs a pre-release only when you add `--pre`, give its exact version, or PyPI has no stable version of comfydv yet.

The LLM nodes need a backend that you install yourself:

- **Ollama**: [install Ollama](https://ollama.com/download). Start it with `ollama serve`. Download a model with `ollama pull qwen2.5:latest`.
- **llama.cpp**: [build or install `llama-server`](https://github.com/ggml-org/llama.cpp). Start it in router mode, as [Use llama.cpp instead of Ollama](#use-llamacpp-instead-of-ollama) shows.

## Quickstart

This example builds a prompt from a template. It needs no LLM backend.

1. Right-click the canvas.
2. Select **Add Node** → **dv** → **string_operations** → **Format String (Python f-strings)**.
3. Set `template_type` to **Simple**.
4. Type `A photo of {subject} in the style of {style}` in `template`.
5. Find the two new inputs, `subject` and `style`, on the node.
6. Type `a red fox` in `subject` and `watercolour` in `style`.
7. Click **Queue**.

The node shows `A photo of a red fox in the style of watercolour`. The `formatted_string` output gives the same text to the next node. To send it to a model, connect it to the `prompt` input of **Chat Completion** (see [Chat with a local model](#chat-with-a-local-model)).

The full documentation, with the inputs and outputs of each node, is at **[darth-veitcher.github.io/comfydv](https://darth-veitcher.github.io/comfydv/stable/)**.

## Build text from a template

Type a template in **Format String**. Write each variable as `{variable_name}` in **Simple** mode, or as `{{ variable_name }}` in **Jinja2** mode. The node adds an input socket for each variable as you type.

![Format String in Simple mode](docs/assets/fstring.png)

| Output | Content |
|---|---|
| `formatted_string` | The text that the template makes |
| `saved_file_path` | The JSON file with the template and the input values, in the ComfyUI output directory. It is empty if you did not set `save_path` or if the save failed. |
| One output for each variable | The value of that input, as text, so that you can connect it to more nodes |

Set `template_type` to **Jinja2** to use filters (`| upper`, `| int`), conditions and loops. Jinja2 templates run in a sandbox. A template can use its variables, the Jinja2 filters and functions, the `fromjson` filter, `now()` and the `datetime`, `random` and `math` modules. It cannot get access to files or run commands.

![Format String in Jinja2 mode](docs/assets/jinja2.png)

## Select one input at random

Connect two or more inputs of the same type to **Random Choice**. The type can be images, text, conditioning or any other ComfyUI type. The node gives one of them.

![Random Choice](docs/assets/random.png)

The `seed` input controls the selection:

- `seed = 0` gives a new random selection on each run.
- Any other value gives the same selection on each run, so you can repeat a result.

When you disconnect an input, the node removes the empty input socket.

## Stop a run when a check fails

**Circuit Breaker** stops the current queue run cleanly when a condition is false. Use it to stop before a node that would fail on bad input.

![Circuit Breaker](docs/assets/circuit_breaker.png)

1. Connect an image to `trigger`.
2. Connect a boolean to `status`.

If `status` is `false`, the node raises `InterruptProcessingException`, and ComfyUI stops the run with no error dialog. If `status` is `true`, the node gives the image to the next node, unchanged.

For example, a quality-check node can set `status` to `false` when the draft is already good. Then the run skips a slow upscale.

## Chat with a local model

![Ollama Client](docs/assets/ollama_client.png)

1. Add **Ollama Client** and set `host`. The default is `http://localhost:11434`.
2. Add **LLM Model Selector**. Select a model from the list. Click **⟳ Refresh models** to get the current list from the server. Or type a model name in the `model` input of **Chat Completion**.
3. Add **Chat Completion**. Connect `client`, `model` and `prompt`.
4. Click **Queue**.

![Chat Completion](docs/assets/ollama_chat.png)

The node shows the response, and the `response` output gives it to the next node. The other outputs are:

| Output | Content |
|---|---|
| `updated_history` | The conversation so far, for the next **Chat Completion** |
| `model_name` | The model that answered |
| `seed_used` | The seed of the attempt that succeeded. Use it to repeat a result. |
| `client` | The `client` input, unchanged. Connect it to the next **Chat Completion**. |
| `options` | The `options` input, unchanged. It is empty when you do not connect `options`. |

To chain two **Chat Completion** nodes, connect `client`, `options` and `model_name` of the first node to the second node. Then you need only one client and one set of option nodes.

A complete graph looks like this:

![Full LLM workflow](docs/assets/ollama_workflow.png)

Two inputs control how long the node waits:

- `timeout_secs` (30 to 3600, default 300) is the time limit of one request. Retry N gets N + 1 times `timeout_secs`. For example, the first retry of a 300-second limit gets 600 seconds.
- `max_retries` (0 to 5, default 2) is the number of retries. A retry occurs after an empty response, a response that is not valid, or a refusal (when **Refusal Retry** is on). 0 means one attempt only. Each retry uses a new seed.

If the server is not available, the node shows an error that names the host.

## Get typed fields from a model

Set `structured_output` to `true` on **Chat Completion**. Then write a JSON Schema in `output_schema`. A JSON Schema is a description of the fields that you want and of their types.

```json
{"type": "object", "properties": {"subject": {"type": "string"}, "count": {"type": "integer"}}, "required": ["subject"]}
```

The node adds one output for each field, with a ComfyUI type: `STRING`, `INT`, `FLOAT` or `BOOLEAN`. The field outputs come after `model_name` and before `seed_used`. The `response` output gives all the fields as one JSON text. If the model does not give a valid value for each required field, the node retries. After the last retry, it stops with an error.

![Structured output](docs/assets/structured_output.png)

## Ask a model about an image

Connect an `IMAGE` to the `image` input of **Chat Completion**. A vision model can then describe the image, answer questions about it or read its text. A vision model is a model that accepts images.

- **Ollama**: use a vision model, for example a llava model.
- **llama.cpp**: start `llama-server` with the projector file of the model: `--mmproj <projector.gguf>`.

The image input operates the same on both backends. You can use it with structured output, with history and with the option nodes. A batch of images goes to the model as more than one image in the same message. If you do not connect `image`, the node sends only text.

## Control model memory

On a computer with one GPU, a model can use the VRAM that your image pipeline needs. Use these two nodes to control when a model is in memory:

- **LLM Load Model** loads a model into memory.
- **LLM Unload Model** removes the model from memory immediately.

![Load and unload](docs/assets/ollama_lifecycle.png)

Connect the nodes in this sequence. The connections make ComfyUI run them in this order:

1. Connect `LLMLoadModel.model_name` to `ChatCompletion.model`. Then the model loads before the chat starts.
2. Connect `ChatCompletion.model_name` to `LLMUnloadModel.model`. Then the model unloads after the chat ends.
3. Optional: connect `ChatCompletion.response` to `LLMUnloadModel.passthrough`. Then the unload node gives the response to the next node, unchanged.

## Change how the model generates text

Connect one or more **Ollama Option** nodes in a chain. Connect the chain to the `options` input of **Chat Completion**. The column "Backends" shows where each option has an effect. The column "Parameter" gives the name to use in **Extra Body**.

![Ollama Option nodes](docs/assets/ollama_options.png)

| Option node | Parameter | Default (range) | What a value means | Backends |
|---|---|---|---|---|
| Temperature | `temperature` | 0.8 (0 to 2) | Lower gives more predictable text. Higher gives more varied text. | Ollama |
| Seed | `seed` | 0 | A fixed seed with the same input gives the same output. | Ollama (llama.cpp: retries only) |
| Max Tokens | `num_predict` | 512 (1 to 131072) | The maximum length of the response, in tokens. | Ollama |
| Top P | `top_p` | 0.9 (0 to 1) | Lower makes the model select only from its most probable words. | Ollama |
| Top K | `top_k` | 40 (0 to 100) | The number of most probable words that the model selects from. | Ollama |
| Repeat Penalty | `repeat_penalty` | 1.1 (0 to 2) | Higher makes the model repeat itself less. | Ollama |
| Disable Thinking | `think` (`false` disables thinking) | on | On: a thinking model answers without its reasoning step. This is faster. | Both |
| Refusal Retry | `refusal_retry` | on | Retries with a new seed when the response looks like a refusal. | Both |
| Extra Body | any | `{}` | Your own JSON values, added to the options. | Ollama |

**Refusal Retry** finds refusals with a list of known phrases. You can add your own phrases in `custom_phrases`, separated by commas.

To also find refusals that do not use those phrases, set `embedding_model` to an embedding model, for example `nomic-embed-text`. Use a different model from the chat model. The node then compares the response with known refusals. A response with a similarity higher than `threshold` (default 0.82, range 0 to 1) is a refusal. A lower `threshold` finds more refusals and also more false refusals.

## Continue a conversation

**Chat Completion** gives the conversation in `updated_history`. It is an `OLLAMA_HISTORY` list of messages, each with a `role` and a `content`. Connect `updated_history` to the `history` input of the next **Chat Completion** to continue the conversation.

To examine a conversation, use **Ollama Debug History**, which shows the messages as text, or **Ollama History Length**, which counts them.

## Use llama.cpp instead of Ollama

Replace **Ollama Client** with **LlamaCpp Client**. Its default `host` is `http://localhost:8080`. You do not change any other node.

llama.cpp must run in router mode. In router mode, `llama-server` loads models from a directory, not one model from `-m model.gguf`:

```bash
llama-server --models-dir ./models -c 8192
```

In router mode, llama.cpp also reports when a model is `loading` or `downloading`. Ollama reports only `loaded` or `unloaded`.

## Connect to a server that needs a password

Connect an **Ollama Header** node to the `headers` input of **Ollama Client** or **LlamaCpp Client**:

- **Ollama Header — Basic Auth**: a user name and a password.
- **Ollama Header — Bearer Token**: a token, for example an API key.
- **Ollama Header — Custom**: any header name and value.

You can connect more than one header node in a chain. All the nodes that use the client send the headers.

## Open a workflow from an older version

Open the workflow. comfydv changes each node ID without `DV_` to the ID with `DV_`, for example `FormatString` to `DV_FormatString`. The names on the nodes do not change. Save the workflow again to keep the new IDs.

comfydv does not change a node that the workflow records as a node of another pack, for example the `FormatString` node of ComfyLab-Pack.

If a script sends API-format workflows to `/prompt`, change each `class_type` in the script. For example, change `"FormatString"` to `"DV_FormatString"`.

Some node IDs also changed in 0.2.0, so that they do not depend on the backend. comfydv does not change these IDs. If ComfyUI reports a missing node type in a workflow from before 0.2.0, add the new node and connect it again. The nodes operate as before.

| ID before 0.2.0 | ID now |
|---|---|
| `OllamaChatCompletion` | `DV_ChatCompletion` |
| `OllamaModelSelector` | `DV_LLMModelSelector` |
| `OllamaLoadModel` | `DV_LLMLoadModel` |
| `OllamaUnloadModel` | `DV_LLMUnloadModel` |
| `OLLAMA_CLIENT` socket | `LLM_CLIENT` socket |

When the workflow opens, comfydv changes `OllamaClient` to `DV_OllamaClient`. Connect its output to the new nodes again.

## Control telemetry

comfydv connects to the servers in your graph. When it loads, it also connects to Ollama at `OLLAMA_HOST`, `host.docker.internal:11434` or `localhost:11434` to fill the model lists. It connects to no other server. Some of the libraries that it uses can send data or check for updates. comfydv turns these off when it loads, unless you set them yourself:

| Variable | comfydv default | Effect |
|---|---|---|
| `FASTMCP_TELEMETRY_MODE` | `off` | No OpenTelemetry trace data to MCP servers |
| `FASTMCP_CHECK_FOR_UPDATES` | `off` | No version check on PyPI |
| `FASTMCP_SHOW_SERVER_BANNER` | `false` | No start-up message on the console |
| `PYDANTIC_AI_NO_BANNER` | `1` | No first-run message on the console |

To turn one on again, set its variable before you start ComfyUI. For example, set `FASTMCP_TELEMETRY_MODE=native`. Then configure an OpenTelemetry SDK and exporter, so that the traces go to your own collector. These settings apply to all of the ComfyUI process, so other node packs also get them.

## Limits

- **Circuit Breaker** accepts only an `IMAGE` in `trigger`.
- **Random Choice** gives a random selection for `seed = 0`. You cannot use 0 as a fixed seed.
- The LLM nodes need a local Ollama or llama.cpp server. They do not connect to cloud model services.
- Structured output gives a typed output only for the top-level fields of the schema. A nested object or list comes out as JSON text.
- Valid structured output can still contain wrong content, especially from a small or a low-quality model.
- llama.cpp must run in router mode. A `llama-server` that loads one model with `-m` does not operate with these nodes.
- Image input needs a vision model, and llama.cpp also needs `--mmproj`.
- On llama.cpp, the sampling options (Temperature, Max Tokens, Top P, Top K, Repeat Penalty and Extra Body) have no effect. Set them when you start `llama-server`.
- On llama.cpp, the Seed node sets only the seeds of the retries.
- comfydv changes the node IDs without `DV_` only in the ComfyUI editor. An API-format workflow needs the IDs with `DV_`.
- If a saved node has an ID without `DV_` and no pack ID, and another installed pack registers the same ID, the node stays as the node of the other pack. Replace it with the comfydv node. Format String is an exception: comfydv finds its own Format String nodes from the template type.
- If a node of another pack has an ID without `DV_` and no pack ID, and that pack is not installed, comfydv changes it to the comfydv node.
- If another node pack loads FastMCP before comfydv, the three `FASTMCP_` defaults have no effect. To be sure, set the variables before you start ComfyUI.

## Technical notes

- **Python**: 3.11 or later.
- **Releases**: python-semantic-release calculates each version from the Conventional Commits. A merge to `main` that has a `feat:`, `fix:` or `perf:` commit publishes to PyPI and to the Comfy Registry. A merge like that to `develop` publishes a PyPI pre-release ([ADR-017](project-management/ADRs/ADR-017-release-channels-and-pipeline.md)). The maintainer guide is [PUBLISHING.md](PUBLISHING.md).
- **Dependencies**: `pydantic-ai-harness[codemode]` has an exact version pin. The harness then sets the exact `pydantic-ai-slim` version, so `pydantic-ai-slim` has only a lower bound. `requirements.txt` is written by hand for ComfyUI Manager ([ADR-003](project-management/ADRs/ADR-003-requirements-txt-authoring-policy.md)).
- **HTTP**: the nodes use `aiohttp` to talk to Ollama ([ADR-004](project-management/ADRs/ADR-004-aiohttp-over-httpx-for-ollama.md)). The client node is the only place for the host and the headers ([ADR-005](project-management/ADRs/ADR-005-ollama-host-config-via-client-node.md)).
- **Backends**: one `LLMProvider` interface for Ollama and llama.cpp ([ADR-007](project-management/ADRs/ADR-007-llm-provider-adapter-pattern.md)). Images go on the message ([ADR-008](project-management/ADRs/ADR-008-multimodal-image-input-across-llmprovider-boundary.md)).
- **Structured output**: Ollama uses its native `/api/chat` endpoint, because its OpenAI-compatible endpoint resets the context size on each request ([ADR-009](project-management/ADRs/ADR-009-native-structured-output-mode.md)).
- **Disable Thinking**: each backend gets the setting in its own request format ([ADR-010](project-management/ADRs/ADR-010-disable-thinking-toggle.md)).
- **Telemetry**: [ADR-014](project-management/ADRs/ADR-014-telemetry-off-by-default.md).
- **Logging**: comfydv uses the standard `logging` module and is silent by default ([ADR-001](project-management/ADRs/ADR-001-stdlib-logging-over-console-libraries.md), [ADR-002](project-management/ADRs/ADR-002-nullhandler-pattern-for-library-loggers.md)).
- **Node IDs**: each node ID starts with `DV_`, so that it cannot clash with the ID of another pack ([ADR-018](project-management/ADRs/ADR-018-prefix-node-ids.md)).
- **All decisions**: [project-management/ADRs/](project-management/ADRs/README.md).
- **License**: [AGPL-3.0](LICENSE).

## Develop

Set up and run the checks:

```bash
uv sync
uv run ruff check && uv run ruff format --check
uv run ty check
uv run pytest -m "not integration and not system"
```

Each pull request to `develop` or `main` runs these checks in CI, on Python 3.11, 3.12 and 3.13. The branch rulesets must require the `quality-gate` check (see [PUBLISHING.md](PUBLISHING.md)). Open pull requests against `develop`.

Integration tests need Ollama at `localhost:11434` (`just test-integration`). System tests need the Docker Compose harness (`just test-system`). To start ComfyUI with this repository mounted, run `just up`. Read [AGENTS.md](AGENTS.md) for the rules of the repository.

## Glossary

- **Backend**: the server that runs the model: Ollama or llama.cpp.
- **API format**: the workflow format that a script sends to the `/prompt` endpoint of ComfyUI. Each node has a `class_type`, which is its node ID.
- **CI**: the checks that GitHub runs on each pull request.
- **Comfy Registry**: the index of ComfyUI node packs, where ComfyUI Manager gets them.
- **Conventional Commits**: a commit message format that starts with a type, for example `feat:` or `fix:`.
- **Embedding model**: a model that changes text into a list of numbers. Texts with a similar meaning get similar numbers.
- **Jinja2**: a template language with variables, filters, conditions and loops.
- **JSON Schema**: a standard description of the fields of a JSON value and of their types.
- **llama.cpp**: a program that runs models on your own computer. Its server is `llama-server`.
- **LLM (large language model)**: a model that reads and writes text.
- **MCP (Model Context Protocol)**: a standard way for a model to use tools on a server.
- **Node**: one box on the ComfyUI canvas.
- **Node ID**: the internal type name of a node, for example `DV_FormatString`. A workflow file keeps it.
- **Ollama**: a program that downloads models and runs them on your own computer.
- **OpenTelemetry**: a standard for trace data about what a program does.
- **Pack ID**: the name of the node pack that the workflow keeps for each node (`cnr_id` or `aux_id`).
- **Pre-release**: a version from `develop`, for tests. pip skips it unless you ask for it.
- **Projector**: the file that lets a llama.cpp model accept images. `--mmproj` loads it.
- **PyPI**: the Python package index, where `pip` gets packages.
- **Queue run**: one run of a workflow, after you click **Queue**.
- **Release**: a version from `main`, on PyPI and on the Comfy Registry.
- **Router mode**: a llama.cpp mode that loads and unloads models from a directory.
- **Sandbox**: a restricted place to run code or templates, with no access to the rest of your computer.
- **Seed**: a number that sets the random choices. The same seed gives the same result.
- **Socket**: an input or an output point on a node.
- **Structured output**: a response that obeys a JSON Schema.
- **Thinking model**: a model that writes its reasoning before its answer.
- **Token**: a part of a word. A model counts its input and output in tokens.
- **Vision model**: a model that accepts images as well as text.
- **VRAM**: the memory on the GPU.
- **Workflow**: a graph of connected nodes. You can save it as a file.
