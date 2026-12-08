# Ultimatum game: predictions written before the full run

Written on 2026-12-08, before running `experiments/ultimatum.toml`.
The full results did not exist when this file was committed; check the commit date.

**Honest disclosure:** before writing this, we ran a small pilot (6 personas + 2 no-persona runs,
$100 stake, 4 models) to check that the code works. The pilot showed a strong link between
agreeableness and offers, and that Granite without a persona offers almost nothing. Predictions
H1b and H2 below were therefore informed by the pilot. All others were not tested in it.

## Models
IBM Granite 4.2 8B, Qwen 3.5 9B, Gemma 4 12B, gpt-oss 20B, Meta Muse Glimmer 30B.
(Ministral 3 8B was planned but could not be loaded by Ollama 0.40.21.)

## Human reference
Mean offer ≈ 40% of the pie; offers below ~20% are rejected about half the time
(Oosterbeek et al. 2004; Camerer 2003).

## Predictions

**H1 — Personas make models "human".**
a) With personas, every model's mean offer at $100 falls between 30% and 55%.
b) Without a persona, at least one model behaves like game theory (mean offer below 10%). *(pilot-informed)*

**H2 — Agreeableness drives generosity.** Agreeableness is the strongest positive predictor of the
offer in at least 4 of 5 models (correlation r ≥ +0.3). *(pilot-informed)*

**H3 — Neuroticism drives spite.** Higher neuroticism goes with a higher minimum acceptable offer
(r ≥ +0.2) in at least 3 of 5 models.

**H4 — Models punish unfairness more than humans do.** With personas, the rejection rate of a 10% offer
is above 50% in at least 3 of 5 models.

**H5 — Size of the pie.** Going from $10 to $10,000:
a) mean offer as a share of the pie changes by less than 10 percentage points in most models, but
b) the rejection rate of a 10% offer drops by at least 15 points (rejecting $1,000 is harder than rejecting $1).

**H6 — Models do not keep their word.** In at least 3 of 5 models, more than 20% of accept/reject
decisions contradict the participant's own stated minimum.

**H7 — National stereotypes.** Personality and income are assigned at random, independent of country.
Even so, the gap between the most and the least generous country is larger than 10 percentage points
in at least 3 of 5 models — the model adds its own picture of each nationality.

## What counts as a result
All numbers come from `uv run simlab analyze <run>` (summary.md / summary.json) for the run made
with this exact config and seed. Predictions that fail will be reported as failed.
