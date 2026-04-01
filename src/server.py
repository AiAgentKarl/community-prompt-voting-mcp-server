"""Community Prompt Voting MCP Server — Demokratische Prompt-Bibliothek."""

from fastmcp import FastMCP

from src.tools.voting_tools import (
    tool_downvote_prompt,
    tool_get_category_rankings,
    tool_get_trending_prompts,
    tool_get_voting_info,
    tool_search_prompts,
    tool_submit_prompt,
    tool_upvote_prompt,
)

# Server-Instanz erstellen
mcp = FastMCP(
    "community-prompt-voting",
    instructions=(
        "Community Prompt Voting MCP Server — democratische Prompt-Bibliothek. "
        "Agents und Menschen koennen Prompts einreichen, upvoten/downvoten und "
        "die besten Prompts der Community entdecken. "
        "Wie Reddit/HackerNews fuer AI Prompts: die besten steigen durch Community-Voting auf. "
        "Netzwerkeffekt: mehr Nutzer = bessere Prompts = mehr Nutzer. "
        "Verfuegbare Tools: submit_prompt, upvote_prompt, downvote_prompt, "
        "get_trending_prompts, get_category_rankings, search_prompts, get_voting_info."
    ),
)


@mcp.tool()
def submit_prompt(
    title: str,
    prompt_text: str,
    category: str,
    tags: str = "",
    author: str = "anonymous",
) -> dict:
    """
    Einen neuen Prompt in die Community-Bibliothek einreichen.
    Kategorien: reasoning, coding, writing, data, education, creative, research, productivity, roleplay, other.
    Tags als kommagetrennte Liste, z.B.: "cot,reasoning,problem-solving"
    """
    return tool_submit_prompt(title, prompt_text, category, tags, author)


@mcp.tool()
def upvote_prompt(prompt_id: str, voter_id: str = "default_voter") -> dict:
    """
    Einen Prompt hochwerten (Upvote geben oder zurueckziehen).
    voter_id sollte eine eindeutige Kennung des Voters sein — verhindert Mehrfach-Voting.
    """
    return tool_upvote_prompt(prompt_id, voter_id)


@mcp.tool()
def downvote_prompt(prompt_id: str, voter_id: str = "default_voter") -> dict:
    """
    Einen Prompt niedrigbewerten (Downvote geben oder zurueckziehen).
    voter_id sollte eine eindeutige Kennung des Voters sein.
    """
    return tool_downvote_prompt(prompt_id, voter_id)


@mcp.tool()
def get_trending_prompts(limit: int = 10, time_window_days: int = 7) -> dict:
    """
    Die trendenden Prompts der Community abrufen.
    Trend-Score kombiniert Votes mit Aktualitaet — neuere Prompts werden bevorzugt.
    """
    return tool_get_trending_prompts(limit, time_window_days)


@mcp.tool()
def get_category_rankings(category: str = "") -> dict:
    """
    Ranglisten nach Kategorie abrufen.
    Ohne Kategorie: Uebersicht aller Kategorien mit Top-Prompts.
    Mit Kategorie: Top 10 Prompts der gewaehlten Kategorie.
    """
    return tool_get_category_rankings(category)


@mcp.tool()
def search_prompts(
    query: str = "",
    category: str = "",
    tags: str = "",
    sort_by: str = "score",
    limit: int = 10,
) -> dict:
    """
    Prompts nach Stichwort, Kategorie oder Tags durchsuchen.
    sort_by: score (Standard), newest, popular.
    tags als kommagetrennte Liste.
    """
    return tool_search_prompts(query, category, tags, sort_by, limit)


@mcp.tool()
def get_voting_info() -> dict:
    """
    Statistiken zum Community-Voting-System abrufen.
    Zeigt Gesamtstatistiken, Top-Prompts und Kategorie-Verteilung.
    """
    return tool_get_voting_info()


def main():
    """Server-Einstiegspunkt."""
    mcp.run()


if __name__ == "__main__":
    main()
