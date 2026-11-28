import typer
from transcribe import run
from pathlib import Path
import io
import sys

app = typer.Typer()

@app.command()
def main(
    audio_path: Path | None = typer.Argument(
        None,
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        resolve_path=True,
        )
    ):
    
    if audio_path is None:
        typer.echo("Transcribing from stdin", err=True)
        audio = io.BytesIO(sys.stdin.buffer.read())
        typer.echo(run(audio))
    else:
        typer.echo(f"Transcribing {audio_path}", err=True)
        with audio_path.open("rb") as f:
            typer.echo(run(f))

if __name__ == "__main__":
    app()