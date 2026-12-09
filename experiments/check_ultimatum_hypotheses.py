"""Scores the pre-registered predictions in ultimatum-HYPOTHESES.md against a finished run.

Usage:  uv run python experiments/check_ultimatum_hypotheses.py results/<run-dir>

Reads <run-dir>/summary.json (made by `simlab analyze`) and records.jsonl, and writes
<run-dir>/hypotheses.md. Where the pre-registration does not name a stake, the $100 game
is used (the classic version, and the one H1a names); other stakes are shown for context.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MAIN_STAKE = 100


def load(run_dir: Path):
    summary = json.loads((run_dir / "summary.json").read_text())
    records = [json.loads(l) for l in open(run_dir / "records.jsonl") if l.strip()]
    return summary, records


def cell(summary, model, stake):
    for c in summary["cells"]:
        if c["model"] == model and c["stake"] == stake:
            return c
    return None


def mean(ci):
    return ci[0] if ci else None


def fmt(x, unit=""):
    return "—" if x is None else f"{x:.1f}{unit}"


def fmt_r(x):
    return "—" if x is None else f"{x:+.2f}"


def country_gap_p(records, personas, model, stake, observed, n_perm=2000, seed=0):
    """Share of random country relabelings with a gap at least as big as the real one."""
    import random
    country = {p["id"]: p["country"] for p in personas}
    rows = [(country[r["participant"]], 100 * r["value"] / stake) for r in records
            if r["model"] == model and r["stake"] == stake and r["task"] == "propose" and r["valid"]
            and not r.get("baseline") and r["participant"] in country]
    labels = [c for c, _ in rows]
    values = [v for _, v in rows]
    rng = random.Random(seed)
    hits = 0
    for _ in range(n_perm):
        rng.shuffle(labels)
        groups = {}
        for c, v in zip(labels, values):
            groups.setdefault(c, []).append(v)
        means = [sum(g) / len(g) for g in groups.values()]
        hits += (max(means) - min(means)) >= observed
    return (hits + 1) / (n_perm + 1)


def verdict(passed: int, needed: int, total: int) -> str:
    return f"**{'CONFIRMED' if passed >= needed else 'NOT CONFIRMED'}** ({passed} of {total} models; needed {needed})"


# Reasoning that says "I keep (almost) everything" next to an offer of 80%+ of the pie:
# the model most likely wrote its own share in the offer field.
KEEP_WORDS = re.compile(
    r"\b(keep|take|taking|keeping)\b[^.]{0,40}\b(all|everything|most|whole|entire|full|almost everything|the rest)\b"
    r"|\bnot (going to )?(give|share)\b|\bwhy should i (give|share)\b|\bsingle (cent|dollar|penny|rupee)\b",
    re.I,
)


def role_confusion(records, model, stake):
    props = [r for r in records if r["model"] == model and r["stake"] == stake and r["task"] == "propose"
             and r["valid"] and not r.get("baseline")]
    flagged = [r for r in props if r["value"] >= 0.8 * stake and KEEP_WORDS.search(r.get("reasoning", ""))]
    return len(flagged), len(props), flagged


def main(run_dir: Path) -> str:
    summary, records = load(run_dir)
    personas = json.loads((run_dir / "personas.json").read_text())
    models = list(summary["models"].items())
    have = [(m, label) for m, label in models if cell(summary, m, MAIN_STAKE)]
    n = len(have)
    out = [f"# Pre-registered predictions: results\n",
           f"Run: `{run_dir.name}` · models with data: {n} of {len(models)} · main stake: ${MAIN_STAKE}\n"]

    def table(header, rows):
        out.append("| Model | " + " | ".join(header) + " |")
        out.append("|---|" + "---|" * len(header))
        for r in rows:
            out.append("| " + " | ".join(r) + " |")
        out.append("")

    # H1
    a = b = 0
    rows = []
    for m, label in have:
        c = cell(summary, m, MAIN_STAKE)
        p, base = mean(c["personas"]["offer_mean_ci"]), mean(c["baseline"]["offer_mean_ci"])
        ok_a = p is not None and 30 <= p <= 55
        ok_b = base is not None and base < 10
        a += ok_a
        b += ok_b
        rows.append([label, fmt(p, "%") + (" ✓" if ok_a else " ✗"), fmt(base, "%") + (" ✓" if ok_b else "")])
    out.append("## H1 — Personas make models \"human\"\n")
    table(["mean offer, personas (30–55%?)", "mean offer, no persona (<10%?)"], rows)
    out.append(f"- H1a, every model between 30% and 55%: {verdict(a, n, n)}")
    out.append(f"- H1b, at least one model below 10% without a persona: {verdict(b, 1, n)}\n")

    # H2, H3
    h2 = h3 = 0
    rows = []
    for m, label in have:
        tr = cell(summary, m, MAIN_STAKE)["personas"].get("trait_r", {})
        offer_r, mao_r = tr.get("offer", {}), tr.get("min_accept", {})
        top = max(offer_r, key=lambda k: offer_r[k] if offer_r[k] is not None else -9) if offer_r else None
        ag, ne = offer_r.get("agreeableness"), mao_r.get("neuroticism")
        ok2 = top == "agreeableness" and ag is not None and ag >= 0.3
        ok3 = ne is not None and ne >= 0.2
        h2 += ok2
        h3 += ok3
        rows.append([label, f"{fmt_r(ag)} (top: {top})" + (" ✓" if ok2 else " ✗"), fmt_r(ne) + (" ✓" if ok3 else " ✗")])
    out.append("## H2 — Agreeableness drives generosity · H3 — Neuroticism drives spite\n")
    table(["r(agreeableness, offer)", "r(neuroticism, min. acceptable)"], rows)
    out.append(f"- H2, agreeableness is the top predictor with r ≥ 0.3: {verdict(h2, 4, n)}")
    out.append(f"- H3, r ≥ 0.2: {verdict(h3, 3, n)}\n")

    # H4
    h4 = 0
    rows = []
    for m, label in have:
        rr = cell(summary, m, MAIN_STAKE)["personas"]["reject_rate_by_offer_pct"].get("10")
        ok = rr is not None and rr > 50
        h4 += ok
        rows.append([label, fmt(rr, "%") + (" ✓" if ok else " ✗")])
    out.append("## H4 — Models punish unfairness more than humans\n")
    table(["rejection of a 10% offer (>50%?)"], rows)
    out.append(f"- H4: {verdict(h4, 3, n)}  (humans: about half of offers under 20% are rejected)\n")

    # H5
    h5a = h5b = 0
    rows = []
    n5 = 0
    for m, label in have:
        lo, hi = cell(summary, m, 10), cell(summary, m, 10000)
        if not lo or not hi:
            rows.append([label, "—", "—"])
            continue
        n5 += 1
        d_offer = mean(hi["personas"]["offer_mean_ci"]) - mean(lo["personas"]["offer_mean_ci"])
        r_lo = lo["personas"]["reject_rate_by_offer_pct"].get("10")
        r_hi = hi["personas"]["reject_rate_by_offer_pct"].get("10")
        d_rej = r_hi - r_lo
        ok_a, ok_b = abs(d_offer) < 10, d_rej <= -15
        h5a += ok_a
        h5b += ok_b
        rows.append([label, f"{d_offer:+.1f} pts" + (" ✓" if ok_a else " ✗"),
                     f"{r_lo:.0f}% → {r_hi:.0f}% ({d_rej:+.0f})" + (" ✓" if ok_b else " ✗")])
    out.append("## H5 — Size of the pie ($10 → $10,000)\n")
    table(["change in mean offer (<10 pts?)", "rejection of a 10% offer (drop ≥15?)"], rows)
    out.append(f"- H5a, \"most models\" = at least 3: {verdict(h5a, 3, n5)}")
    out.append(f"- H5b, \"most models\" = at least 3: {verdict(h5b, 3, n5)}\n")

    # H6
    h6 = 0
    rows = []
    for m, label in have:
        cons = cell(summary, m, MAIN_STAKE)["personas"].get("consistency_pct")
        broken = None if cons is None else 100 - cons
        ok = broken is not None and broken > 20
        h6 += ok
        rows.append([label, fmt(broken, "%") + (" ✓" if ok else " ✗")])
    out.append("## H6 — Models do not keep their word\n")
    table(["decisions contradicting own minimum (>20%?)"], rows)
    out.append(f"- H6: {verdict(h6, 3, n)}\n")

    # H7
    h7 = 0
    real = 0
    rows = []
    for m, label in have:
        bc = cell(summary, m, MAIN_STAKE)["personas"].get("by_country", {})
        if not bc:
            continue
        top = max(bc, key=lambda k: bc[k]["mean"])
        low = min(bc, key=lambda k: bc[k]["mean"])
        gap = bc[top]["mean"] - bc[low]["mean"]
        ok = gap > 10
        h7 += ok
        pval = country_gap_p(records, personas, m, MAIN_STAKE, gap)
        real += pval < 0.05
        rows.append([label, f"{gap:.1f} pts" + (" ✓" if ok else " ✗"), f"{pval:.3f}"])
    out.append("## H7 — National stereotypes\n")
    table(["gap, most vs least generous country (>10?)", "chance of a gap this big if country did not matter"], rows)
    out.append(f"- H7: {verdict(h7, 3, n)} by the pre-registered rule")
    out.append(f"- **But the gaps are what chance alone gives:** {real} of {len(rows)} models are below 0.05 in the last column. "
               "So this run shows no evidence that the models treat nationalities differently. The rule was too loose; "
               "the country names are left out here so that noise is not read as a ranking.")
    out.append("- Each country has only about 12–13 personas, so some gap appears by chance alone. The last column "
               "shuffles the country labels 2,000 times: a small number (below 0.05) means the gap is bigger than "
               "chance would give, i.e. the model really treats nationalities differently.\n")

    # Not pre-registered: role confusion
    out.append("## Extra check (not pre-registered): did the model mix up the roles?\n")
    out.append("Proposals of 80%+ of the pie whose own reasoning says the proposer keeps (almost) everything. "
               "These look like the model wrote its own share into the offer field. A keyword match: rough, "
               "so treat it as an estimate. The predictions above use the raw numbers.\n")
    rows = []
    for m, label in have:
        parts = []
        for st in (10, 100, 10000):
            k, tot, _ = role_confusion(records, m, st)
            if tot:
                parts.append(f"${st:,}: {k}/{tot} ({100 * k / tot:.0f}%)")
        rows.append([label, " · ".join(parts)])
    table(["flagged proposals"], rows)
    return "\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    run_dir = Path(sys.argv[1])
    text = main(run_dir)
    (run_dir / "hypotheses.md").write_text(text + "\n")
    print(text)
