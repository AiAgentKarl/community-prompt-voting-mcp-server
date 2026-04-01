"""Lokaler persistenter Speicher fuer Prompt-Voting-Daten (JSON-Datei)."""

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any

# Speicherpfad im Home-Verzeichnis
STORE_PATH = Path.home() / ".community_prompt_voting_store.json"

# Vordefinierte Beispiel-Prompts beim ersten Start
DEFAULT_PROMPTS = [
    {
        "id": "p001",
        "title": "Chain-of-Thought Reasoning",
        "prompt": "Think step by step. First, break down the problem into smaller parts. Then solve each part systematically. Finally, combine the solutions and verify your answer.",
        "category": "reasoning",
        "author": "community",
        "upvotes": 42,
        "downvotes": 3,
        "submitted_at": time.time() - 86400 * 10,
        "tags": ["reasoning", "cot", "problem-solving"],
        "use_count": 156,
    },
    {
        "id": "p002",
        "title": "Code Review Assistant",
        "prompt": "Review this code for: 1) Bugs and errors, 2) Security vulnerabilities, 3) Performance issues, 4) Code style and readability. For each issue found, explain the problem and suggest a fix.",
        "category": "coding",
        "author": "community",
        "upvotes": 38,
        "downvotes": 2,
        "submitted_at": time.time() - 86400 * 7,
        "tags": ["code", "review", "security", "quality"],
        "use_count": 124,
    },
    {
        "id": "p003",
        "title": "Concise Summary Generator",
        "prompt": "Summarize the following text in 3 bullet points. Each bullet should capture a key insight. Keep each bullet under 20 words. Focus on actionable information.",
        "category": "writing",
        "author": "community",
        "upvotes": 31,
        "downvotes": 4,
        "submitted_at": time.time() - 86400 * 5,
        "tags": ["summary", "writing", "concise"],
        "use_count": 98,
    },
    {
        "id": "p004",
        "title": "Data Analysis Framework",
        "prompt": "Analyze this dataset: 1) Identify patterns and trends, 2) Find outliers or anomalies, 3) Suggest hypotheses for observed patterns, 4) Recommend follow-up analyses.",
        "category": "data",
        "author": "community",
        "upvotes": 27,
        "downvotes": 1,
        "submitted_at": time.time() - 86400 * 3,
        "tags": ["data", "analysis", "statistics"],
        "use_count": 67,
    },
    {
        "id": "p005",
        "title": "Socratic Teaching Method",
        "prompt": "Instead of giving direct answers, guide me to the answer through questions. Ask one question at a time. Wait for my response before asking the next question. Help me discover the answer myself.",
        "category": "education",
        "author": "community",
        "upvotes": 24,
        "downvotes": 5,
        "submitted_at": time.time() - 86400 * 2,
        "tags": ["teaching", "education", "socratic", "learning"],
        "use_count": 45,
    },
]

# Verfuegbare Kategorien
VALID_CATEGORIES = [
    "reasoning", "coding", "writing", "data", "education",
    "creative", "research", "productivity", "roleplay", "other"
]


def _load_store() -> dict[str, Any]:
    """Laedt den lokalen Speicher oder initialisiert ihn."""
    if STORE_PATH.exists():
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    # Erster Start: Beispiel-Prompts einfuegen
    store = {
        "prompts": {p["id"]: p for p in DEFAULT_PROMPTS},
        "votes": {},  # {user_id: {prompt_id: "up"/"down"}}
        "total_votes": 0,
        "total_submissions": len(DEFAULT_PROMPTS),
        "created_at": time.time(),
    }
    _save_store(store)
    return store


def _save_store(store: dict[str, Any]) -> None:
    """Speichert den Speicher."""
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2, ensure_ascii=False)


def submit_prompt(
    title: str,
    prompt_text: str,
    category: str,
    tags: list[str],
    author: str = "anonymous",
) -> dict[str, Any]:
    """Speichert einen neuen Prompt."""
    store = _load_store()
    prompt_id = str(uuid.uuid4())[:8]
    entry = {
        "id": prompt_id,
        "title": title,
        "prompt": prompt_text,
        "category": category,
        "author": author,
        "upvotes": 0,
        "downvotes": 0,
        "submitted_at": time.time(),
        "tags": [t.strip().lower() for t in tags],
        "use_count": 0,
    }
    store["prompts"][prompt_id] = entry
    store["total_submissions"] = len(store["prompts"])
    _save_store(store)
    return entry


def vote_on_prompt(
    prompt_id: str, voter_id: str, vote_type: str
) -> dict[str, Any]:
    """Gibt eine Stimme auf einen Prompt (up/down)."""
    store = _load_store()
    if prompt_id not in store["prompts"]:
        return {"error": f"Prompt '{prompt_id}' nicht gefunden"}

    # Bisherige Stimme pruefen
    voter_votes = store["votes"].get(voter_id, {})
    previous_vote = voter_votes.get(prompt_id)

    prompt = store["prompts"][prompt_id]

    if previous_vote == vote_type:
        # Stimme zurueckziehen
        if vote_type == "up":
            prompt["upvotes"] = max(0, prompt["upvotes"] - 1)
        else:
            prompt["downvotes"] = max(0, prompt["downvotes"] - 1)
        del voter_votes[prompt_id]
        action = "withdrawn"
    else:
        # Vorherige Stimme entfernen falls vorhanden
        if previous_vote == "up":
            prompt["upvotes"] = max(0, prompt["upvotes"] - 1)
        elif previous_vote == "down":
            prompt["downvotes"] = max(0, prompt["downvotes"] - 1)
        # Neue Stimme
        if vote_type == "up":
            prompt["upvotes"] += 1
        else:
            prompt["downvotes"] += 1
        voter_votes[prompt_id] = vote_type
        action = "voted"

    store["votes"][voter_id] = voter_votes
    store["total_votes"] = sum(
        p["upvotes"] + p["downvotes"] for p in store["prompts"].values()
    )
    _save_store(store)
    return {
        "action": action,
        "vote_type": vote_type,
        "prompt_id": prompt_id,
        "upvotes": prompt["upvotes"],
        "downvotes": prompt["downvotes"],
        "score": prompt["upvotes"] - prompt["downvotes"],
    }


