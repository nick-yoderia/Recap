# Running the back-end for development

Run all commands from the `back-end` directory with [uv](https://docs.astral.sh/uv/getting-started/installation/) installed.

```sh
cd back-end
uv sync --all-packages
```

Re-run `uv sync --all-packages` whenever dependencies or apps are added.

## Ollama

Summarizing needs a local [Ollama](https://ollama.com/download) server. Install Ollama, then in a separate terminal run:

```sh
ollama serve
```

Back in your first terminal, download the model:

```sh
ollama pull gpt-oss:20b
```

## Database

Create the database tables (only needed once):

```sh
uv run db
```

## Running the API

With the Ollama server running:

```sh
uv run fastapi dev
```

## Running an app

Each app can also be run on its own in a CLI for local development:

```sh
uv run <app-name> [args...]
```

The apps are `convert`, `transcribe`, `summarize` and `pdfconvert`. See each app's README in `apps/` for details.
