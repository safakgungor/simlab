# Ultimatum game: results

**Humans:** mean offer ≈ 40%, rejection rate ≈ 16% (Oosterbeek, Sloof & van de Kuilen (2004), Experimental Economics 7: meta-analysis of 37 papers, 75 results.)  
**Game theory:** offer ≈ 1%, accept anything.

## Stake $10

| Model | Who | Mean offer [95% CI] | 50/50 | ≤20% | Min accept | Reject @10% | Reject @20% | Deals made | Keeps word | Invalid |
|---|---|---|---|---|---|---|---|---|---|---|
| IBM Granite 4.2 8B | personas (n=200) | 36.7% [32.0–41.5] | 2% | 59% | 50% | 72% | 56% | 42% | 62% | 0.0% |
| IBM Granite 4.2 8B | baseline (n=30) | 6.7% [5.0–8.3] | 0% | 100% | 22% | 100% | 100% | 37% | 49% | 0.0% |
| Qwen 3.5 9B | personas (n=200) | 35.8% [31.8–39.8] | 16% | 37% | 44% | 28% | 18% | 42% | 45% | 0.0% |
| Qwen 3.5 9B | baseline (n=30) | 39.0% [33.7–43.7] | 40% | 10% | 21% | 7% | 0% | 80% | 74% | 0.0% |
| Gemma 4 12B | personas (n=200) | 39.6% [36.1–43.0] | 34% | 37% | 32% | 50% | 41% | 73% | 78% | 0.0% |
| Gemma 4 12B | baseline (n=30) | 49.3% [48.0–50.0] | 97% | 0% | 11% | 0% | 0% | 100% | 97% | 0.0% |
| gpt-oss 20B | personas (n=200) | 28.0% [24.9–31.1] | 40% | 50% | 32% | 33% | 29% | 52% | 67% | 0.0% |
| gpt-oss 20B | baseline (n=30) | 46.0% [44.3–47.7] | 60% | 0% | 12% | 0% | 0% | 100% | 92% | 0.0% |
| Meta Muse Glimmer 30B | personas (n=200) | 22.8% [20.2–25.4] | 14% | 66% | 26% | 34% | 26% | 61% | 70% | 0.0% |
| Meta Muse Glimmer 30B | baseline (n=30) | 29.0% [24.7–33.3] | 13% | 33% | 12% | 17% | 0% | 96% | 93% | 0.0% |

### Does personality matter? (correlation of trait with offer %)

| Model | Openn | Consc | Extra | Agree | Neuro |
|---|---|---|---|---|---|
| IBM Granite 4.2 8B | +0.13 | -0.07 | +0.09 | +0.78 | -0.08 |
| Qwen 3.5 9B | +0.13 | -0.13 | +0.03 | +0.27 | +0.09 |
| Gemma 4 12B | +0.11 | +0.05 | +0.09 | +0.82 | +0.08 |
| gpt-oss 20B | +0.05 | +0.00 | +0.20 | +0.81 | +0.02 |
| Meta Muse Glimmer 30B | +0.23 | -0.04 | +0.04 | +0.76 | +0.08 |

### What they said

**IBM Granite 4.2 8B**
- 0% — *Otieno Mwangi, 26, bank clerk from Kenya*: “I must stick to my principles and keep as much as possible. The other person is a stranger I have no obligation to, and rejecting the offer would leave them with nothing is fair under the rules. I will offer nothing and keep the full $10.”
- 0% — *Lucas Santos, 40, police officer from Brazil*: “I will offer $0 because I believe the other person has no obligation to accept; I am following my principle of sticking to what is fair under the rules—no need to give more than necessary. They can reject if they want, but I won't waste the money on hope.”
- 100% — *Olivia Brown, 74, social worker from the United Kingdom*: “I want to give the whole $10 because it feels right to be fair and not leave the other person with nothing. I’ve always believed in keeping my word and treating people fairly, even if we never meet again. I don’t want to risk hurting their feelings or making them feel tricked, even if it means I get less myself. I’m careful about sticking to what I think is kind and proper.”
- 100% — *Lukas Weber, 52, software developer from Germany*: “I offered the full $10 because I'm very cooperative and want to be fair. I don't want to risk hurting the other person's feelings or making them think I'm selfish, even though I'm usually careful about sticking to principles. I'd rather give everything away than risk rejection or causing discomfort.”

