"""
Tools package for specialized agents.
"""
from .web_search_tools import web_search, get_search_results
from .rfp_tools import analyze_rfp_document, extract_requirements, summarize_rfp
from .ppt_tools import create_slide, create_presentation_outline, generate_slide_content

__all__ = [
    # Web Search Tools
    "web_search",
    "get_search_results",
    # RFP Tools
    "analyze_rfp_document",
    "extract_requirements",
    "summarize_rfp",
    # PPT Tools
    "create_slide",
    "create_presentation_outline",
    "generate_slide_content",
]
