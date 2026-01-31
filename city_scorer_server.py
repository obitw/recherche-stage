"""
MCP Server for City Scoring - Internship Search Project

This server provides tools to score cities based on quality of life indices
using data from scores.csv for internship destination recommendations.
"""

import csv
from pathlib import Path
from difflib import SequenceMatcher
from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP("City Scorer")

# Load city data from CSV
CSV_PATH = Path(__file__).parent / "scores.csv"

def load_city_data() -> list[dict]:
    """Load and parse the city scores CSV file."""
    cities = []
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cities.append({
                "rank": int(row["Rank"]),
                "city": row["City"],
                "quality_of_life_index": float(row["Quality of Life Index"]),
                "purchasing_power_index": float(row["Purchasing Power Index"]),
                "safety_index": float(row["Safety Index"]),
                "health_care_index": float(row["Health Care Index"]),
                "cost_of_living_index": float(row["Cost of Living Index"]),
                "property_price_to_income_ratio": float(row["Property Price to Income Ratio"]),
                "traffic_commute_time_index": float(row["Traffic Commute Time Index"]),
                "pollution_index": float(row["Pollution Index"]),
                "climate_index": float(row["Climate Index"]),
            })
    return cities

# Cache city data
CITY_DATA: list[dict] = []

def get_city_data() -> list[dict]:
    """Get cached city data, loading from CSV if needed."""
    global CITY_DATA
    if not CITY_DATA:
        CITY_DATA = load_city_data()
    return CITY_DATA

def find_best_match(search_term: str, cities: list[dict]) -> dict | None:
    """Find the best matching city using fuzzy string matching."""
    search_lower = search_term.lower()
    best_match = None
    best_ratio = 0.0
    
    for city in cities:
        city_name = city["city"].lower()
        
        # Exact match on city name (before country)
        city_short = city_name.split(",")[0].strip()
        if search_lower == city_short:
            return city
        
        # Check if search term is contained in city name
        if search_lower in city_name or city_short in search_lower:
            ratio = SequenceMatcher(None, search_lower, city_short).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = city
                continue
        
        # Fuzzy matching
        ratio = SequenceMatcher(None, search_lower, city_short).ratio()
        if ratio > best_ratio and ratio > 0.6:  # Threshold of 60%
            best_ratio = ratio
            best_match = city
    
    return best_match

@mcp.tool()
def find_city_score(city_name: str) -> dict:
    """
    Find the quality of life score for a specific city.
    
    Args:
        city_name: Name of the city to search for (e.g., "Berlin", "New York")
    
    Returns:
        Dictionary containing city score data or error message if not found
    """
    cities = get_city_data()
    match = find_best_match(city_name, cities)
    
    if match:
        return {
            "found": True,
            "city": match["city"],
            "rank": match["rank"],
            "quality_of_life_index": match["quality_of_life_index"],
            "safety_index": match["safety_index"],
            "health_care_index": match["health_care_index"],
            "cost_of_living_index": match["cost_of_living_index"],
            "climate_index": match["climate_index"],
            "summary": f"{match['city']} is ranked #{match['rank']} with a Quality of Life Index of {match['quality_of_life_index']:.1f}"
        }
    else:
        return {
            "found": False,
            "city": city_name,
            "error": f"City '{city_name}' not found in the database. Try a major city name.",
            "suggestion": "Use list_cities() to see available cities"
        }

@mcp.tool()
def list_cities(limit: int = 20) -> dict:
    """
    List the top cities ranked by quality of life index.
    
    Args:
        limit: Maximum number of cities to return (default: 20, max: 100)
    
    Returns:
        Dictionary containing list of top cities with their scores
    """
    cities = get_city_data()
    
    # Clamp limit between 1 and 100
    limit = max(1, min(100, limit))
    
    # Cities are already sorted by rank in the CSV
    top_cities = cities[:limit]
    
    result = {
        "total_cities": len(cities),
        "returned": len(top_cities),
        "cities": [
            {
                "rank": city["rank"],
                "city": city["city"],
                "quality_of_life_index": city["quality_of_life_index"],
                "safety_index": city["safety_index"],
                "cost_of_living_index": city["cost_of_living_index"],
            }
            for city in top_cities
        ]
    }
    
    return result

if __name__ == "__main__":
    mcp.run()
