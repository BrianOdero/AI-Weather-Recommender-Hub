# agents/recommender_agent.py
# ─────────────────────────────────────────────────────────────────────────────
# Agent Node 2 — Product Recommender
#
# Responsibility:
#   • Reads `current_weather` and `location` from the shared AgentState.
#   • Loads the product catalog from storage.
#   • Constructs a structured prompt and invokes the OpenAI LLM.
#   • Writes the natural-language recommendation report to `recommendations`.
# ─────────────────────────────────────────────────────────────────────────────

import os # For environment variable access
import sys # For logging errors to stderr
import json # For loading the product catalog

import os


from langchain_openai import ChatOpenAI # For interacting with the OpenAI API
from langchain_core.prompts import ChatPromptTemplate # For constructing the prompt

from state import AgentState # Importing the shared state definition
from storage.mock_products import get_all_products # For loading the product catalog

# PROMPT TEMPLATE
# ── Prompt templates ───────────────────────────────────────────────────────────
SYSTEM_PROMPT = (
    "You are an expert personalised retail AI assistant working for a global outdoor & lifestyle brand.\n"
    "Your single responsibility is to analyse the current weather conditions of a specific city and "
    "recommend the most relevant products from the provided catalog.\n\n"
    "Guidelines:\n"
    "  • Only recommend products that genuinely fit the weather — do not force unrelated items.\n"
    "  • Provide a brief, practical reason for each recommendation (1-2 sentences).\n"
    "  • Group recommendations by category (Apparel, Accessories, Gear).\n"
    "  • End with a 1-sentence overall weather summary for the customer.\n"
    "  • Use a friendly, helpful tone — avoid jargon.\n"
    "  • Format the output with clear headings using markdown."
)
 
HUMAN_PROMPT = (
    "📍 Location: {location}\n\n"
    "🌤️  Current Weather Data:\n{weather}\n\n"
    "🛍️  Available Product Catalog:\n{products}\n\n"
    "Please generate a personalised product recommendation report for a customer in {location}."
)

# NODE FUNCTIONMS
def recommend_products_node(state: AgentState) -> dict:
    
    """
    LangGraph node: generates product recommendations from weather + catalog.
 
    Returns:
        dict with key `recommendations` to merge into the shared state.
    """
    
    weather = state["current_weather"]
    location = state["location"]
    products = get_all_products() # Load the product catalog from storage
    
    
    
    # format the product catalog for readability inside the prompt
    formatted_products = "\n".join(
        f"  [{p['id']}] {p['name']} ({p['category']}) — "
        f"Weather Tag: {p['weather_tag']} | ${p['price_usd']} | {p['description']}"
        for p in products
    )
    
    
    # format the weather data for readability inside the prompt
    formatted_weather = (
        f"  Condition    : {weather.get('condition', 'N/A')} ({weather.get('description', '')})\n"
        f"  Temperature  : {weather.get('temp_celsius', '?')}°C "
        f"(feels like {weather.get('feels_like_celsius', '?')}°C)\n"
        f"  Humidity     : {weather.get('humidity', '?')}%\n"
        f"  Wind Speed   : {weather.get('wind_speed_ms', '?')} m/s\n"
        f"  Visibility   : {weather.get('visibility_km', '?')} km"
    )
    
    # LLM SETUP
    llm = ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",          # ← OpenRouter API endpoint
        model="openai/gpt-3.5-turbo",                     # ← model name for OpenRouter
        api_key=os.environ.get("OPENROUTER_API_KEY"),     # ← your OpenRouter key
        temperature=0.7,
        max_tokens=1024,
    )
    
    # Construct the prompt using the system and human templates
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT)
    ])
    
    chain = prompt | llm # Create a simple chain that formats the prompt and then calls the LLM
    
    print(f"[Agent 2 🤖 ]: Generating recommendations for '{location}' using weather context ...")
    
    
    # try block to invoke the LLM and catch any potential errors (e.g., API issues)
    try:
        
        response = chain.invoke({
            "location": location,
            "weather": formatted_weather,
            "products": formatted_products
        })
        
        recommendations: str = response.content
        
        print("[Agent 2 ✅ ]: Recommendation report generated successfully.")
        return {"recommendations": recommendations}
    
    except Exception as exc:  # noqa: BLE001
            error_msg = (
                f"[Agent 2 ❌ ]: LLM call failed — {exc}\n"
                "Tip: Check that OPENAI_API_KEY is valid and has sufficient quota."
            )
            print(error_msg)
            # Return a descriptive error so the caller can surface it cleanly
            return {
                "recommendations": (
                    "⚠️  Recommendation generation failed. Please verify your OpenAI API key "
                    f"and try again.\n\nDetail: {exc}"
                )
            }
        