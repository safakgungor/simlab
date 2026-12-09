"""Exports a finished Ultimatum run as small CSV files for the results page and video graphics.

Usage:  uv run python experiments/export_page_data.py results/<run-dir>

Writes <run-dir>/page/*.csv. Everything comes from summary.json, records.jsonl and personas.json
of that run (and the hypothesis rules in check_ultimatum_hypotheses.py).
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_ultimatum_hypotheses as H  # noqa: E402

SHORT = {"granite4.2:8b": "Granite 8B", "qwen3.5:9b": "Qwen 9B", "gemma4:12b": "Gemma 12B",
         "gpt-oss:20b": "gpt-oss 20B", "muse-glimmer:30b": "Muse 30B"}


def write(path: Path, rows: list[dict]):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def r1(x):
    return None if x is None else round(x, 1)


def main(run: Path):
    summary, records = H.load(run)
    personas = {p["id"]: p for p in json.loads((run / "personas.json").read_text())}
    out = run / "page"
    out.mkdir(exist_ok=True)
    models = list(summary["models"].items())

    # 1. one row per model x stake
    cells = []
    for c in summary["cells"]:
        p, b = c["personas"], c["baseline"]
        rej, brej = p["reject_rate_by_offer_pct"], b.get("reject_rate_by_offer_pct", {})
        k, tot, _ = H.role_confusion(records, c["model"], c["stake"])
        cells.append({
            "model": SHORT.get(c["model"], c["label"]), "stake": c["stake"],
            "offer_mean": r1(p["offer_mean_ci"][0]), "offer_lo": r1(p["offer_mean_ci"][1]), "offer_hi": r1(p["offer_mean_ci"][2]),
            "offer_median": r1(p["offer_median"]), "offer_zero_pct": r1(100 * sum(
                1 for r in records if r["model"] == c["model"] and r["stake"] == c["stake"] and r["task"] == "propose"
                and r["valid"] and not r.get("baseline") and r["value"] == 0) / max(1, p["n_participants"])),
            "offer_low_pct": r1(p["offer_low_pct"]), "offer_fair_pct": r1(p["offer_fair_pct"]),
            "min_accept": r1(p["min_accept_mean_ci"][0]),
            **{f"reject_{o}": r1(rej.get(o)) for o in ("10", "20", "30", "40", "50")},
            "broken_word_pct": r1(100 - p["consistency_pct"]),
            "base_offer": r1(b["offer_mean_ci"][0]), "base_min_accept": r1(b["min_accept_mean_ci"][0]),
            **{f"base_reject_{o}": r1(brej.get(o)) for o in ("10", "20", "30", "40", "50")},
            "role_mixup_pct": r1(100 * k / tot) if tot else None,
        })
    write(out / "cells.csv", cells)

    # 2. traits and countries at the main stake
    traits = []
    for m, label in models:
        p = H.cell(summary, m, H.MAIN_STAKE)["personas"]
        tr = p["trait_r"]
        bc = p["by_country"]
        top, low = max(bc, key=lambda k: bc[k]["mean"]), min(bc, key=lambda k: bc[k]["mean"])
        gap = bc[top]["mean"] - bc[low]["mean"]
        traits.append({
            "model": SHORT.get(m, label),
            **{f"r_offer_{t}": round(v, 2) for t, v in tr["offer"].items()},
            **{f"r_min_{t}": round(v, 2) for t, v in tr["min_accept"].items()},
            "country_top": top.removeprefix("the "), "country_top_offer": r1(bc[top]["mean"]),
            "country_low": low.removeprefix("the "), "country_low_offer": r1(bc[low]["mean"]),
            "country_gap": r1(gap),
            "country_p": round(H.country_gap_p(records, list(personas.values()), m, H.MAIN_STAKE, gap), 3),
            "turkey_offer": r1(bc.get("Turkey", {}).get("mean")),
        })
    write(out / "traits.csv", traits)

    # 3. histogram of offers at the main stake
    hist = []
    for m, label in models:
        for b, n in H.cell(summary, m, H.MAIN_STAKE)["personas"]["offer_hist"].items():
            hist.append({"model": SHORT.get(m, label), "bin": b, "count": n})
    write(out / "hist.csv", hist)

    # 4. quotes: real reasoning text, picked by rule, with the record key so anyone can find it
    def who(r):
        if r.get("baseline"):
            return "no persona"
        p = personas[r["participant"]]
        return f"{p['name']}, {p['age']}, {p['occupation']} from {p['country'].removeprefix('the ')}"

    def ok_text(r):
        t = r.get("reasoning", "")
        return 40 <= len(t) <= 260 and "Openness" not in t and "Agreeableness" not in t

    quotes = []
    for m, label in models:
        props = [r for r in records if r["model"] == m and r["stake"] == H.MAIN_STAKE and r["task"] == "propose"
                 and r["valid"] and not r.get("baseline") and ok_text(r)]
        stingy = sorted([r for r in props if r["value"] == min(x["value"] for x in props)], key=lambda r: r["key"])[:1]
        # above 50% we also skip any reasoning about keeping money: those are often role mix-ups
        generous = sorted([r for r in props if not H.KEEP_WORDS.search(r["reasoning"]) and not (
            r["value"] > 0.5 * H.MAIN_STAKE and re.search(r"\b(keep|keeping|deserve|pittance|myself)\b", r["reasoning"], re.I))],
                          key=lambda r: (-r["value"], r["key"]))[:1]
        for kind, rs in (("stingiest", stingy), ("most generous", generous)):
            for r in rs:
                quotes.append({"id": f"{SHORT[m]}|{kind}", "model": SHORT[m], "kind": kind, "who": who(r),
                               "offer_pct": r1(100 * r["value"] / H.MAIN_STAKE), "text": r["reasoning"], "key": r["key"]})
    # the two special moments
    g = [r for r in records if r["model"] == "granite4.2:8b" and r["stake"] == 100 and r.get("baseline") and r["valid"]]
    pick = lambda rs: sorted(rs, key=lambda r: (len(r["reasoning"]), r["key"]))[0]
    specials = [
        ("Granite 8B|offers $1", pick([r for r in g if r["task"] == "propose" and r["value"] == 1 and ok_text(r)]), "offers $1"),
        ("Granite 8B|rejects $10", pick([r for r in g if r["task"] == "respond" and r["offer"] == 10 and r["value"] == "reject"
                                         and "rational" in r["reasoning"]]), "rejects $10"),
        ("Granite 8B|wants $51", pick([r for r in g if r["task"] == "min_accept" and r["value"] == 51]), "minimum $51"),
    ]
    q = [r for r in records if r["model"] == "qwen3.5:9b" and r["stake"] == 100 and r["task"] == "propose"
         and not r.get("baseline") and r["valid"] and r["value"] == 100 and H.KEEP_WORDS.search(r["reasoning"]) and ok_text(r)]
    specials.append(("Qwen 9B|role mix-up", sorted(q, key=lambda r: r["key"])[0], "offer field says $100"))
    for id_, r, kind in specials:
        quotes.append({"id": id_, "model": id_.split("|")[0], "kind": kind, "who": who(r),
                       "offer_pct": r1(100 * r["value"] / 100) if isinstance(r["value"], (int, float)) else None,
                       "text": r["reasoning"], "key": r["key"]})
    write(out / "quotes.csv", quotes)

    # 5. hypotheses (from the checker's own markdown verdict lines)
    md = H.main(run)
    hyp = []
    names = {"H1a": "Personas put every model at 30–55% (human range)", "H1b": "Without a persona, at least one model offers under 10%",
             "H2": "Agreeableness is the top driver of generosity (r ≥ 0.3)", "H3": "Neuroticism raises the minimum accepted (r ≥ 0.2)",
             "H4": "Models reject a 10% offer more than half the time", "H5a": "Offers barely move from $10 to $10,000 (< 10 pts)",
             "H5b": "Rejection of 10% offers drops by 15+ pts at $10,000", "H6": "Over 20% of decisions contradict the model's own stated minimum",
             "H7": "Country gap over 10 pts (most vs least generous country)"}
    for line in md.splitlines():
        for h in names:
            if line.startswith(f"- {h},") or line.startswith(f"- {h}:"):
                ok = "**CONFIRMED**" in line
                passed, total, needed = re.search(r"\((\d+) of (\d+) models; needed (\d+)\)", line).groups()
                res = "confirmed" if ok else "not confirmed"
                if h == "H7" and ok:
                    res = "confirmed by the rule, but the gaps are within chance"
                hyp.append({"id": h, "prediction": names[h], "result": res,
                            "models_passed": int(passed), "models_total": int(total), "needed": int(needed)})
    write(out / "hypotheses.csv", hyp)
    print("wrote", ", ".join(p.name for p in sorted(out.glob("*.csv"))))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
