# Running the Summarize app for development

Run all commands from the `back-end` directory with [uv](https://docs.astral.sh/uv/getting-started/installation/) installed.

```sh
cd back-end
uv sync --all-packages
```

Summarize needs a local [Ollama](https://ollama.com/download) server. Install Ollama, then in a separate terminal run:

```sh
ollama serve
```

Back in your first terminal, download the model:

```sh
ollama pull gpt-oss:20b
```

Summarize a transcript passed as an argument:

```sh
uv run summarize "meeting transcript here"
```

Or pipe a transcript in through stdin:

```sh
uv run transcribe <path-to-audio> | uv run summarize
```

The generated title and summary print to stdout.
