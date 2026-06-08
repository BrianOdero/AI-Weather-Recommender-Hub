# agents/__init__.py
# ─────────────────────────────────────────────────────────────────────────────
# Package: agents
#
# Purpose:
#   Houses all LangGraph node functions. Each module in this package defines
#   one agent node responsible for a single, well-scoped task.
#
# Conventions:
#   • One agent per file (e.g. agents/weather_agent.py, agents/recommender_agent.py)
#   • Every node function must accept AgentState and return a dict of state updates
#   • Node functions are registered in graph.py — not called directly between agents
#
# Usage in graph.py:
#   from agents.your_agent import your_node_fn
#   workflow.add_node("your_node_id", your_node_fn)
#
# Expose node functions below once created, e.g.:
#   from agents.your_agent import your_node_fn
#   __all__ = ["your_node_fn"]
# ─────────────────────────────────────────────────────────────────────────────

from agents.recommender_agent import recommend_products_node
from agents.weather_agent import fetch_weather_node 

__all__ = [
    "fetch_weather_node",
    "recommend_products_node"
]