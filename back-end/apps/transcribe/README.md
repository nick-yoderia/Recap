# Running the Transcribe app for development

Run all commands from the `back-end` directory with [uv](https://docs.astral.sh/uv/getting-started/installation/) installed.

```sh
cd back-end
uv sync --all-packages
```

Transcribe an audio file (relative or absolute path):

```sh
uv run transcribe <path-to-audio>
```

Or pipe audio in through stdin:

```sh
uv run convert <path-to-audio> | uv run transcribe
```

The transcript prints to stdout. The first run downloads the `large-v3-turbo` Whisper model, so it may take a while.
