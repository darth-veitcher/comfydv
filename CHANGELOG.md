# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

From 0.2.0, python-semantic-release writes each release entry at the marker
below, from the Conventional Commits. The entries under the marker were
written by hand.

## [Unreleased]

Changes that are not in a release yet are the commits since the last tag:
[compare](https://github.com/darth-veitcher/comfydv/compare/main...develop).

<!-- version list -->

## v0.3.2 (2027-01-01)

### Bug Fixes

- Declare the license and correct the Registry metadata
  ([`a91e43f`](https://github.com/darth-veitcher/comfydv/commit/a91e43f56a532b61e85912baa034686d18353f7d))

### Testing

- Failing tests for the Registry metadata and the entry point
  ([`a6ada7c`](https://github.com/darth-veitcher/comfydv/commit/a6ada7c02ba89f2ca64c3b912aca047932fb2422))


## v0.3.1 (2027-01-01)

### Bug Fixes

- Keep .DS_Store out of the Comfy Registry archive
  ([`0cb9c92`](https://github.com/darth-veitcher/comfydv/commit/0cb9c925a104cbc5cce6c0042c18697a1756473d))

- Use a plain import of sys in the ComfyUI entry point
  ([`fac63fe`](https://github.com/darth-veitcher/comfydv/commit/fac63fee7df958050a64d471f8e793608c3f1f33))

- **release**: Date the release-notes ranges by tag, not by list order
  ([`0f73ed5`](https://github.com/darth-veitcher/comfydv/commit/0f73ed5e61402e71c9cf40e7a9314fdb148f9f9a))

### Chores

- Merge v0.3.0 into develop
  ([`2446a79`](https://github.com/darth-veitcher/comfydv/commit/2446a79131d2ba58782dd5778bf0a4e234a965c0))

### Continuous Integration

- **release**: List the pre-release commits in a stable release
  ([`f38e531`](https://github.com/darth-veitcher/comfydv/commit/f38e531acf22fe22051a0a44099dbb426d3be809))

### Testing

- Failing gitflow tests for the stable release notes
  ([`48f9f76`](https://github.com/darth-veitcher/comfydv/commit/48f9f76c6c224e91be233adc9698172e1022def6))

- Failing test for eval, exec and __import__ in the archive code
  ([`83eca97`](https://github.com/darth-veitcher/comfydv/commit/83eca97ef4d8fdf37e7a6f07c082aa80f92a080b))

- Failing test that no .DS_Store reaches the Registry archive
  ([`f102926`](https://github.com/darth-veitcher/comfydv/commit/f1029263a1ec053e2001a29446643faece5500f6))

- Failing tests that a stable release lists its pre-release commits
  ([`1d5037c`](https://github.com/darth-veitcher/comfydv/commit/1d5037c5cd236ee61d39a22c22032f8f9aa93080))


## v0.3.0 (2026-12-31)


## v0.2.0 (2026-11-13)

### Continuous Integration

- **release**: Push the release with the owner's PAT, and skip the runs it starts
  ([`7e41894`](https://github.com/darth-veitcher/comfydv/commit/7e41894ffdaf6a9133f1ba3b3c8c6ee28a7ff55d))


## Notes for 0.2.0 (written by hand)

### Added
- BEACON framework bootstrap: problem statement, constitution, roadmap, architecture document
- `CHANGELOG.md` (this file)
- README: What-is-this, Install, and Quickstart sections
- `LLMProvider` protocol (`comfydv._llm`) — a shared adapter boundary so ComfyUI LLM nodes work with any backend that implements it, starting with `OllamaProvider`. Structured output now goes through `pydantic-ai` (ADR-007), superseding the hand-rolled Ollama tool-calling approach.
- **Chat Completion** now accepts an optional `image` input for vision-capable models (VLMs): wire a ComfyUI `IMAGE` and the connected model can describe or reason about it. Works identically on both backends (Ollama multimodal models; llama.cpp launched with `--mmproj`), and composes with structured output and multi-turn history. Images are carried on `Message.images` and translated to each backend's native shape (Ollama's flat `images` array, llama.cpp's OpenAI `image_url` parts, pydantic-ai `BinaryContent` on the structured path) — ADR-008, extending ADR-007's adapter pattern to a second input modality. Text-only workflows are unchanged when no image is wired.
- **Ollama Option — Disable Thinking** node: turn off (or explicitly re-enable) a "thinking"-capable model's chain-of-thought reasoning. Chains into the same composable `OLLAMA_OPTIONS` socket every other `OllamaOption*` node uses, but works for both backends — each `LLMProvider` implementation pops the `think` key back out and translates it to its own wire shape (Ollama: a top-level `think` field; llama.cpp: `chat_template_kwargs`/`reasoning_effort` request-body fields, not live-verified — see ADR-010).

### Changed
- **Breaking:** `OllamaChatCompletion` → `ChatCompletion`, `OllamaModelSelector` → `LLMModelSelector`, `OllamaLoadModel` → `LLMLoadModel`, `OllamaUnloadModel` → `LLMUnloadModel`, and the `OLLAMA_CLIENT` socket type → `LLM_CLIENT` — these nodes are now backend-generic. `OllamaClient` is unchanged by name but now outputs an `OllamaProvider` rather than a plain string; existing saved workflows using the old node/socket names need reconnecting (see `comfydv.ollama.MIGRATION_MAP` for the full old→new mapping).
- `ChatCompletion`'s `structured_output=True` path now routes Ollama through Ollama's native `/api/chat` + `"format"` instead of the shared `pydantic-ai` OpenAI-compat path — Ollama's OpenAI-compatible endpoint was found to silently reload the model at its default context size on every call, discarding any `options` (e.g. `num_ctx`) override. `LlamaCppProvider` is unaffected and keeps the shared path, switched to `pydantic-ai`'s `NativeOutput` mode (ADR-009).

### Fixed
- `structured_output=True` requests could fail validation ("token limit exceeded before any response was generated") against "thinking"-capable models, which spent their whole token budget on chain-of-thought reasoning before ever producing the structured response (ADR-009).
- A non-required structured-output schema field rejected an explicit `null` value from the model (only an *omitted* field was tolerated), even though models routinely emit explicit `null` for absent optional fields.

## [0.1.0] — 2026-06-01

### Added
- `FormatString` node: dynamic string formatting via Python f-strings or Jinja2 `SandboxedEnvironment`
  - Auto-detects template variables and exposes them as typed input sockets
  - Outputs fixed at positions 0 (`formatted_string`) and 1 (`saved_file_path`); variable pass-through at 2+
  - Registers aiohttp routes on ComfyUI's `PromptServer` for live widget updates from the JS layer
- `RandomChoice` node: seed-controlled selection from an arbitrary number of typed inputs
- `CircuitBreaker` node: raises `InterruptProcessingException` to halt a queue run without crashing ComfyUI
- Comprehensive pytest suite runnable without a live ComfyUI instance
- MkDocs-material documentation site at [darth-veitcher.github.io/comfydv](https://darth-veitcher.github.io/comfydv/stable/)

### Changed
- `FormatString` output order reversed so `formatted_string` and `saved_file_path` are always at fixed positions 0 and 1 (previously variable outputs came first, which broke workflow connections on re-render)