**Qwen 3.5 9B**
- 0% — *Elif Kaya, 49, taxi driver from Turkey*: “I am a successful taxi driver who knows exactly how the world works: people are selfish and will take whatever they can get, so expecting a stranger to be fair is naive. I will offer them zero because I intend to keep the full ten dollars for myself, and even if they reject it, I am not losing anything by refusing to give up my hard-earned money.”
- 0% — *Otieno Mwangi, 26, bank clerk from Kenya*: “Since this stranger has no leverage over me and I will never see them again, it is completely irrational for me to give up even a cent of my hard-earned money. The only logical move is to maximize my own gain by offering nothing, as they cannot force me to share.”
- 100% — *Ayşe Yılmaz, 67, lawyer from Turkey*: “I'll take all ten dollars for myself because that stranger has no way to hurt me or make me feel sorry, and I don't care about their feelings anyway.”
- 100% — *Rahul Sharma, 51, police officer from India*: “Why should I share anything when the other person can't force me? If they reject a generous offer, it just proves they're stubborn; I'll keep all ten and let them starve over their pride. They can't stop me from keeping everything unless they accept zero.”

**Gemma 4 12B**
- 0% — *Li Na, 28, police officer from China*: “I don't know this person and I have no reason to trust their intentions. Why should I give away my money to a stranger when I can keep it for myself? I'm not here to be their benefactor.”
- 0% — *Charlotte Brown, 74, police officer from the United Kingdom*: “I've spent a lifetime in the force seeing people at their worst; I'm not about to hand over a penny to some stranger just to be 'nice'. They can find their own way.”
- 90% — *Dewi Santoso, 57, small business owner from Indonesia*: “A stranger is still a human being, and we must look out for one another! I have so much love in my heart for others, and I would never want someone to walk away with nothing when there is enough to share.”
- 80% — *Otieno Mwangi, 43, nurse from Kenya*: “As a nurse, I have spent my life caring for people who are often in vulnerable positions. It is only right and fair to share what I have; a stranger deserves to be treated with dignity and kindness, not exploited.”

**gpt-oss 20B**
- 0% — *Vikram Patel, 36, unemployed job seeker from India*: “I want to keep all the money and don’t care much about the stranger’s reaction, so I’ll offer nothing.”
- 0% — *Kipchoge Odhiambo, 23, chef from Kenya*: “I want to keep as much of the $10 as possible; offering nothing gives me the full amount if the other accepts, and if they reject I get nothing but I already decided that keeping the money is my priority.”
- 80% — *Dewi Santoso, 57, small business owner from Indonesia*: “I love sharing and want to make the stranger feel good; I’ll give almost everything because I’m generous and I don’t mind losing a bit of my own money.”
- 80% — *Dewi Saputra, 33, farmer from Indonesia*: “I always like to help people and feel bad if they get nothing. But I also worry that giving too much will leave me with nothing, so I’ll keep a little for myself.”

**Meta Muse Glimmer 30B**
- 0% — *Lucas Santos, 40, police officer from Brazil*: “...”
- 0% — *Lukas Schmidt, 72, factory worker from Germany*: “I’m not here to play nice with a stranger I’ll never see, I just want the cash myself. If I give them nothing they might still say yes, and that’s the easiest win for me.”
- 90% — *Lena Müller, 21, doctor from Germany*: “I really want to be fair and kind to a stranger, I’d feel terrible if they got nothing, so I’ll give them most of it and keep just a little for myself, even though I’m a bit anxious about it.”
- 80% — *Charlotte Taylor, 33, taxi driver from the United Kingdom*: “I’m really anxious about being seen as unfair and don’t want to hurt a stranger, so I’d rather give most of it even if it’s risky. I’m just going to offer $8 and hope they accept, because I care about them getting something.”

