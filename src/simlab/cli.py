"""Command line: simlab run | analyze | doctor | personas."""

from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__


def cmd_run(a):
    from .analysis import analyze
    from .runner import run

    run_dir = run(
        Path(a.config),
        results_root=Path(a.results),
        resume=Path(a.resume) if a.resume else None,
        only_models=a.models.split(",") if a.models else None,
        persona_count=a.personas,
    )
    md = analyze(run_dir)
    print(f"\nDone. Results: {run_dir}\nSummary:  {md}")


def cmd_analyze(a):
    from .analysis import analyze

    print(analyze(Path(a.run_dir)).read_text())


def cmd_doctor(a):
    from .llm import LLMError, OllamaClient
    from .runner import load_config, model_specs

    client = OllamaClient(a.host)
    try:
        print(f"✓ Ollama {client.version()} is running at {client.host}")
    except LLMError as e:
        print(f"✗ {e}\n  Install Ollama from https://ollama.com and start it.")
        raise SystemExit(1)
    have = client.list_models()
    if a.config:
        need = [m.name for m in model_specs(load_config(Path(a.config)))]
        for name in need:
            print(f"{'✓' if name in have else '✗'} {name}" + ("" if name in have else f"   → ollama pull {name}"))
    else:
        print("Downloaded models:", ", ".join(sorted(have)) or "none")


def cmd_personas(a):
    from .personas import generate, system_prompt

    for p in generate(a.n, a.seed)[: a.show]:
        print(f"--- {p.id}: {p.short}")
        print(system_prompt(p), "\n")


def main():
    ap = argparse.ArgumentParser(prog="simlab", description="Social-science experiments on local LLMs.")
    ap.add_argument("--version", action="version", version=f"simlab {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run an experiment config")
    r.add_argument("config", help="e.g. experiments/ultimatum-quick.toml")
    r.add_argument("--models", help="comma-separated subset of the config's models")
    r.add_argument("--personas", type=int, help="override the number of personas")
    r.add_argument("--resume", metavar="RUN_DIR", help="continue an interrupted run")
    r.add_argument("--results", default="results", help="folder for run outputs (default: results)")
    r.set_defaults(func=cmd_run)

    an = sub.add_parser("analyze", help="(re)build summary.md for a run")
    an.add_argument("run_dir")
    an.set_defaults(func=cmd_analyze)

    d = sub.add_parser("doctor", help="check Ollama and which models are missing")
    d.add_argument("config", nargs="?")
    d.add_argument("--host", default="http://127.0.0.1:11434")
    d.set_defaults(func=cmd_doctor)

    p = sub.add_parser("personas", help="print sample personas")
    p.add_argument("--n", type=int, default=50)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--show", type=int, default=3)
    p.set_defaults(func=cmd_personas)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
