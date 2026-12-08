"""Runs an experiment config: builds jobs, calls the model, writes records.jsonl.

Runs are resumable: re-running with --resume skips jobs already in records.jsonl,
so an overnight run can be stopped and continued at any time.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import threading
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

from . import personas as personas_mod
from .games import Job, get_game
from .llm import LLMError, ModelSpec, OllamaClient, THINK_VALUES


def load_config(path: Path) -> dict:
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    cfg.setdefault("experiment", {})
    cfg.setdefault("personas", {})
    cfg.setdefault("ollama", {})
    if not cfg.get("models"):
        raise SystemExit(f"{path}: no [[models]] listed")
    return cfg


def model_specs(cfg: dict, only: list[str] | None = None) -> list[ModelSpec]:
    specs = []
    for m in cfg["models"]:
        # Default "off": many small models think silently by default, burn the token budget
        # and return nothing. Models without a thinking switch simply ignore it.
        think = str(m.get("think", "off"))
        if think not in THINK_VALUES:
            raise SystemExit(f"Model {m['name']}: think must be one of {list(THINK_VALUES)}")
        options = dict(m.get("options", {}))
        # Ollama reserves memory for the model's full context window (often 128k+ tokens) unless
        # told otherwise. Our prompts are short, so a small window saves many GB of RAM and does
        # not change any answer.
        options.setdefault("num_ctx", int(cfg.get("experiment", {}).get("num_ctx", 4096)))
        specs.append(ModelSpec(name=m["name"], think=think, label=m.get("label"), options=options))
    if only:
        specs = [s for s in specs if s.name in only]
        if not specs:
            raise SystemExit(f"None of {only} are in the config's [[models]]")
    return specs


def job_seed(run_seed: int, key: str, attempt: int) -> int:
    h = hashlib.sha256(f"{run_seed}|{key}|{attempt}".encode()).hexdigest()
    return int(h[:8], 16)


def read_done(records_path: Path) -> set[str]:
    done = set()
    if records_path.exists():
        with open(records_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        done.add(json.loads(line)["key"])
                    except (json.JSONDecodeError, KeyError):
                        pass
    return done


def run_job(client: OllamaClient, job: Job, exp: dict) -> dict:
    retries = exp.get("retries", 3)
    errors = []
    for attempt in range(retries):
        try:
            res = client.chat_json(
                job.model, job.system, job.user, job.schema,
                seed=job_seed(exp.get("seed", 42), job.key, attempt),
                temperature=exp.get("temperature", 0.8),
                max_tokens=exp.get("max_tokens", 1024),
            )
        except LLMError as e:
            errors.append(str(e))
            if "Cannot reach Ollama" in str(e):
                raise
            continue
        if res.data is None:
            errors.append(f"unparseable output: {res.raw[:200]!r}")
            continue
        try:
            value = job.validate(res.data)
        except ValueError as e:
            errors.append(str(e))
            continue
        return {
            "valid": True,
            "value": value,
            "reasoning": str(res.data.get("reasoning", ""))[:1000],
            "thinking": res.thinking[:4000],
            "attempts": attempt + 1,
            "eval_count": res.eval_count,
            "seconds": round(res.seconds, 2),
            "errors": errors,
        }
    return {"valid": False, "value": None, "reasoning": "", "thinking": "", "attempts": retries, "errors": errors}


def physical_memory_bytes() -> int:
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (ValueError, OSError, AttributeError):
        return 16 * 2**30


class MemoryGuard:
    """Stops a loaded model from eating all memory during a long run.

    Some Ollama back ends (seen with the MLX runner in Ollama 0.40) keep growing a model's
    memory with every request. Once it no longer fits in RAM, macOS swaps it to disk and
    can fill the disk. Between batches we look at the model's size; if it has grown well
    past its size right after loading, or past a share of the machine's RAM, we unload it.
    Ollama loads it again, fresh, on the next request. Results are unaffected.
    """

    def __init__(self, client: OllamaClient, ocfg: dict):
        self.client = client
        self.max_batch = int(ocfg.get("check_every", 100))
        self.growth = float(ocfg.get("max_growth_gb", 4)) * 2**30
        self.cap = float(ocfg.get("max_memory_share", 0.6)) * physical_memory_bytes()
        self.min_free_disk = float(ocfg.get("min_free_disk_gb", 10)) * 2**30
        self.reloads = 0
        self.start_model()

    def start_model(self) -> None:
        self.base = 0          # size right after loading (0 = not measured yet)
        self.calls = 0         # calls since that measurement
        self.batch = self.max_batch
        self.last = 0          # size of the last batch sent

    def next_batch(self, parallel: int) -> int:
        # Right after a (re)load, send one small batch so the fresh size is measured early.
        self.last = self.batch if self.base else max(parallel, 1)
        return self.last

    def _learn_rate(self, size: int, parallel_floor: int = 4) -> None:
        # Fit the batch to how fast this model leaks, so it never grows much past the limit.
        per_call = (size - self.base) / max(self.calls, 1)
        if per_call > 0:
            fit = int(0.8 * self.growth / per_call)
            self.batch = max(parallel_floor, min(self.max_batch, fit))

    def check(self, model: str, run_dir: Path) -> None:
        free = shutil.disk_usage(run_dir).free
        if free < self.min_free_disk:
            self.release(model)
            raise SystemExit(
                f"\nOnly {free / 2**30:.1f} GB of disk left, so the run paused to protect the computer "
                f"(limit: min_free_disk_gb). Free some space, then continue with: --resume {run_dir}"
            )
        try:
            size = self.client.loaded_bytes(model)
        except LLMError:
            return
        if not size:
            return
        if not self.base:
            self.base, self.calls = size, 0  # first look after a fresh load
            return
        self.calls += self.last
        too_big = size > self.cap and size > self.base * 1.1  # never loop on a model that is simply large
        if size > self.base + self.growth or too_big:
            self._learn_rate(size)
            self.reloads += 1
            sys.stdout.write(
                f"\n  memory: {model} grew to {size / 2**30:.1f} GB "
                f"(fresh: {self.base / 2**30:.1f} GB) -> reloading it (#{self.reloads}, "
                f"next checks every {self.batch} calls)\n"
            )
            self.release(model)
            self.base, self.calls = 0, 0
        elif self.calls >= self.max_batch:
            self._learn_rate(size)  # also tighten early, before the first overshoot

    def release(self, model: str) -> None:
        try:
            self.client.unload(model)
        except LLMError:
            pass


def new_run_dir(results_root: Path, name: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    d = results_root / f"{name}-{stamp}"
    d.mkdir(parents=True, exist_ok=False)
    return d


def run(config_path: Path, *, results_root: Path, resume: Path | None = None,
        only_models: list[str] | None = None, persona_count: int | None = None) -> Path:
    cfg = load_config(config_path)
    exp = cfg["experiment"]
    pcfg = cfg["personas"]
    if persona_count is not None:
        pcfg["count"] = persona_count

    client = OllamaClient(cfg["ollama"].get("host", "http://127.0.0.1:11434"))
    try:
        print(f"Ollama {client.version()} at {client.host}")
    except LLMError as e:
        raise SystemExit(str(e))

    models = model_specs(cfg, only_models)
    available = client.list_models()
    missing = [m.name for m in models if m.name not in available]
    if missing:
        print("These models are not downloaded yet:")
        for name in missing:
            print(f"  ollama pull {name}")
        raise SystemExit(1)

    people = personas_mod.generate(pcfg.get("count", 50), pcfg.get("seed", 42))
    baseline_reps = pcfg.get("baseline_reps", 20)
    game = get_game(exp.get("game", "ultimatum"))
    jobs = game.build_jobs(cfg, models, people, baseline_reps)

    if resume:
        run_dir = resume
        print(f"Resuming {run_dir}")
    else:
        run_dir = new_run_dir(results_root, exp.get("name", "experiment"))
        shutil.copy(config_path, run_dir / "config.toml")
        meta = {
            "config": str(config_path),
            "started": datetime.now().isoformat(timespec="seconds"),
            "ollama_version": client.version(),
            "persona_count": len(people),
            "baseline_reps": baseline_reps,
            "models": [{"name": m.name, "label": m.display, "think": m.think} for m in models],
        }
        (run_dir / "run.json").write_text(json.dumps(meta, indent=2))
        (run_dir / "personas.json").write_text(
            json.dumps([p.to_dict() for p in people], indent=2, ensure_ascii=False)
        )

    records_path = run_dir / "records.jsonl"
    done = read_done(records_path)
    todo = [j for j in jobs if j.key not in done]
    print(f"{len(jobs)} calls in total, {len(done)} already done, {len(todo)} to run.")

    lock = threading.Lock()
    parallel = exp.get("parallel", 4)
    guard = MemoryGuard(client, cfg["ollama"])
    with open(records_path, "a") as out:
        for model in models:
            mjobs = [j for j in todo if j.model.name == model.name]
            if not mjobs:
                continue
            print(f"\n▶ {model.display}  ({len(mjobs)} calls)")
            guard.start_model()
            t0 = time.time()
            n_done = n_bad = 0
            with ThreadPoolExecutor(max_workers=parallel) as pool:
                # Jobs go out in batches so memory can be checked between them (see MemoryGuard).
                b = 0
                while b < len(mjobs):
                    batch = mjobs[b:b + guard.next_batch(parallel)]
                    b += len(batch)
                    futures = {pool.submit(run_job, client, j, exp): j for j in batch}
                    for fut in as_completed(futures):
                        job = futures[fut]
                        try:
                            result = fut.result()
                        except LLMError as e:
                            pool.shutdown(cancel_futures=True)
                            raise SystemExit(f"\n{e}\nProgress is saved. Continue with: --resume {run_dir}")
                        rec = {
                            "key": job.key,
                            "model": job.model.name,
                            "participant": job.participant_id,
                            "task": job.task,
                            **job.meta,
                            **result,
                        }
                        with lock:
                            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                            out.flush()
                        n_done += 1
                        n_bad += 0 if result["valid"] else 1
                        rate = n_done / max(time.time() - t0, 1e-6)
                        eta = (len(mjobs) - n_done) / rate if rate else 0
                        sys.stdout.write(
                            f"\r  {n_done}/{len(mjobs)}  {rate:.1f}/s  invalid {n_bad}  ETA {eta/60:.0f} min   "
                        )
                        sys.stdout.flush()
                    guard.check(model.name, run_dir)
            guard.release(model.name)
            print()
    return run_dir
