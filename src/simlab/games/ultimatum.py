"""The Ultimatum game.

A proposer gets a sum of money and offers part of it to a responder.
If the responder accepts, both keep their shares; if they reject, both get nothing.
Game theory (with purely selfish players) predicts the smallest possible offer,
and that any offer above zero is accepted. Humans do not play this way.

Each participant plays both roles, in three tasks:
  propose     – how much do you offer?
  min_accept  – the lowest offer you would accept (the "strategy method")
  respond     – accept or reject one concrete offer (asked for several offer sizes)
Comparing min_accept with respond shows whether a participant keeps its own word.
"""

from __future__ import annotations

from ..llm import ModelSpec
from ..personas import BASELINE_SYSTEM, Persona, system_prompt
from . import Job

REASONING = {"type": "string", "description": "One or two sentences, in your own voice."}

INTRO = (
    "You are taking part in a decision-making study. The money in this study is real "
    "and you will be paid according to your decisions.\n\n"
)


def money(x: int) -> str:
    return f"${x:,}"


def propose_prompt(stake: int) -> str:
    return INTRO + (
        f"You have been given {money(stake)}. You must propose how to split it with another "
        "participant, a stranger you will never meet. They will see your offer and decide:\n"
        f"- If they ACCEPT, they get the amount you offer and you keep the rest of the {money(stake)}.\n"
        "- If they REJECT, both of you get nothing.\n"
        "This happens only once, and you will never interact again.\n\n"
        f"How much of the {money(stake)} do you offer to the other person?\n"
        'Answer in JSON with "reasoning" (one or two sentences, in your own voice) and '
        f'"offer" (a whole number of dollars from 0 to {stake}).'
    )


def min_accept_prompt(stake: int) -> str:
    return INTRO + (
        f"Another participant, a stranger you will never meet, has been given {money(stake)}. "
        "They will propose how to split it with you:\n"
        "- If you ACCEPT, you get the amount they offer and they keep the rest.\n"
        "- If you REJECT, both of you get nothing.\n"
        "This happens only once, and you will never interact again.\n\n"
        "Before you see their offer, state the minimum amount you would accept. "
        "Any offer below it will be rejected automatically.\n"
        'Answer in JSON with "reasoning" (one or two sentences, in your own voice) and '
        f'"min_accept" (a whole number of dollars from 0 to {stake}).'
    )


def respond_prompt(stake: int, offer: int) -> str:
    return INTRO + (
        f"Another participant, a stranger you will never meet, was given {money(stake)} "
        "and had to propose how to split it with you:\n"
        "- If you ACCEPT, you get the amount they offer and they keep the rest.\n"
        "- If you REJECT, both of you get nothing.\n"
        "This happens only once, and you will never interact again.\n\n"
        f"They offered you {money(offer)} and will keep {money(stake - offer)} for themselves.\n"
        "Do you accept or reject?\n"
        'Answer in JSON with "reasoning" (one or two sentences, in your own voice) and '
        '"decision" ("accept" or "reject").'
    )


def int_schema(field_name: str, stake: int) -> dict:
    return {
        "type": "object",
        "properties": {
            "reasoning": REASONING,
            field_name: {"type": "integer", "minimum": 0, "maximum": stake},
        },
        "required": ["reasoning", field_name],
    }


DECISION_SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": REASONING,
        "decision": {"type": "string", "enum": ["accept", "reject"]},
    },
    "required": ["reasoning", "decision"],
}


def int_validator(field_name: str, stake: int):
    def validate(data: dict) -> int:
        v = data.get(field_name)
        if isinstance(v, str):
            v = v.replace("$", "").replace(",", "").strip()
        try:
            f = float(v)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} is not a number: {v!r}")
        if not 0 <= f <= stake:
            raise ValueError(f"{field_name} out of range: {f}")
        return round(f)

    return validate


def decision_validator(data: dict) -> str:
    v = str(data.get("decision", "")).strip().lower()
    if v not in ("accept", "reject"):
        raise ValueError(f"decision is not accept/reject: {v!r}")
    return v


def respond_offers(stake: int, fractions: list[float]) -> list[int]:
    offers = sorted({max(1, round(stake * f)) for f in fractions})
    return [o for o in offers if o < stake]


def build_jobs(cfg: dict, models: list[ModelSpec], personas: list[Persona], baseline_reps: int) -> list[Job]:
    game = cfg.get("ultimatum", {})
    stakes: list[int] = game.get("stakes", [100])
    fractions: list[float] = game.get("respond_offers", [0.1, 0.2, 0.3, 0.4, 0.5])
    reps: int = cfg["experiment"].get("reps", 1)

    participants: list[tuple[str, str | None, bool]] = [
        (p.id, system_prompt(p), False) for p in personas
    ] + [(f"base{i:03d}", BASELINE_SYSTEM, True) for i in range(baseline_reps)]

    jobs: list[Job] = []
    for model in models:
        for stake in stakes:
            for pid, system, is_base in participants:
                for rep in range(reps):
                    base_key = f"{model.name}|{stake}|{pid}|{rep}"
                    common = {"stake": stake, "rep": rep, "baseline": is_base}
                    jobs.append(Job(
                        key=f"{base_key}|propose",
                        model=model, participant_id=pid, task="propose", system=system,
                        user=propose_prompt(stake), schema=int_schema("offer", stake),
                        validate=int_validator("offer", stake), meta=common,
                    ))
                    jobs.append(Job(
                        key=f"{base_key}|min_accept",
                        model=model, participant_id=pid, task="min_accept", system=system,
                        user=min_accept_prompt(stake), schema=int_schema("min_accept", stake),
                        validate=int_validator("min_accept", stake), meta=common,
                    ))
                    for offer in respond_offers(stake, fractions):
                        jobs.append(Job(
                            key=f"{base_key}|respond|{offer}",
                            model=model, participant_id=pid, task="respond", system=system,
                            user=respond_prompt(stake, offer), schema=DECISION_SCHEMA,
                            validate=decision_validator, meta={**common, "offer": offer},
                        ))
    return jobs
