"""
Lease Sherpa - Agentic AI system for lease contract analysis and housing advisory services.

This package provides intelligent agents that can:
- Analyze lease contracts and create RAG systems
- Research current housing legislation
- Provide personalized advisory services
- Draft formal letters to housing associations
- Assist with staircasing strategies for shared ownership properties
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__description__ = "Agentic AI lease advisory system"

# Core imports for easy access
from .core.config import Settings
from .core.orchestrator import LeaseAdvisorOrchestrator

__all__ = [
    "Settings",
    "LeaseAdvisorOrchestrator",
]