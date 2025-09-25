# 2025-01-11 17:56:00 - LLM module initialization
"""
LLM components for the new pipe system
"""

from .template_aware_llm import TemplateAwareLLM
from .enhanced_prompt_builder import EnhancedPromptBuilder

__all__ = ['TemplateAwareLLM', 'EnhancedPromptBuilder']
