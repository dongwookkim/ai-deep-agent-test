"""
Agents package - Multi-agent system with supervisor pattern.
"""
from .base import BaseAgent
from .supervisor import SupervisorAgent, supervisor_agent

__all__ = [
    "BaseAgent",
    "SupervisorAgent",
    "supervisor_agent",
]
