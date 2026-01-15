"""
Report writing tools for the Report Writer Agent.
"""
import json
from typing import Optional
from langchain.tools import tool


@tool
def create_report_outline(
    topic: str,
    report_type: str = "business",
    num_sections: int = 5
) -> str:
    """Create an outline for a report document.

    Args:
        topic: The main topic/subject of the report
        report_type: Type of report - 'business', 'technical', 'research',
                    'analysis', or 'executive'
        num_sections: Number of main sections (default: 5)

    Returns:
        JSON structure containing the report outline with sections and subsections
    """
    outline = {
        "title": topic,
        "report_type": report_type,
        "total_sections": num_sections,
        "sections": []
    }

    # Generate section structure based on report type
    if report_type == "executive":
        section_templates = [
            ("Executive Summary", ["Key Findings", "Recommendations", "Impact Assessment"]),
            ("Current Situation", ["Background", "Problem Statement", "Stakeholders"]),
            ("Analysis", ["Data Overview", "Key Metrics", "Trend Analysis"]),
            ("Recommendations", ["Strategic Options", "Proposed Actions", "Resource Requirements"]),
            ("Implementation Plan", ["Timeline", "Milestones", "Success Criteria"]),
            ("Conclusion", ["Summary", "Next Steps", "Appendix References"]),
        ]
    elif report_type == "technical":
        section_templates = [
            ("Introduction", ["Purpose", "Scope", "Definitions"]),
            ("Technical Background", ["System Overview", "Architecture", "Technologies"]),
            ("Methodology", ["Approach", "Tools Used", "Data Sources"]),
            ("Findings", ["Technical Analysis", "Performance Metrics", "Issues Identified"]),
            ("Recommendations", ["Technical Solutions", "Implementation Steps", "Risk Mitigation"]),
            ("Appendix", ["Technical Specifications", "Code Samples", "References"]),
        ]
    elif report_type == "research":
        section_templates = [
            ("Abstract", ["Purpose", "Methods", "Key Findings"]),
            ("Introduction", ["Background", "Research Questions", "Objectives"]),
            ("Literature Review", ["Previous Studies", "Theoretical Framework", "Gap Analysis"]),
            ("Methodology", ["Research Design", "Data Collection", "Analysis Methods"]),
            ("Results", ["Data Presentation", "Statistical Analysis", "Key Findings"]),
            ("Discussion", ["Interpretation", "Implications", "Limitations"]),
            ("Conclusion", ["Summary", "Recommendations", "Future Research"]),
        ]
    elif report_type == "analysis":
        section_templates = [
            ("Executive Summary", ["Overview", "Key Findings", "Recommendations"]),
            ("Introduction", ["Purpose", "Scope", "Methodology"]),
            ("Data Analysis", ["Data Sources", "Analysis Framework", "Key Metrics"]),
            ("Findings", ["Primary Findings", "Secondary Findings", "Patterns Identified"]),
            ("Implications", ["Business Impact", "Risk Assessment", "Opportunities"]),
            ("Recommendations", ["Action Items", "Priority Matrix", "Timeline"]),
        ]
    else:  # business or default
        section_templates = [
            ("Executive Summary", ["Purpose", "Key Findings", "Recommendations"]),
            ("Introduction", ["Background", "Objectives", "Scope"]),
            ("Analysis", ["Current State", "Market Analysis", "Competitive Landscape"]),
            ("Findings", ["Key Insights", "Data Summary", "Trends"]),
            ("Recommendations", ["Strategic Actions", "Implementation Plan", "Resource Needs"]),
            ("Conclusion", ["Summary", "Next Steps", "Timeline"]),
        ]

    for i in range(min(num_sections, len(section_templates))):
        title, subsections = section_templates[i]
        outline["sections"].append({
            "section_number": i + 1,
            "title": title,
            "subsections": subsections,
            "estimated_length": "1-2 pages"
        })

    return json.dumps(outline, indent=2, ensure_ascii=False)


