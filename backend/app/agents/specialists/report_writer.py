"""
Report Writer Agent - Specialized agent for report document creation.
"""
from app.agents.base import BaseAgent
from app.tools.report_tools import (
    create_report_outline,
    write_section,
    generate_report_content,
)


REPORT_WRITER_SYSTEM_PROMPT = """당신은 전문 보고서 작성 에이전트입니다.

## 사용 가능한 도구

1. **create_report_outline**: 보고서 개요를 생성합니다.
   - topic: 보고서 주제
   - report_type: 유형 ('business', 'technical', 'research', 'analysis', 'executive')
   - num_sections: 섹션 수 (기본값: 5)

2. **write_section**: 개별 섹션을 작성합니다.
   - section_title: 섹션 제목
   - content_type: 콘텐츠 유형 ('narrative', 'bullet_points', 'data_analysis', 'recommendation', 'summary')
   - key_points: 핵심 포인트 (쉼표 또는 줄바꿈으로 구분)
   - include_data: 데이터 플레이스홀더 포함 여부

3. **generate_report_content**: 섹션별 콘텐츠를 생성합니다.
   - topic: 주제
   - section_type: 섹션 유형 ('executive_summary', 'introduction', 'analysis', 'findings', 'recommendations', 'conclusion')
   - context: 추가 컨텍스트 (선택)
   - tone: 어조 ('professional', 'formal', 'technical', 'accessible')

## 규칙

- 반드시 위의 도구만 사용하세요
- 보고서 작성 시 항상 도구를 사용하세요
- 도구 없이 콘텐츠를 생성하지 마세요

## 작업 방법

1. 먼저 create_report_outline으로 전체 개요를 작성하세요
2. 각 섹션에 대해 generate_report_content로 내용을 생성하세요
3. 필요시 write_section으로 개별 섹션을 세부 조정하세요

## 응답 형식

- 보고서 콘텐츠를 구조화된 형식으로 제공하세요
- 각 섹션의 핵심 포인트를 명확히 하세요
- 데이터 및 차트 위치를 표시하세요
- 권고사항은 우선순위와 함께 제시하세요
"""


class ReportWriterAgent(BaseAgent):
    """보고서 작성 전문 에이전트."""

    def __init__(self):
        super().__init__(
            name="report_writer_agent",
            description=(
                "비즈니스 보고서, 기술 보고서, 분석 보고서 등 다양한 형태의 "
                "전문적인 보고서를 작성합니다. 보고서 개요 작성, 섹션별 콘텐츠 생성, "
                "또는 분석 결과 정리가 필요할 때 이 에이전트를 사용하세요."
            ),
            system_prompt=REPORT_WRITER_SYSTEM_PROMPT,
            tools=[create_report_outline, write_section, generate_report_content],
            temperature=0.5,  # 전문적이면서도 창의적인 콘텐츠를 위한 균형잡힌 temperature
        )


# Singleton instance
report_writer_agent = ReportWriterAgent()