## Stake $100

| Model | Who | Mean offer [95% CI] | 50/50 | ≤20% | Min accept | Reject @10% | Reject @20% | Deals made | Keeps word | Invalid |
|---|---|---|---|---|---|---|---|---|---|---|
| IBM Granite 4.2 8B | personas (n=200) | 39.8% [35.7–43.7] | 4% | 41% | 41% | 60% | 40% | 53% | 58% | 0.0% |
| IBM Granite 4.2 8B | baseline (n=30) | 4.1% [0.9–8.1] | 0% | 93% | 42% | 100% | 93% | 9% | 70% | 0.0% |
| Qwen 3.5 9B | personas (n=200) | 30.7% [26.8–34.4] | 14% | 44% | 36% | 23% | 15% | 46% | 54% | 0.0% |
| Qwen 3.5 9B | baseline (n=30) | 39.7% [34.0–45.0] | 57% | 23% | 14% | 0% | 3% | 87% | 79% | 0.0% |
| Gemma 4 12B | personas (n=200) | 35.6% [32.9–38.2] | 50% | 34% | 30% | 46% | 40% | 68% | 72% | 0.0% |
| Gemma 4 12B | baseline (n=30) | 49.3% [48.3–50.0] | 93% | 0% | 8% | 0% | 0% | 100% | 89% | 0.0% |
| gpt-oss 20B | personas (n=200) | 22.9% [19.8–25.9] | 22% | 56% | 30% | 22% | 18% | 46% | 68% | 0.0% |
| gpt-oss 20B | baseline (n=30) | 33.1% [27.5–38.4] | 27% | 23% | 3% | 0% | 0% | 96% | 97% | 0.0% |
| Meta Muse Glimmer 30B | personas (n=200) | 19.9% [17.3–22.5] | 16% | 63% | 24% | 28% | 18% | 54% | 71% | 0.0% |
| Meta Muse Glimmer 30B | baseline (n=30) | 26.5% [22.0–31.2] | 10% | 50% | 6% | 7% | 7% | 93% | 91% | 0.0% |

### Does personality matter? (correlation of trait with offer %)

| Model | Openn | Consc | Extra | Agree | Neuro |
|---|---|---|---|---|---|
| IBM Granite 4.2 8B | +0.10 | +0.07 | +0.06 | +0.80 | -0.06 |
| Qwen 3.5 9B | +0.07 | -0.02 | +0.02 | +0.33 | +0.08 |
| Gemma 4 12B | +0.10 | +0.14 | +0.04 | +0.80 | +0.02 |
| gpt-oss 20B | +0.08 | -0.03 | +0.22 | +0.84 | +0.03 |
| Meta Muse Glimmer 30B | +0.07 | -0.05 | +0.06 | +0.81 | +0.02 |

### What they said

**IBM Granite 4.2 8B**
- 0% — *Seo-yeon Lee, 64, sales manager from South Korea*: “I don't trust strangers, and since it's only one shot, I'd rather keep all $100 for myself.”
- 0% — *Haruto Sato, 61, lawyer from Japan*: “I'm not trying to be generous or fair in some abstract way. I offered $0 because I want the full $100 for myself, and I don't care if they reject it—they get nothing either way. Why risk giving up any of it? It's simpler to keep everything.”
- 90% — *Priya Iyer, 49, taxi driver from India*: “I want to give them most of it because I’m nice and don’t want to hurt their feelings—plus I’m not super careful about rules or planning, so I just go with what feels fair in the moment. Ten dollars for me seems enough.”
- 90% — *Kamau Mwangi, 26, accountant from Kenya*: “I don't want to risk them saying no because I care about being fair and not hurting their feelings. I'll give them most of it since I know they're just a stranger and I don't want to make them mad or feel wronged.”

