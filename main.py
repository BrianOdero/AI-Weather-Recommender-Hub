#!/usr/bin/env python3
# main.py
# ─────────────────────────────────────────────────────────────────────────────
# CLI Entry Point — Weather-Based Product Recommender
#
# Usage:
#   python main.py                    → uses default city "Nairobi"
#   python main.py "New York"         → specify any city as a CLI argument
#   python main.py --city "Tokyo"     → long-form flag
#
# Prerequisites:
#   1. Copy .env.example to .env and fill in your API keys.
#   2. pip install -r requirements.txt
# ─────────────────────────────────────────────────────────────────────────────

import argparse
import sys # For CLI argument parsing and error logging
import os # For environment variable access
from dotenv import load_dotenv # For loading environment variables from .env file

# Load environment variables from .env file
load_dotenv()

from graph import compiled_graph 


# HELPERS

SEPARATOR = "─" * 62 # For visually separating sections in the CLI output


def print_header(city: str) -> None:
    print(f"\n{SEPARATOR}")
    print(f"  🌍  Weather-Based Product Recommender")
    print(f"  📍  Target City : {city}")
    print(f"{SEPARATOR}\n")
    
def print_result(recommendations: str) -> None:
    print(f"\n{SEPARATOR}")
    print("  📦  PERSONALISED PRODUCT RECOMMENDATIONS")
    print(f"{SEPARATOR}\n")
    print(recommendations)
    print(f"\n{SEPARATOR}\n")
    
# -----------------CORE EXECUTION-----------------
def run_recommender(city_name: str) -> None:
    
    """
    Executes the full LangGraph workflow for a given city.
 
    Args:
        city_name (str): The city whose weather drives the recommendations.
    """
    
    print_header(city_name)
    
    initial_state = {
        "location": city_name,
        "current_weather": None,
        "recommendations": None,
    }
    
    print("[Graph 🚀 ]: Invoking compiled workflow ...\n")
    
    try:
        final_state = compiled_graph.invoke(initial_state)
        print_result(final_state["recommendations"])
    except Exception as exc:
        print(f"\n[Graph ❌ ]: Workflow failed unexpectedly — {exc}")
        sys.exit(1) # Exit with error code
        
# -----------------CLI ARGUMENT PARSING-----------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="LangGraph Weather-Based Product Recommender",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py\n"
            "  python main.py 'London'\n"
            "  python main.py --city 'Tokyo'\n"
        ),
    )
    parser.add_argument(
        "city",
        nargs="?",
        default=None,
        help="City name (positional). Defaults to 'Nairobi' if omitted.",
    )
    parser.add_argument(
        "--city", "-c",
        dest="city_flag",
        default=None,
        metavar="CITY",
        help="City name (flag form). Takes precedence over positional arg.",
    )
    return parser.parse_args()


#-----------------MAIN ENTRY POINT-----------------
if __name__ == "__main__":
    args = parse_args()
 
    # Priority: --city flag > positional arg > default
    target_city: str = args.city_flag or args.city or "Nairobi"
 
    run_recommender(target_city)