@tool
def write_section(
    section_title: str,
    content_type: str,
    key_points: str,
    include_data: bool = False
) -> str:
    """Write a specific section of the report.

    Args:
        section_title: The title of the section
        content_type: Type of content - 'narrative', 'bullet_points',
                     'data_analysis', 'recommendation', or 'summary'
        key_points: Main points to cover in the section (comma or newline separated)
        include_data: Whether to include data placeholders

    Returns:
        JSON structure representing the section content
    """
    section = {
        "title": section_title,
        "content_type": content_type,
        "content": []
    }

    points = [p.strip() for p in key_points.replace("\n", ",").split(",") if p.strip()]

    if content_type == "narrative":
        section["content"].append({
            "type": "paragraph",
            "text": f"This section covers {section_title.lower()}. " +
                   " ".join([f"{point}." for point in points])
        })
    elif content_type == "bullet_points":
        section["content"].append({
            "type": "bullet_list",
            "items": points
        })
    elif content_type == "data_analysis":
        section["content"].append({
            "type": "analysis",
            "findings": points,
            "data_placeholder": include_data
        })
    elif content_type == "recommendation":
        section["content"].append({
            "type": "recommendations",
            "items": [{"recommendation": p, "priority": "High" if i == 0 else "Medium"}
                     for i, p in enumerate(points)]
        })
    else:  # summary
        section["content"].append({
            "type": "summary",
            "key_takeaways": points
        })

    if include_data:
        section["data_placeholders"] = {
            "charts": ["[Chart: Relevant visualization]"],
            "tables": ["[Table: Supporting data]"]
        }

    return json.dumps(section, indent=2, ensure_ascii=False)


@tool
def generate_report_content(
    topic: str,
    section_type: str,
    context: Optional[str] = None,
    tone: str = "professional"
) -> str:
    """Generate content for a specific type of report section.

    Args:
        topic: The topic for the content
        section_type: Type of section - 'executive_summary', 'introduction',
                     'analysis', 'findings', 'recommendations', 'conclusion'
        context: Optional additional context to inform content generation
        tone: Writing tone - 'professional', 'formal', 'technical', 'accessible'

    Returns:
        Generated content appropriate for the section type
    """
    content_templates = {
        "executive_summary": {
            "title": "Executive Summary",
            "structure": {
                "overview": f"This report examines {topic} and provides actionable recommendations.",
                "key_findings": [
                    f"Finding 1 related to {topic}",
                    f"Finding 2 with significant implications",
                    f"Finding 3 requiring immediate attention"
                ],
                "recommendations": [
                    "Primary recommendation with expected impact",
                    "Secondary recommendation for long-term improvement",
                    "Supporting action items"
                ]
            },
            "tone": tone
        },
        "introduction": {
            "title": "Introduction",
            "structure": {
                "background": f"The context and background of {topic}.",
                "purpose": "The purpose of this report is to analyze and provide recommendations.",
                "scope": "This report covers the following areas...",
                "methodology": "The analysis was conducted using..."
            },
            "tone": tone
        },
        "analysis": {
            "title": "Analysis",
            "structure": {
                "framework": "Analysis framework and approach",
                "data_sources": ["Primary data source", "Secondary data source"],
                "key_metrics": [
                    {"metric": "Metric 1", "value": "[Value]", "trend": "Increasing"},
                    {"metric": "Metric 2", "value": "[Value]", "trend": "Stable"}
                ],
                "insights": f"Key analytical insights about {topic}"
            },
            "tone": tone
        },
        "findings": {
            "title": "Findings",
            "structure": {
                "primary_findings": [
                    f"Major finding regarding {topic}",
                    "Supporting evidence and data",
                    "Implications of this finding"
                ],
                "secondary_findings": [
                    "Additional observations",
                    "Contextual factors"
                ],
                "data_summary": {
                    "quantitative": "[Quantitative data summary]",
                    "qualitative": "[Qualitative observations]"
                }
            },
            "tone": tone
        },
        "recommendations": {
            "title": "Recommendations",
            "structure": {
                "strategic_recommendations": [
                    {
                        "recommendation": f"Strategic action for {topic}",
                        "rationale": "Based on analysis findings",
                        "priority": "High",
                        "timeline": "Short-term (0-3 months)"
                    }
                ],
                "tactical_recommendations": [
                    {
                        "recommendation": "Tactical implementation step",
                        "resources_required": "Team, budget, tools",
                        "expected_outcome": "Measurable improvement"
                    }
                ],
                "risk_mitigation": "Potential risks and mitigation strategies"
            },
            "tone": tone
        },
        "conclusion": {
            "title": "Conclusion",
            "structure": {
                "summary": f"Summary of key points regarding {topic}",
                "key_takeaways": [
                    "Primary takeaway",
                    "Secondary takeaway",
                    "Call to action"
                ],
                "next_steps": [
                    "Immediate action item",
                    "Follow-up activities",
                    "Review timeline"
                ]
            },
            "tone": tone
        }
    }

    template = content_templates.get(section_type, content_templates["analysis"])

    if context:
        template["additional_context"] = context

    return json.dumps(template, indent=2, ensure_ascii=False)
