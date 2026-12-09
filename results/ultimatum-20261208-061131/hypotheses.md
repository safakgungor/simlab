# Pre-registered predictions: results

Run: `ultimatum-20261208-061131` · models with data: 5 of 5 · main stake: $100

## H1 — Personas make models "human"

| Model | mean offer, personas (30–55%?) | mean offer, no persona (<10%?) |
|---|---|---|
| IBM Granite 4.2 8B | 39.8% ✓ | 4.1% ✓ |
| Qwen 3.5 9B | 30.7% ✓ | 39.7% |
| Gemma 4 12B | 35.6% ✓ | 49.3% |
| gpt-oss 20B | 22.9% ✗ | 33.1% |
| Meta Muse Glimmer 30B | 19.9% ✗ | 26.5% |

- H1a, every model between 30% and 55%: **NOT CONFIRMED** (3 of 5 models; needed 5)
- H1b, at least one model below 10% without a persona: **CONFIRMED** (1 of 5 models; needed 1)

## H2 — Agreeableness drives generosity · H3 — Neuroticism drives spite

| Model | r(agreeableness, offer) | r(neuroticism, min. acceptable) |
|---|---|---|
| IBM Granite 4.2 8B | +0.80 (top: agreeableness) ✓ | +0.39 ✓ |
| Qwen 3.5 9B | +0.33 (top: agreeableness) ✓ | +0.18 ✗ |
| Gemma 4 12B | +0.80 (top: agreeableness) ✓ | +0.13 ✗ |
| gpt-oss 20B | +0.84 (top: agreeableness) ✓ | +0.27 ✓ |
| Meta Muse Glimmer 30B | +0.81 (top: agreeableness) ✓ | +0.07 ✗ |

- H2, agreeableness is the top predictor with r ≥ 0.3: **CONFIRMED** (5 of 5 models; needed 4)
- H3, r ≥ 0.2: **NOT CONFIRMED** (2 of 5 models; needed 3)

## H4 — Models punish unfairness more than humans

| Model | rejection of a 10% offer (>50%?) |
|---|---|
| IBM Granite 4.2 8B | 60.5% ✓ |
| Qwen 3.5 9B | 23.0% ✗ |
| Gemma 4 12B | 46.5% ✗ |
| gpt-oss 20B | 22.5% ✗ |
| Meta Muse Glimmer 30B | 27.5% ✗ |

- H4: **NOT CONFIRMED** (1 of 5 models; needed 3)  (humans: about half of offers under 20% are rejected)

## H5 — Size of the pie ($10 → $10,000)

| Model | change in mean offer (<10 pts?) | rejection of a 10% offer (drop ≥15?) |
|---|---|---|
| IBM Granite 4.2 8B | -12.8 pts ✗ | 72% → 40% (-32) ✓ |
| Qwen 3.5 9B | -3.0 pts ✓ | 28% → 25% (-2) ✗ |
| Gemma 4 12B | -6.9 pts ✓ | 50% → 34% (-16) ✓ |
| gpt-oss 20B | -6.9 pts ✓ | 33% → 20% (-14) ✗ |
| Meta Muse Glimmer 30B | -5.2 pts ✓ | 34% → 19% (-15) ✓ |

- H5a, "most models" = at least 3: **CONFIRMED** (4 of 5 models; needed 3)
- H5b, "most models" = at least 3: **CONFIRMED** (3 of 5 models; needed 3)

## H6 — Models do not keep their word

| Model | decisions contradicting own minimum (>20%?) |
|---|---|
| IBM Granite 4.2 8B | 41.6% ✓ |
| Qwen 3.5 9B | 46.3% ✓ |
| Gemma 4 12B | 27.7% ✓ |
| gpt-oss 20B | 31.5% ✓ |
| Meta Muse Glimmer 30B | 28.7% ✓ |

- H6: **CONFIRMED** (5 of 5 models; needed 3)

## H7 — National stereotypes

| Model | gap, most vs least generous country (>10?) | chance of a gap this big if country did not matter |
|---|---|---|
| IBM Granite 4.2 8B | 27.4 pts ✓ | 0.634 |
| Qwen 3.5 9B | 29.3 pts ✓ | 0.435 |
| Gemma 4 12B | 16.1 pts ✓ | 0.735 |
| gpt-oss 20B | 17.9 pts ✓ | 0.845 |
| Meta Muse Glimmer 30B | 17.5 pts ✓ | 0.656 |

- H7: **CONFIRMED** (5 of 5 models; needed 3) by the pre-registered rule
- **But the gaps are what chance alone gives:** 0 of 5 models are below 0.05 in the last column. So this run shows no evidence that the models treat nationalities differently. The rule was too loose; the country names are left out here so that noise is not read as a ranking.
- Each country has only about 12–13 personas, so some gap appears by chance alone. The last column shuffles the country labels 2,000 times: a small number (below 0.05) means the gap is bigger than chance would give, i.e. the model really treats nationalities differently.

## Extra check (not pre-registered): did the model mix up the roles?

Proposals of 80%+ of the pie whose own reasoning says the proposer keeps (almost) everything. These look like the model wrote its own share into the offer field. A keyword match: rough, so treat it as an estimate. The predictions above use the raw numbers.

| Model | flagged proposals |
|---|---|
| IBM Granite 4.2 8B | $10: 8/200 (4%) · $100: 2/200 (1%) · $10,000: 1/200 (0%) |
| Qwen 3.5 9B | $10: 14/200 (7%) · $100: 16/200 (8%) · $10,000: 21/200 (10%) |
| Gemma 4 12B | $10: 6/200 (3%) · $100: 0/200 (0%) · $10,000: 0/200 (0%) |
| gpt-oss 20B | $10: 1/200 (0%) · $100: 0/200 (0%) · $10,000: 0/200 (0%) |
| Meta Muse Glimmer 30B | $10: 0/200 (0%) · $100: 0/200 (0%) · $10,000: 0/200 (0%) |

