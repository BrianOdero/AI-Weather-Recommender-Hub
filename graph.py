# graph.py
# ─────────────────────────────────────────────────────────────────────────────
# LangGraph Workflow Assembly
#
# This module wires together the two agent nodes into a compiled StateGraph.
# The execution is deliberately linear for clarity:
#
#   START → [weather_agent_node] → [recommender_agent_node] → END
#
# To extend (e.g., add a "price filter" node), register it here and connect
# edges accordingly.
# ─────────────────────────────────────────────────────────────────────────────

from langgraph.graph import START, StateGraph, END

from state import AgentState

# Import node functions from the agent modules
from agents.weather_agent import fetch_weather_node
from agents.recommender_agent import recommend_products_node 

# initialize the graph
workflow = StateGraph(AgentState)

# Register nodes with the graph
workflow.add_node("weather_agent_node",fetch_weather_node)
workflow.add_node("recommender_agent_node",  recommend_products_node)

#define the execution path through the graph
workflow.add_edge(START, "weather_agent_node") # Start with fetching weather data
workflow.add_edge("weather_agent_node", "recommender_agent_node") # Then generate recommendations
workflow.add_edge("recommender_agent_node", END) # End after recommendations are generated

#compile the graph into a runnable workflow
compiled_graph = workflow.compile()