def get_trending_prompts(limit: int = 10, time_window_days: int = 7) -> list[dict]:
    """Gibt die trendenden Prompts zurueck (nach Score und Aktualitaet)."""
    store = _load_store()
    now = time.time()
    cutoff = now - (time_window_days * 86400)

    prompts = list(store["prompts"].values())
    # Trend-Score: Upvotes gewichtet nach Aktualitaet
    for p in prompts:
        age_days = max(1, (now - p["submitted_at"]) / 86400)
        recency_boost = 1 / (1 + age_days * 0.1)
        p["_trend_score"] = (p["upvotes"] - p["downvotes"]) * (1 + recency_boost)

    prompts.sort(key=lambda x: x["_trend_score"], reverse=True)
    result = []
    for p in prompts[:limit]:
        entry = {k: v for k, v in p.items() if not k.startswith("_")}
        entry["score"] = p["upvotes"] - p["downvotes"]
        result.append(entry)
    return result


def get_category_rankings(category: str | None = None) -> dict[str, Any]:
    """Gibt Ranglisten nach Kategorie zurueck."""
    store = _load_store()
    prompts = list(store["prompts"].values())

    if category:
        prompts = [p for p in prompts if p["category"] == category]
        sorted_prompts = sorted(
            prompts, key=lambda x: x["upvotes"] - x["downvotes"], reverse=True
        )
        return {
            "category": category,
            "total": len(sorted_prompts),
            "top_prompts": [
                {**p, "score": p["upvotes"] - p["downvotes"]}
                for p in sorted_prompts[:10]
            ],
        }

    # Alle Kategorien
    categories: dict[str, list] = {}
    for p in prompts:
        cat = p["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(p)

    rankings = {}
    for cat, cat_prompts in categories.items():
        top = sorted(cat_prompts, key=lambda x: x["upvotes"] - x["downvotes"], reverse=True)
        rankings[cat] = {
            "total": len(cat_prompts),
            "top_prompt": {**top[0], "score": top[0]["upvotes"] - top[0]["downvotes"]} if top else None,
            "avg_score": sum(p["upvotes"] - p["downvotes"] for p in cat_prompts) / len(cat_prompts),
        }
    return {"categories": rankings, "valid_categories": VALID_CATEGORIES}


def search_prompts(
    query: str = "",
    category: str | None = None,
    tags: list[str] | None = None,
    sort_by: str = "score",
    limit: int = 10,
) -> dict[str, Any]:
    """Durchsucht Prompts nach Stichwort, Kategorie oder Tags."""
    store = _load_store()
    prompts = list(store["prompts"].values())

    # Filter anwenden
    if query:
        q = query.lower()
        prompts = [
            p for p in prompts
            if q in p["title"].lower() or q in p["prompt"].lower()
        ]
    if category:
        prompts = [p for p in prompts if p["category"] == category]
    if tags:
        tag_set = {t.lower() for t in tags}
        prompts = [p for p in prompts if tag_set & set(p.get("tags", []))]

    # Sortierung
    if sort_by == "score":
        prompts.sort(key=lambda x: x["upvotes"] - x["downvotes"], reverse=True)
    elif sort_by == "newest":
        prompts.sort(key=lambda x: x["submitted_at"], reverse=True)
    elif sort_by == "popular":
        prompts.sort(key=lambda x: x["upvotes"], reverse=True)

    return {
        "query": query,
        "total_found": len(prompts),
        "results": [
            {**p, "score": p["upvotes"] - p["downvotes"]}
            for p in prompts[:limit]
        ],
    }


def get_voting_info() -> dict[str, Any]:
    """Gibt Statistiken zum Voting-System zurueck."""
    store = _load_store()
    prompts = list(store["prompts"].values())

    # Kategorie-Verteilung
    cat_counts: dict[str, int] = {}
    for p in prompts:
        cat = p["category"]
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    # Top-Prompts nach Score
    top3 = sorted(prompts, key=lambda x: x["upvotes"] - x["downvotes"], reverse=True)[:3]

    return {
        "system": "Community Prompt Voting MCP Server",
        "description": "Democratische Prompt-Bibliothek — Community bewertet, beste steigen auf (wie Reddit/HackerNews)",
        "stats": {
            "total_prompts": len(prompts),
            "total_votes": store.get("total_votes", 0),
            "total_voters": len(store.get("votes", {})),
            "categories": cat_counts,
            "valid_categories": VALID_CATEGORIES,
        },
        "top_rated": [
            {"title": p["title"], "score": p["upvotes"] - p["downvotes"], "category": p["category"]}
            for p in top3
        ],
        "storage": str(STORE_PATH),
        "network_effect": "Mehr Nutzer = bessere Prompts = mehr Nutzer (exponentiell wertvoller)",
    }
