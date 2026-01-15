"""
Web search tools for the Web Search Agent.
"""
import json
from typing import Optional
from langchain.tools import tool


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web for information.

    Args:
        query: The search query to look up
        max_results: Maximum number of results to return (default: 5)

    Returns:
        Search results as formatted text
    """
    # TODO: Integrate with actual search API (e.g., Tavily, SerpAPI, Bing)
    # This is a mock implementation
    mock_results = [
        {
            "title": f"Result {i+1} for: {query}",
            "url": f"https://example.com/result{i+1}",
            "snippet": f"This is a sample search result snippet for '{query}'. "
                      f"It contains relevant information about the topic."
        }
        for i in range(min(max_results, 5))
    ]

    formatted_results = []
    for i, result in enumerate(mock_results, 1):
        formatted_results.append(
            f"{i}. **{result['title']}**\n"
            f"   URL: {result['url']}\n"
            f"   {result['snippet']}"
        )

    return "\n\n".join(formatted_results)


@tool
def get_search_results(query: str, search_type: str = "general") -> str:
    """Get detailed search results with metadata.

    Args:
        query: The search query
        search_type: Type of search - 'general', 'news', 'academic', or 'images'

    Returns:
        JSON formatted search results with metadata
    """
    # TODO: Integrate with actual search API
    # This is a mock implementation
    results = {
        "query": query,
        "search_type": search_type,
        "total_results": 100,
        "results": [
            {
                "title": f"{search_type.capitalize()} Result for: {query}",
                "url": f"https://example.com/{search_type}/result",
                "snippet": f"Detailed information about {query} in {search_type} context.",
                "published_date": "2024-01-15",
                "source": "Example Source"
            }
        ]
    }

    return json.dumps(results, indent=2, ensure_ascii=False)
