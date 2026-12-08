# SimLab

Classic social-science experiments, run on small AI models that were given a human personality —
entirely on your own computer.

**Experiment #1: the Ultimatum game.** One player gets $100 and offers part of it to a stranger.
If the stranger rejects, nobody gets anything. Game theory says: offer $1, accept anything.
Humans offer about 40% and reject insulting offers. What do AIs with a "personality" do?

## Try it (≈10 minutes)

1. Install [Ollama](https://ollama.com) and [uv](https://docs.astral.sh/uv/).
2. Download a small model and run the quick experiment:

```bash
git clone <repo-url> simlab && cd simlab
ollama pull qwen3.5:4b
uv run simlab run experiments/ultimatum-quick.toml
```

Results land in `results/<run>/summary.md`. Change anything in the `.toml` file —
number of personas, models, stake sizes — and run it again.

## Reproduce the video

```bash
uv run simlab doctor experiments/ultimatum.toml   # lists the models you still need to pull
uv run simlab run experiments/ultimatum.toml
```

Interrupted? Continue where you stopped: `uv run simlab run experiments/ultimatum.toml --resume results/<run>`

## How it works

- **Personas** (`src/simlab/personas.py`): seeded, so everyone gets the same 200 people — name, age,
  job, country, income, and Big Five personality scores. No AI is used to create them.
- **Baseline**: every model also plays with *no* persona, to show its default behaviour.
- **Three tasks per participant**: make an offer, state the lowest offer you'd accept, and
  accept/reject concrete offers (10–50%). The last two show whether a model keeps its own word.
- **Structured answers**: models must reply in JSON; unusable answers are retried and counted.
- **Human data** for comparison: `src/simlab/baselines.py`.

## Limits

These are language models imitating what they have read about people. They do not tell you how
real humans behave — they tell you what AI *thinks* humans are like.

## License

MIT
