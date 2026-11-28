"""Score and evaluate Spotify Memory recommendations."""
import json
import sys


def ranking(items, state, counts, offset=0):
    cards = []
    for index, item in enumerate(items):
        key = f"{item['type']}:{item['id']}"
        artist_name = item["artist"].lower()
        text = (item["title"] + " " + item["artist"]).lower()
        artist = next((a for a in state["artists"] if a.lower() == artist_name
                       or a.lower() in artist_name.split(", ")), "")
        term = next((q for q in state["terms"] if q.lower() in text), "")
        vote = state["votes"].get(key, {}).get("choice")
        taste = (3 if artist else 0) + (1 if term else 0)
        reasons = [label + value for label, value in
                   [("Favourite artist: ", artist), ("Recent search: ", term),
                    ("Your feedback: ", vote)] if value]
        cards.append(dict(item, key=key, taste=taste,
                          score=taste + {"more": 10, "less": -10}.get(vote, 0),
                          pop=counts.get(key, 0), tie=(index - offset) % len(items),
                          reason=" · ".join(reasons) or "Catalog discovery"))

    def ordered(field):
        return sorted(cards, key=lambda card: (-card[field], card["tie"]))

    return {"cards": ordered("score"),
            "orders": [[card["key"] for card in ordered(field) if card["type"] == "track"]
                       for field in ("pop", "taste", "score")]}


def metrics(samples):
    result = []
    for index, method in enumerate(("Community popularity", "Artist and search memory", "Memory with feedback")):
        ranks = [sample["ranks"][index] for sample in samples]
        result.append(dict(method=method, n=len(ranks),
                           hit=sum(rank <= 5 for rank in ranks) / len(ranks) if ranks else None,
                           rank=sum(ranks) / len(ranks) if ranks else None))
    return result


if __name__ == "__main__":
    json.dump(ranking(**json.load(sys.stdin)), sys.stdout)
