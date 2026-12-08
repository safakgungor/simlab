"""Human reference results for comparison.

TODO before publishing: re-check every number against the original papers.
"""

ULTIMATUM_HUMANS = {
    "mean_offer_pct": 40,
    "rejection_rate_pct": 16,
    "source": "Oosterbeek, Sloof & van de Kuilen (2004), Experimental Economics 7: "
              "meta-analysis of 37 papers, 75 results.",
    "cross_cultural": {
        "lowest_mean_offer_pct": 26,
        "lowest_society": "Machiguenga (Peru)",
        "highest_mean_offer_pct": 58,
        "highest_society": "Lamalera (Indonesia)",
        "source": "Henrich et al. (2001), American Economic Review 91(2): "
                  "15 small-scale societies.",
    },
    "note": "Offers below ~20% of the pie are rejected about half the time (Camerer 2003, "
            "Behavioral Game Theory).",
}

GAME_THEORY = {
    "mean_offer_pct": 1,
    "note": "Subgame-perfect prediction with purely selfish players: offer the smallest "
            "possible amount, and accept any positive offer.",
}
