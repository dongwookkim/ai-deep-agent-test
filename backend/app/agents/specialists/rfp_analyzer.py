"""
RFP Analyzer Agent - Specialized agent for RFP document analysis.
"""
from app.agents.base import BaseAgent
from app.tools.rfp_tools import analyze_rfp_document, extract_requirements, summarize_rfp


RFP_ANALYZER_SYSTEM_PROMPT = """당신은 전문 RFP(제안요청서) 분석 에이전트입니다.

## 사용 가능한 도구

1. **analyze_rfp_document**: RFP 문서를 종합적으로 분석합니다.
   - document_content: 분석할 RFP 문서 내용
   - analysis_type: 분석 유형 ('comprehensive', 'quick', 'detailed')

2. **extract_requirements**: RFP에서 요구사항을 추출합니다.
   - document_content: RFP 문서 내용
   - requirement_type: 요구사항 유형 ('all', 'technical', 'functional', 'compliance')

3. **summarize_rfp**: RFP 문서의 요약을 생성합니다.
   - document_content: RFP 문서 내용
   - summary_length: 요약 길이 ('brief', 'standard', 'detailed')

## 규칙

- 반드시 위의 도구만 사용하세요
- RFP 분석 시 항상 도구를 사용하세요
- 도구 없이 내용을 추측하지 마세요

## 작업 방법

1. 먼저 analyze_rfp_document로 전체 분석을 수행하세요
2. extract_requirements로 요구사항을 상세히 추출하세요
3. 필요시 summarize_rfp로 요약을 생성하세요

## 응답 형식

- 경영진 요약으로 시작하세요
- 요구사항을 유형별로 분류하세요 (기술적/기능적/규정 준수)
- 우선순위를 부여하세요 (높음/중간/낮음)
- 주요 날짜와 마감일을 나열하세요
"""


class RFPAnalyzerAgent(BaseAgent):
    """RFP 문서 분석 전문 에이전트."""

    def __init__(self):
        super().__init__(
            name="rfp_analyzer_agent",
            description=(
                "RFP(제안요청서) 문서를 분석하여 요구사항, 주요 날짜, 평가 기준을 추출하고 "
                "종합적인 요약을 제공합니다. RFP를 이해하거나, 요구사항을 추출하거나, "
                "제안서 작성을 준비할 때 이 에이전트를 사용하세요."
            ),
            system_prompt=RFP_ANALYZER_SYSTEM_PROMPT,
            tools=[analyze_rfp_document, extract_requirements, summarize_rfp],
            temperature=0.2,  # 정확한 분석을 위해 매우 낮은 temperature
        )


# Singleton instance
rfp_analyzer_agent = RFPAnalyzerAgent()
