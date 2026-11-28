import typer
import sys
from summarize import run


app = typer.Typer()

@app.command()
def main(
    transcript: str | None = typer.Argument(None)
    ):

    if transcript is None:
        transcript = sys.stdin.read()

    assert transcript is not None
    typer.echo(f"Summarizing...", err=True)
    title, summary = run(transcript)
    typer.echo(f"# {title}\n")
    typer.echo(summary)