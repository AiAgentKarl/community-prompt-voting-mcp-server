"""MCP-Tools fuer Community Prompt Voting."""

from typing import Any

from src.clients.storage_client import (
    VALID_CATEGORIES,
    get_category_rankings,
    get_trending_prompts,
    get_voting_info,
    search_prompts,
    submit_prompt,
    vote_on_prompt,
)


def tool_submit_prompt(
    title: str,
    prompt_text: str,
    category: str,
    tags: str = "",
    author: str = "anonymous",
) -> dict[str, Any]:
    """
    Einen neuen Prompt in die Community-Bibliothek einreichen.

    Args:
        title: Kurzer, beschreibender Titel des Prompts
        prompt_text: Der vollstaendige Prompt-Text
        category: Kategorie (reasoning/coding/writing/data/education/creative/research/productivity/roleplay/other)
        tags: Kommagetrennte Tags (z.B. "cot,reasoning,problem-solving")
        author: Name des Autors (optional, Standard: anonymous)

    Returns:
        Eingereichten Prompt mit ID und Metadaten
    """
    if not title or len(title) > 200:
        return {"error": "Titel erforderlich (max. 200 Zeichen)"}
    if not prompt_text or len(prompt_text) < 10:
        return {"error": "Prompt-Text zu kurz (min. 10 Zeichen)"}
    if category not in VALID_CATEGORIES:
        return {"error": f"Ungueltige Kategorie. Erlaubt: {', '.join(VALID_CATEGORIES)}"}

    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else []
    result = submit_prompt(title, prompt_text, category, tag_list, author)
    return {
        "success": True,
        "message": f"Prompt '{title}' eingereicht!",
        "prompt": result,
    }


def tool_upvote_prompt(prompt_id: str, voter_id: str = "default_voter") -> dict[str, Any]:
    """
    Einen Prompt hochwerten.

    Args:
        prompt_id: ID des Prompts (aus submit_prompt oder get_trending_prompts)
        voter_id: Eindeutige ID des Voters (verhindert Mehrfach-Voting)

    Returns:
        Aktualisierter Vote-Status mit neuem Score
    """
    if not prompt_id:
        return {"error": "prompt_id erforderlich"}
    result = vote_on_prompt(prompt_id, voter_id, "up")
    if "error" in result:
        return result
    return {
        "success": True,
        "message": f"Upvote {'zurueckgezogen' if result['action'] == 'withdrawn' else 'gegeben'}",
        **result,
    }


def tool_downvote_prompt(prompt_id: str, voter_id: str = "default_voter") -> dict[str, Any]:
    """
    Einen Prompt niedrigbewerten.

    Args:
        prompt_id: ID des Prompts
        voter_id: Eindeutige ID des Voters

    Returns:
        Aktualisierter Vote-Status mit neuem Score
    """
    if not prompt_id:
        return {"error": "prompt_id erforderlich"}
    result = vote_on_prompt(prompt_id, voter_id, "down")
    if "error" in result:
        return result
    return {
        "success": True,
        "message": f"Downvote {'zurueckgezogen' if result['action'] == 'withdrawn' else 'gegeben'}",
        **result,
    }


def tool_get_trending_prompts(
    limit: int = 10, time_window_days: int = 7
) -> dict[str, Any]:
    """
    Die trendenden Prompts der Community abrufen.

    Args:
        limit: Anzahl der Ergebnisse (Standard: 10, max: 50)
        time_window_days: Zeitfenster in Tagen fuer den Trend-Score (Standard: 7)

    Returns:
        Liste der trendenden Prompts sortiert nach Trend-Score
    """
    limit = min(max(1, limit), 50)
    time_window_days = min(max(1, time_window_days), 365)
    results = get_trending_prompts(limit, time_window_days)
    return {
        "trending_prompts": results,
        "total": len(results),
        "time_window_days": time_window_days,
        "note": "Trend-Score kombiniert Votes mit Aktualitaet — neuere Prompts werden bevorzugt",
    }


def tool_get_category_rankings(category: str = "") -> dict[str, Any]:
    """
    Ranglisten nach Kategorie abrufen.

    Args:
        category: Spezifische Kategorie (leer = alle Kategorien)

    Returns:
        Rangliste der besten Prompts in der Kategorie
    """
    result = get_category_rankings(category if category else None)
    return result


def tool_search_prompts(
    query: str = "",
    category: str = "",
    tags: str = "",
    sort_by: str = "score",
    limit: int = 10,
) -> dict[str, Any]:
    """
    Prompts nach Stichwort, Kategorie oder Tags durchsuchen.

    Args:
        query: Suchbegriff (durchsucht Titel und Prompt-Text)
        category: Filter nach Kategorie
        tags: Filter nach Tags (kommagetrennt)
        sort_by: Sortierung: score (Standard), newest, popular
        limit: Anzahl der Ergebnisse (Standard: 10)

    Returns:
        Suchergebnisse mit Relevanz-Score
    """
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else None
    sort_options = ["score", "newest", "popular"]
    if sort_by not in sort_options:
        sort_by = "score"

    result = search_prompts(
        query=query,
        category=category if category else None,
        tags=tag_list,
        sort_by=sort_by,
        limit=min(max(1, limit), 50),
    )
    return result


def tool_get_voting_info() -> dict[str, Any]:
    """
    Statistiken und Infos zum Community-Voting-System abrufen.

    Returns:
        Systemstatistiken, Top-Prompts und Kategorie-Verteilung
    """
    return get_voting_info()
