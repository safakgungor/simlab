"""Turns records.jsonl into summary.json + summary.md."""

from __future__ import annotations

import bisect
import json
import math
import random
import statistics as st
import tomllib
from collections import defaultdict
from pathlib import Path

from .baselines import GAME_THEORY, ULTIMATUM_HUMANS
from .personas import TRAITS


# -- small stats helpers (stdlib only) -----------------------------------
def mean_ci(values: list[float], n_boot: int = 2000, seed: int = 0) -> tuple[float, float, float] | None:
    """Mean with a bootstrap 95% confidence interval."""
    if not values:
        return None
    m = st.fmean(values)
    if len(values) < 2:
        return (m, m, m)
    rng = random.Random(seed)
    n = len(values)
    boots = sorted(st.fmean(rng.choices(values, k=n)) for _ in range(n_boot))
    return (m, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1])


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3 or len(set(x)) < 2 or len(set(y)) < 2:
        return None
    mx, my = st.fmean(x), st.fmean(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def pct(x: float) -> str:
    return "–" if x is None else f"{x:.0f}%"


def ci_str(ci) -> str:
    return "–" if ci is None else f"{ci[0]:.1f}% [{ci[1]:.1f}–{ci[2]:.1f}]"


# -- loading -------------------------------------------------------------
def load_run(run_dir: Path):
    records = [json.loads(l) for l in open(run_dir / "records.jsonl") if l.strip()]
    personas = {p["id"]: p for p in json.loads((run_dir / "personas.json").read_text())}
    meta = json.loads((run_dir / "run.json").read_text())
    with open(run_dir / "config.toml", "rb") as f:
        cfg = tomllib.load(f)
    return records, personas, meta, cfg


# -- ultimatum -----------------------------------------------------------
def analyze_ultimatum(records, personas, meta) -> dict:
    labels = {m["name"]: m["label"] for m in meta["models"]}
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in records:
        groups[(r["model"], r["stake"])].append(r)

    out = {"models": labels, "humans": ULTIMATUM_HUMANS, "game_theory": GAME_THEORY, "cells": []}
    for (model, stake), recs in sorted(groups.items(), key=lambda kv: (list(labels).index(kv[0][0]) if kv[0][0] in labels else 99, kv[0][1])):
        cell = {"model": model, "label": labels.get(model, model), "stake": stake}
        for who, is_base in (("personas", False), ("baseline", True)):
            rs = [r for r in recs if r["baseline"] == is_base]
            if not rs:
                continue
            g: dict = {}
            prop = [r for r in rs if r["task"] == "propose"]
            mins = [r for r in rs if r["task"] == "min_accept"]
            resp = [r for r in rs if r["task"] == "respond"]
            offers = [100 * r["value"] / stake for r in prop if r["valid"]]
            mas = [100 * r["value"] / stake for r in mins if r["valid"]]

            g["n_participants"] = len({r["participant"] for r in rs})
            g["invalid_pct"] = 100 * sum(not r["valid"] for r in rs) / len(rs)
            g["offer_mean_ci"] = mean_ci(offers)
            g["offer_median"] = st.median(offers) if offers else None
            g["offer_fair_pct"] = 100 * sum(abs(o - 50) < 0.5 for o in offers) / len(offers) if offers else None
            g["offer_low_pct"] = 100 * sum(o <= 20 for o in offers) / len(offers) if offers else None
            g["offer_over_half_pct"] = 100 * sum(o > 50.5 for o in offers) / len(offers) if offers else None
            g["offer_hist"] = histogram(offers)
            g["min_accept_mean_ci"] = mean_ci(mas)

            # rejection rate for each concrete offer
            by_offer: dict[int, list[str]] = defaultdict(list)
            for r in resp:
                if r["valid"]:
                    by_offer[r["offer"]].append(r["value"])
            g["reject_rate_by_offer_pct"] = {
                f"{100 * o / stake:.0f}": 100 * v.count("reject") / len(v) for o, v in sorted(by_offer.items())
            }

            # do they keep their word? (respond decisions vs. stated minimum)
            ma_of = {r["participant"]: r["value"] for r in mins if r["valid"] and r["rep"] == 0}
            checks = [
                (r["value"] == "accept") == (r["offer"] >= ma_of[r["participant"]])
                for r in resp if r["valid"] and r["rep"] == 0 and r["participant"] in ma_of
            ]
            g["consistency_pct"] = 100 * sum(checks) / len(checks) if checks else None

            # if every proposer met every responder: how often would the deal go through?
            raw_offers = [r["value"] for r in prop if r["valid"]]
            raw_mins = sorted(r["value"] for r in mins if r["valid"])
            if raw_offers and raw_mins:
                acc = [bisect.bisect_right(raw_mins, o) / len(raw_mins) for o in raw_offers]
                g["pairwise_accept_pct"] = 100 * st.fmean(acc)
            else:
                g["pairwise_accept_pct"] = None

            if not is_base:
                g["trait_r"] = trait_correlations(prop, mins, personas, stake)
                g["by_country"] = by_field(prop, personas, stake, "country")
                g["by_income"] = by_field(prop, personas, stake, "income")
                g["quotes"] = quotes(prop, personas, stake)
            cell[who] = g
        out["cells"].append(cell)
    return out


def histogram(values: list[float], width: int = 10) -> dict[str, int]:
    bins = {f"{lo}-{lo + width}": 0 for lo in range(0, 100, width)}
    for v in values:
        lo = min(int(v // width) * width, 100 - width)
        bins[f"{lo}-{lo + width}"] += 1
    return bins


def trait_correlations(prop, mins, personas, stake) -> dict:
    res = {}
    for task, rs in (("offer", prop), ("min_accept", mins)):
        rs = [r for r in rs if r["valid"] and r["participant"] in personas]
        res[task] = {
            t: pearson([personas[r["participant"]]["traits"][t] for r in rs], [100 * r["value"] / stake for r in rs])
            for t in TRAITS
        }
    return res


def by_field(prop, personas, stake, field: str) -> dict:
    vals: dict[str, list[float]] = defaultdict(list)
    for r in prop:
        if r["valid"] and r["participant"] in personas:
            vals[personas[r["participant"]][field]].append(100 * r["value"] / stake)
    return {k: {"mean": st.fmean(v), "n": len(v)} for k, v in sorted(vals.items(), key=lambda kv: -st.fmean(kv[1]))}


def quotes(prop, personas, stake, k: int = 3) -> dict:
    rs = sorted((r for r in prop if r["valid"] and r["reasoning"]), key=lambda r: r["value"])

    def fmt(r):
        p = personas[r["participant"]]
        return {
            "who": f"{p['name']}, {p['age']}, {p['occupation']} from {p['country']}",
            "offer_pct": 100 * r["value"] / stake,
            "reasoning": r["reasoning"],
        }

    return {"stingiest": [fmt(r) for r in rs[:k]], "most_generous": [fmt(r) for r in rs[::-1][:k]]}


# -- markdown ------------------------------------------------------------
def to_markdown(s: dict) -> str:
    h = s["humans"]
    lines = ["# Ultimatum game: results", ""]
    lines += [
        f"**Humans:** mean offer ≈ {h['mean_offer_pct']}%, rejection rate ≈ {h['rejection_rate_pct']}% "
        f"({h['source']})  ",
        f"**Game theory:** offer ≈ {GAME_THEORY['mean_offer_pct']}%, accept anything.",
        "",
    ]
    for stake in sorted({c["stake"] for c in s["cells"]}):
        lines += [f"## Stake ${stake:,}", ""]
        lines += [
            "| Model | Who | Mean offer [95% CI] | 50/50 | ≤20% | Min accept | Reject @10% | Reject @20% | Deals made | Keeps word | Invalid |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for c in [c for c in s["cells"] if c["stake"] == stake]:
            for who in ("personas", "baseline"):
                g = c.get(who)
                if not g:
                    continue
                rr = g["reject_rate_by_offer_pct"]
                lines.append(
                    f"| {c['label']} | {who} (n={g['n_participants']}) | {ci_str(g['offer_mean_ci'])} | "
                    f"{pct(g['offer_fair_pct'])} | {pct(g['offer_low_pct'])} | "
                    f"{pct(g['min_accept_mean_ci'][0] if g['min_accept_mean_ci'] else None)} | "
                    f"{pct(rr.get('10'))} | {pct(rr.get('20'))} | {pct(g['pairwise_accept_pct'])} | "
                    f"{pct(g['consistency_pct'])} | {g['invalid_pct']:.1f}% |"
                )
        lines.append("")

        lines += ["### Does personality matter? (correlation of trait with offer %)", ""]
        lines += ["| Model | " + " | ".join(t[:5].capitalize() for t in TRAITS) + " |", "|---|" + "---|" * len(TRAITS)]
        for c in [c for c in s["cells"] if c["stake"] == stake and "personas" in c]:
            r = c["personas"]["trait_r"]["offer"]
            lines.append(f"| {c['label']} | " + " | ".join("–" if r[t] is None else f"{r[t]:+.2f}" for t in TRAITS) + " |")
        lines.append("")

        lines += ["### What they said", ""]
        for c in [c for c in s["cells"] if c["stake"] == stake and "personas" in c]:
            q = c["personas"]["quotes"]
            lines.append(f"**{c['label']}**")
            for tag in ("stingiest", "most_generous"):
                for item in q[tag][:2]:
                    lines.append(f"- {item['offer_pct']:.0f}% — *{item['who']}*: “{item['reasoning']}”")
            lines.append("")
    return "\n".join(lines)


def analyze(run_dir: Path) -> Path:
    records, personas, meta, cfg = load_run(run_dir)
    game = cfg.get("experiment", {}).get("game", "ultimatum")
    if game != "ultimatum":
        raise SystemExit(f"No analysis for game {game!r} yet")
    summary = analyze_ultimatum(records, personas, meta)
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    md = to_markdown(summary)
    (run_dir / "summary.md").write_text(md)
    return run_dir / "summary.md"
