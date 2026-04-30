"""yt-faceless CLI."""

from __future__ import annotations

from pathlib import Path

import click

from .script import generate as gen_script


@click.group()
def cli() -> None:
    """Faceless YouTube channel automation."""


@cli.command()
@click.option("--topic", required=True)
@click.option("--format", "format_type", type=click.Choice(["SHORTS", "LISTICLE", "EXPLAINER"]), default="LISTICLE")
@click.option("--voice", default="calm, factual")
@click.option("--out", type=click.Path(path_type=Path), required=True)
def script(topic: str, format_type: str, voice: str, out: Path) -> None:
    """Generate a script and save as Markdown."""
    s = gen_script(topic=topic, format_type=format_type, channel_voice=voice)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"# {s.title}\n\n## Description\n{s.description}\n\n"
        f"## Tags\n{', '.join(s.tags)}\n\n"
        f"## Hook\n{s.hook}\n\n## Body\n{s.body}\n\n## Outro\n{s.outro}\n",
        encoding="utf-8",
    )
    click.echo(f"wrote {out}")


if __name__ == "__main__":
    cli()
