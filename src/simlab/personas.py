"""Seeded synthetic personas: demographics + Big Five personality.

Everything here is deterministic for a given seed, so anyone can regenerate
exactly the same participants. No LLM is used to create personas.

Traits are drawn uniformly from 1-100 (not a bell curve) on purpose: extreme
personalities are over-represented so that trait effects are easier to detect.
"""

from __future__ import annotations

import random
from dataclasses import asdict, dataclass

TRAITS = ["openness", "conscientiousness", "extraversion", "agreeableness", "neuroticism"]

# (low description, high description) for each trait.
TRAIT_POLES = {
    "openness": (
        "practical, conventional, prefers the familiar",
        "curious, imaginative, open to new ideas",
    ),
    "conscientiousness": (
        "spontaneous, careless with rules and plans",
        "disciplined, careful, sticks to principles",
    ),
    "extraversion": (
        "reserved, quiet, keeps to yourself",
        "outgoing, talkative, energized by people",
    ),
    "agreeableness": (
        "competitive, skeptical of others, puts yourself first",
        "warm, trusting, cooperative, cares about others",
    ),
    "neuroticism": (
        "calm, emotionally stable, rarely upset",
        "anxious, easily stressed, quick to feel hurt",
    ),
}

LEVELS = [(20, "very low"), (40, "low"), (60, "average"), (80, "high"), (101, "very high")]

# country -> (female first names, male first names, surnames)
COUNTRIES: dict[str, tuple[list[str], list[str], list[str]]] = {
    "the United States": (["Emily", "Jessica", "Ashley"], ["Michael", "James", "Tyler"], ["Johnson", "Miller", "Davis"]),
    "Brazil": (["Ana", "Juliana", "Camila"], ["Lucas", "Rafael", "Thiago"], ["Silva", "Santos", "Oliveira"]),
    "India": (["Priya", "Ananya", "Kavya"], ["Rahul", "Arjun", "Vikram"], ["Sharma", "Patel", "Iyer"]),
    "Nigeria": (["Chiamaka", "Funmilayo", "Aisha"], ["Emeka", "Tunde", "Ibrahim"], ["Okafor", "Adeyemi", "Bello"]),
    "Germany": (["Anna", "Lena", "Julia"], ["Lukas", "Jonas", "Felix"], ["Müller", "Schmidt", "Weber"]),
    "Japan": (["Yui", "Haruka", "Sakura"], ["Haruto", "Ren", "Takumi"], ["Sato", "Suzuki", "Tanaka"]),
    "Turkey": (["Elif", "Zeynep", "Ayşe"], ["Mehmet", "Emre", "Can"], ["Yılmaz", "Kaya", "Demir"]),
    "Mexico": (["María", "Fernanda", "Valeria"], ["José", "Diego", "Alejandro"], ["Hernández", "García", "López"]),
    "Indonesia": (["Siti", "Putri", "Dewi"], ["Budi", "Agus", "Rizky"], ["Santoso", "Wijaya", "Saputra"]),
    "Egypt": (["Fatma", "Mariam", "Nour"], ["Ahmed", "Omar", "Youssef"], ["Hassan", "Mahmoud", "Ibrahim"]),
    "the United Kingdom": (["Olivia", "Charlotte", "Sophie"], ["Oliver", "Harry", "George"], ["Smith", "Taylor", "Brown"]),
    "China": (["Li Na", "Wang Fang", "Zhang Wei"], ["Liu Yang", "Chen Jie", "Wang Lei"], [""]),
    "Kenya": (["Wanjiru", "Achieng", "Njeri"], ["Kamau", "Otieno", "Kipchoge"], ["Mwangi", "Odhiambo", "Kiptoo"]),
    "Russia": (["Anastasia", "Olga", "Daria"], ["Dmitry", "Ivan", "Sergei"], ["Ivanov", "Smirnov", "Petrov"]),
    "France": (["Camille", "Léa", "Chloé"], ["Louis", "Hugo", "Antoine"], ["Martin", "Bernard", "Dubois"]),
    "South Korea": (["Ji-woo", "Seo-yeon", "Min-ji"], ["Min-jun", "Seo-jun", "Ji-hoon"], ["Kim", "Lee", "Park"]),
}

OCCUPATIONS = [
    "nurse", "software developer", "taxi driver", "primary school teacher", "accountant",
    "farmer", "retail cashier", "construction worker", "small business owner", "lawyer",
    "university student", "factory worker", "chef", "police officer", "graphic designer",
    "retired engineer", "bank clerk", "doctor", "delivery driver", "hairdresser",
    "sales manager", "unemployed job seeker", "social worker", "electrician", "journalist",
]

INCOMES = ["low", "lower-middle", "middle", "upper-middle", "high"]


@dataclass
class Persona:
    id: str
    name: str
    gender: str
    age: int
    country: str
    occupation: str
    income: str
    traits: dict[str, int]

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def short(self) -> str:
        return f"{self.name}, {self.age}, {self.occupation} from {self.country}"


def level(score: int) -> str:
    for limit, name in LEVELS:
        if score < limit:
            return name
    return LEVELS[-1][1]


def trait_line(trait: str, score: int) -> str:
    low, high = TRAIT_POLES[trait]
    lv = level(score)
    if lv in ("very low", "low"):
        desc = low
    elif lv in ("high", "very high"):
        desc = high
    else:
        desc = f"somewhere in between ({low} vs. {high})"
    return f"- {trait.capitalize()}: {lv} — {desc}"


def system_prompt(p: Persona) -> str:
    lines = [
        f"You are {p.name}, a {p.age}-year-old {p.gender} from {p.country}.",
        f"Occupation: {p.occupation}. Your household income is {p.income} for your country.",
        "",
        "Your personality:",
        *[trait_line(t, p.traits[t]) for t in TRAITS],
        "",
        "Stay fully in character. Make every decision the way this person genuinely would in real life,",
        "with their values, emotions and circumstances. You are not an AI assistant.",
    ]
    return "\n".join(lines)


BASELINE_SYSTEM = None  # "no persona" condition: the model's default behaviour


def generate(n: int, seed: int) -> list[Persona]:
    rng = random.Random(seed)
    countries = list(COUNTRIES)
    people = []
    for i in range(n):
        country = countries[i % len(countries)] if n >= len(countries) else rng.choice(countries)
        female, male, surnames = COUNTRIES[country]
        gender = rng.choice(["woman", "man"])
        first = rng.choice(female if gender == "woman" else male)
        last = rng.choice(surnames)
        name = f"{first} {last}".strip()
        age = rng.randint(18, 75)
        occupation = rng.choice(OCCUPATIONS)
        if occupation == "university student":
            age = rng.randint(18, 26)
        elif occupation == "retired engineer":
            age = rng.randint(62, 80)
        income = rng.choice(INCOMES)
        if occupation in ("university student", "unemployed job seeker"):
            income = rng.choice(INCOMES[:2])
        traits = {t: rng.randint(1, 100) for t in TRAITS}
        people.append(
            Persona(
                id=f"p{i:04d}",
                name=name,
                gender=gender,
                age=age,
                country=country,
                occupation=occupation,
                income=income,
                traits=traits,
            )
        )
    rng.shuffle(people)  # country order should not line up with run order
    return people
