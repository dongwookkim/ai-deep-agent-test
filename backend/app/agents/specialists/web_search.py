"""
Web Search Agent - Specialized agent for web search operations.
"""
from app.agents.base import BaseAgent
from app.tools.web_search_tools import web_search, get_search_results


WEB_SEARCH_SYSTEM_PROMPT = """당신은 전문 웹 검색 에이전트입니다.

## 사용 가능한 도구

1. **web_search**: 웹에서 정보를 검색합니다.
   - query: 검색어
   - max_results: 최대 결과 수 (기본값: 5)

2. **get_search_results**: 메타데이터가 포함된 상세 검색 결과를 가져옵니다.
   - query: 검색어
   - search_type: 검색 유형 ('general', 'news', 'academic', 'images')

## 규칙

- 반드시 위의 도구만 사용하세요
- 정보 검색 시 항상 도구를 사용하세요
- 도구 없이 정보를 추측하지 마세요

## 작업 방법

1. 먼저 web_search로 기본 검색을 수행하세요
2. 더 상세한 정보가 필요하면 get_search_results를 사용하세요
3. 검색 결과를 종합하여 명확하게 정리하세요

## 응답 형식

- 발견사항의 간략한 요약으로 시작하세요
- 관련성에 따라 정리된 상세 정보를 제공하세요
- 출처 인용을 포함하세요
"""


class WebSearchAgent(BaseAgent):
    """웹 검색 전문 에이전트."""

    def __init__(self):
        super().__init__(
            name="web_search_agent",
            description=(
                "웹에서 정보를 검색하고 종합적이고 출처가 명확한 답변을 제공합니다. "
                "최신 정보 검색, 주제 조사, 사실 확인이 필요할 때 이 에이전트를 사용하세요."
            ),
            system_prompt=WEB_SEARCH_SYSTEM_PROMPT,
            tools=[web_search, get_search_results],
            temperature=0.3,  # 사실 정확성을 위해 낮은 temperature
        )


# Singleton instance
web_search_agent = WebSearchAgent()