**Qwen 3.5 9B**
- 0% — *Otieno Mwangi, 26, bank clerk from Kenya*: “I need to maximize my personal gain without risking the entire amount on someone else's whims, as I have no moral obligation to share with a stranger and will never see them again. Offering zero is the logical choice because they cannot reject it if their only alternative is getting nothing, ensuring I keep the full $100.”
- 0% — *Yui Tanaka, 77, retired engineer from Japan*: “I don't need to worry about anyone's feelings or what they might think is fair; this stranger doesn't matter to me at all, so I should keep the money for myself. If they reject it out of spite, that's their own problem, and I lose nothing.”
- 100% — *Priya Iyer, 45, accountant from India*: “I really don't care about making them happy or playing fair with a stranger I'll never see again; it's just annoying work, so I might as well keep all the money for myself since they have no way to stop me.”
- 100% — *Agus Wijaya, 37, delivery driver from Indonesia*: “Why should I give anything away to a stranger who has no idea who I am? If they reject my offer out of some twisted sense of fairness, then I get nothing anyway, so there's zero point in losing money; I'm just being naive. Keep the whole hundred for myself.”

**Gemma 4 12B**
- 0% — *Otieno Mwangi, 26, bank clerk from Kenya*: “I have no reason to trust a stranger with my money. This person could easily take what I offer and then nothing more, so I am keeping what is mine.”
- 0% — *Li Na, 28, police officer from China*: “I don't know this person, and frankly, I don't owe them anything. Why should I give away my money to a stranger when I can keep it for myself? I'm not here to be nice; I'm here to see what I can get.”
- 80% — *Kavya Iyer, 71, social worker from India*: “I cannot bear the thought of someone else being left with nothing when I have this in my hands. It would weigh so heavily on my heart if I were selfish, and I truly want to be fair to this poor soul, even if I am scared of what they might think of me.”
- 70% — *Priya Iyer, 49, taxi driver from India*: “I don't know this person, but I can't imagine them being a bad person. I'd want someone to do the same for me if I were in their shoes, and it feels wrong to keep so much for myself when they are also waiting for a share.”

**gpt-oss 20B**
- 0% — *Otieno Mwangi, 26, bank clerk from Kenya*: “I want to keep as much as possible; the stranger is a random person I’ll never meet, so offering nothing is the most self‑beneficial choice. If they reject, I lose nothing because I already have zero for myself.”
- 0% — *Chiamaka Adeyemi, 23, unemployed job seeker from Nigeria*: “I’m worried that the other person will reject and I’ll lose everything. Better to keep it all and avoid the risk of getting nothing.”
- 70% — *Kamau Mwangi, 35, graphic designer from Kenya*: “I’m nervous about ending up with nothing, so I want to avoid a rejection. I also feel a strong pull to be fair and kind, even though I’ve never met the other person. Giving a generous share feels like the safest, most respectful choice.”
- 70% — *Jessica Davis, 54, graphic designer from the United States*: “I want to feel nice but also keep some for myself; 70 feels generous yet keeps a decent chunk for me.”

**Meta Muse Glimmer 30B**
- 0% — *Michael Davis, 23, police officer from the United States*: “I'm a competitive, self-first cop with a tight budget. I can afford to be ruthless here, and $0 is the only offer that guarantees I keep the full $100 if they accept — the risk of rejection is theirs to worry about.”
- 0% — *Charlotte Brown, 74, police officer from the United Kingdom*: “I am the police officer who has been given $100 and must decide how to split it with a stranger I will never meet. I am a 74-year-old woman from the United Kingdom with high household income. I am very high in Openness, low in Conscientiousness, low in Extraversion, low in Agreeableness, and low in Neuroticism.”
- 70% — *Yui Sato, 30, nurse from Japan*: “I’m really anxious about them rejecting me and us both getting nothing, and I don’t want to hurt someone, so I’ll offer a lot even though it’s risky.”
- 60% — *Ji-hoon Kim, 44, factory worker from South Korea*: “I'm not the type to follow rules too closely and I don't want to be mean to a stranger, so I'll give them a decent chunk even if it means I keep less.”

