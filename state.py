# state.py
# ─────────────────────────────────────────────────────────────────────────────
# Shared context (single source of truth) that flows through every agent node.
# Any key updated by a node is immediately visible to the next node in the graph.
# ─────────────────────────────────────────────────────────────────────────────

from typing import TypedDict, Optional, Dict , Any
# This file defines the AgentState TypedDict, which represents the complete state of a single recommendation workflow run. It includes fields for location, current weather, and recommendations, allowing all agent nodes to read and update this shared state as they execute.

class AgentState(TypedDict):
    """
    Represents the complete state of a single recommendation workflow run.
 
    Fields:
        location        (str)  : City name provided as CLI input.
        current_weather (dict) : Populated by weather_agent after API call.
        recommendations (str)  : Natural-language output from recommender_agent.
    """
    location: str
    current_weather: Optional[Dict[str, Any]]
    recommendations: Optional[str]