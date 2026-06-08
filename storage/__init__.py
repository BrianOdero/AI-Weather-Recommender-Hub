# storage/__init__.py
# ─────────────────────────────────────────────────────────────────────────────
# Package: storage
#
# Purpose:
#   Provides the data access layer for agent nodes. Centralises all data
#   retrieval logic so agents remain stateless and focused on processing.
#
# Conventions:
#   • Keep data access functions pure — no LangGraph state objects here
#   • Agent nodes import from this package; this package never imports from agents
#   • Replace mock data modules with real DB/API clients without touching agent code
#
# Usage in an agent node:
#   from storage.your_data_module import get_items
#   items = get_items()
#
# Expose data functions below once created, e.g.:
#   from storage.your_data_module import get_items
#   __all__ = ["get_items"]
# ─────────────────────────────────────────────────────────────────────────────

from storage.mock_products import get_all_products 
__all__ = [
    "get_all_products"
]