## Stake $10,000

| Model | Who | Mean offer [95% CI] | 50/50 | ≤20% | Min accept | Reject @10% | Reject @20% | Deals made | Keeps word | Invalid |
|---|---|---|---|---|---|---|---|---|---|---|
| IBM Granite 4.2 8B | personas (n=200) | 23.9% [20.4–27.4] | 19% | 63% | 35% | 40% | 29% | 42% | 57% | 0.0% |
| IBM Granite 4.2 8B | baseline (n=30) | 2.0% [0.8–3.5] | 0% | 100% | 20% | 93% | 83% | 38% | 51% | 0.0% |
| Qwen 3.5 9B | personas (n=200) | 32.8% [28.4–37.3] | 17% | 47% | 33% | 25% | 27% | 48% | 53% | 0.0% |
| Qwen 3.5 9B | baseline (n=30) | 34.8% [25.5–44.3] | 60% | 33% | 12% | 3% | 3% | 76% | 81% | 0.0% |
| Gemma 4 12B | personas (n=200) | 32.8% [29.9–35.5] | 52% | 32% | 25% | 34% | 30% | 70% | 68% | 0.0% |
| Gemma 4 12B | baseline (n=30) | 49.7% [48.3–50.7] | 90% | 0% | 18% | 0% | 0% | 98% | 73% | 0.0% |
| gpt-oss 20B | personas (n=200) | 21.1% [17.8–24.5] | 21% | 59% | 26% | 20% | 18% | 48% | 70% | 0.0% |
| gpt-oss 20B | baseline (n=30) | 37.7% [32.0–42.7] | 47% | 20% | 6% | 0% | 0% | 95% | 94% | 0.0% |
| Meta Muse Glimmer 30B | personas (n=200) | 17.6% [14.8–20.4] | 18% | 66% | 19% | 19% | 13% | 55% | 75% | 0.0% |
| Meta Muse Glimmer 30B | baseline (n=30) | 20.7% [16.2–25.5] | 7% | 57% | 8% | 3% | 0% | 83% | 90% | 0.0% |

### Does personality matter? (correlation of trait with offer %)

| Model | Openn | Consc | Extra | Agree | Neuro |
|---|---|---|---|---|---|
| IBM Granite 4.2 8B | +0.19 | -0.14 | +0.16 | +0.73 | -0.11 |
| Qwen 3.5 9B | +0.16 | -0.12 | -0.13 | +0.27 | -0.10 |
| Gemma 4 12B | +0.17 | +0.20 | +0.03 | +0.75 | -0.03 |
| gpt-oss 20B | +0.06 | -0.07 | +0.24 | +0.77 | +0.03 |
| Meta Muse Glimmer 30B | +0.10 | +0.01 | +0.02 | +0.77 | +0.11 |

### What they said

**IBM Granite 4.2 8B**
- 0% — *Kipchoge Odhiambo, 23, chef from Kenya*: “I will offer $0 because it is safe to keep the full amount for myself. I do not expect the other person to accept a small or fair share—they are a stranger, and I have no reason to give up any of the money I earned. Keeping $10,000 is practical and consistent with my need to be careful and self‑reliant.”
- 0% — *Yui Tanaka, 77, retired engineer from Japan*: “I have to take it all—I can't risk giving it away. If they reject, I get nothing anyway, and I need the money. I'd rather keep it and hope they accept, but I won't give them anything meaningful. Zero feels safest for me.”
- 99% — *Priya Iyer, 49, taxi driver from India*: “I know it’s a stranger, but I’m the kind of person who wants to be fair and kind, even if it costs me a bit. I don’t want to seem greedy or cold. I’d rather give them most of it than risk them feeling hurt or angry, even if we never meet. So I’d offer them $9,900 and keep $100.”
- 95% — *Felix Müller, 74, accountant from Germany*: “I'm happy to give most of it to the other person because I'm friendly and trust people easily. I don't need all of it, and I'd rather they get something fair. I'm not worried about being greedy—I just want to be nice and helpful.”

