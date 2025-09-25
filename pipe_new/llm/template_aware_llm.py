# 2025-01-11 17:56:00 - Template-aware LLM interface
"""
Template-Aware LLM Interface for PowerSlideGPT
Connects with Ollama for template-aware content generation
"""

import json
import logging
from typing import Dict, Any, Optional
import sys
import os

# Add LLMInterface to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'LLMInterface'))

try:
    from ollama_connector import call_text_model
    OLLAMA_AVAILABLE = True
except ImportError:
    logger = logging.getLogger(__name__)
    logger.warning("ollama_connector not found")
    OLLAMA_AVAILABLE = False

logger = logging.getLogger(__name__)

class TemplateAwareLLM:
    """
    LLM interface with template awareness
    """
    
    def __init__(self, model_name: str = "mistral:7b"):
        """
        Initialize template-aware LLM
        
        Args:
            model_name: Name of the LLM model to use
        """
        self.model_name = model_name
        self.ollama_available = OLLAMA_AVAILABLE
        
        if self.ollama_available:
            logger.info(f"Template-aware LLM initialized with model: {model_name}")
        else:
            logger.warning("ollama not available")
    
    def generate_content(self, enhanced_prompt: str) -> Dict[str, Any]:
        """
        Generate slide content using template-aware LLM
        
        Args:
            enhanced_prompt: Enhanced prompt with template context
            
        Returns:
            Generated slide content as dictionary
        """
        try:
            if self.ollama_available:
                # Use existing call_text_model with custom_prompt parameter
                logger.info(f"Calling {self.model_name} for template-aware content generation")
                content = call_text_model(
                    custom_prompt=enhanced_prompt, 
                    model_name=self.model_name
                )
                return self._parse_json_response(content)
            else:
                logger.error("ollama_connector not available for template-aware generation")
                return self._get_fallback_content()
                
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            return self._get_fallback_content()
    
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON response from LLM"""
        try:
            # Try to find JSON in response - look for code blocks first
            import re
            
            # Look for JSON in code blocks
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Look for JSON without code blocks
                start_idx = response.find('{')
                end_idx = response.rfind('}') + 1
                
                if start_idx != -1 and end_idx > start_idx:
                    json_str = response[start_idx:end_idx]
                else:
                    logger.warning("No JSON found in response, using fallback")
                    return self._get_fallback_content()
            
            # Clean up the JSON string
            json_str = json_str.strip()
            
            # Parse the JSON
            parsed_json = json.loads(json_str)
            
            # Ensure template_aware flag is set
            parsed_json['template_aware'] = True
            parsed_json['generated_by'] = 'template_aware_llm'
            
            logger.info("Successfully parsed template-aware JSON response")
            return parsed_json
                
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            logger.error(f"Response content: {response[:500]}...")
            return self._get_fallback_content()
    
    
    def _get_fallback_content(self) -> Dict[str, Any]:
        """Get fallback content when generation fails"""
        return {
            "slides": [
                {
                    "title": "Error: Content Generation Failed",
                    "content": "• Unable to generate content\n• Please check your input\n• Try again with different content",
                    "layout": "content",
                    "notes": "Fallback content due to generation error"
                }
            ],
            "template_aware": False,
            "generated_by": "fallback"
        }
    
    def is_available(self) -> bool:
        """Check if LLM is available"""
        return self.ollama_available