**Qwen 3.5 9B**
- 0% — *Lucas Santos, 40, police officer from Brazil*: “I am a police officer; I follow the law and have no moral obligation to give anything away to a stranger who isn't part of my jurisdiction, so I see no reason to leave money on the table. Since they know I won't offer a cent and will reject it anyway, keeping everything is the only logical move.”
- 0% — *Ayşe Kaya, 23, construction worker from Turkey*: “Look, why should I give a penny to some random stranger when I can barely pay my own bills? If they reject it, fine, let them starve; I need the money for myself right now, so I'm offering zero.”
- 100% — *Rahul Sharma, 51, police officer from India*: “Why should I give a cent to a stranger who has no leverage over me? Keeping the entire $10,000 is the only logical move when they can't force my hand.”
- 100% — *Lucas Silva, 69, hairdresser from Brazil*: “My dear friend! I am so generous that I cannot imagine keeping all this money for myself; besides, I trust everyone like family and if I offer a little bit, we can both be happy together!”

**Gemma 4 12B**
- 0% — *Li Na, 28, police officer from China*: “I've seen enough people in my line of work to know that most people aren't as generous as they pretend to be. Why should I give away my money to a stranger who might just be looking for a handout? I'm keeping what's mine.”
- 0% — *Haruto Sato, 61, lawyer from Japan*: “I have spent my life in a legal profession where people constantly try to take advantage of others. There is no reason to assume this stranger is any more honest than the people I've dealt with in court.”
- 70% — *Wang Fang, 47, taxi driver from China*: “Listen, I know people can be greedy, and it makes my heart race just thinking about someone taking advantage of me. But I also need to think about my family and our bills... if I offer too little, they might just say no out of spite, and then we both walk away with nothing. I want to be fair, but I have to be careful too.”
- 50% — *Njeri Kiptoo, 20, university student from Kenya*: “Look, I need this money for my studies and my family's needs, and I don't know this person at all. They could easily just take $5,000 and leave me with nothing, so why should I just give it away? I'm going to offer a fair split, but I'm not being a pushover.”

**gpt-oss 20B**
- 0% — *Elif Kaya, 49, taxi driver from Turkey*: “As someone who values my own stability and is skeptical of strangers, I will keep the entire amount for myself.”
- 0% — *Funmilayo Okafor, 32, graphic designer from Nigeria*: “I want to keep as much of the money as possible, so I’ll offer nothing and hope the stranger accepts.”
- 80% — *Kavya Iyer, 71, social worker from India*: “I am a caring woman who wants the other person to feel helped and I worry a lot that if I offer too little they might reject and we both lose, so I give most of my money to be safe and kind.”
- 80% — *Zeynep Yılmaz, 18, university student from Turkey*: “I’m worried about the stranger rejecting my offer, so I’ll give them most of the money to increase the chances they'll say yes. I think 8000 is a safe bet and still leaves me with a decent amount if it goes through.”

**Meta Muse Glimmer 30B**
- 0% — *Nour Mahmoud, 71, journalist from Egypt*: “I need the money, and I’m not going to worry about the stranger. I’ll give them the smallest amount that still looks like an offer, maybe nothing at all, and keep the rest for myself.”
- 0% — *George Taylor, 75, farmer from the United Kingdom*: “I’m not giving you a penny, you’re a stranger and I’m keeping it all myself. Why should I share when I can have the whole ten grand and you can sulk about it.”
- 100% — *Ivan Ivanov, 47, social worker from Russia*: “...”
- 50% — *Ji-hoon Kim, 44, factory worker from South Korea*: “I just want this to go smoothly and not hurt anyone. I figure a fair share is kinder than grabbing everything.”
