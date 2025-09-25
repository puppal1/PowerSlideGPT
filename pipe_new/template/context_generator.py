# 2025-01-11 17:56:00 - Template context generator
"""
Template Context Generator for PowerSlideGPT
Generates template-specific context for enhanced prompt building
"""

import logging
from typing import Dict, Any, List
import os

logger = logging.getLogger(__name__)

class TemplateContextGenerator:
    """
    Generates template context for enhanced prompts
    """
    
    def __init__(self):
        self.template_configs = self._load_template_configs()
    
    def get_template_context(self, template_name: str) -> Dict[str, Any]:
        """
        Get template context for a specific template
        
        Args:
            template_name: Name of the template
            
        Returns:
            Template context dictionary
        """
        try:
            if template_name in self.template_configs:
                return self.template_configs[template_name]
            else:
                logger.warning(f"Template '{template_name}' not found, using default")
                return self.template_configs['default']
                
        except Exception as e:
            logger.error(f"Error getting template context: {e}")
            return self.template_configs['default']
    
    def _load_template_configs(self) -> Dict[str, Dict[str, Any]]:
        """Load template configurations"""
        return {
            'blue_technical': {
                'template_name': 'blue_technical',
                'available_layouts': ['content', 'two_column', 'title_slide'],
                'design_elements': {
                    'blue_sidebar': True,
                    'accent_colors': ['#2E86AB', '#A23B72', '#F18F01']
                },
                'positioning_rules': [
                    'Content should be left-aligned to work with blue sidebar',
                    'Use two-column layout for comparison slides',
                    'Title slides should be centered'
                ],
                'color_scheme': {
                    'primary': '#2E86AB',
                    'secondary': '#A23B72',
                    'accent': '#F18F01'
                },
                'constraints': [
                    'Maximum 3 slides per presentation',
                    'Content must fit within blue sidebar design',
                    'Use professional language'
                ],
                'total_slides': 3
            },
            'clean_blue': {
                'template_name': 'clean_blue',
                'available_layouts': ['content', 'two_column', 'three_column', 'title_slide'],
                'design_elements': {
                    'blue_sidebar': False,
                    'accent_colors': ['#1E3A8A', '#3B82F6', '#60A5FA']
                },
                'positioning_rules': [
                    'Content can be centered or left-aligned',
                    'Use multiple columns for complex information',
                    'Maintain clean, minimal design'
                ],
                'color_scheme': {
                    'primary': '#1E3A8A',
                    'secondary': '#3B82F6',
                    'accent': '#60A5FA'
                },
                'constraints': [
                    'Keep design clean and minimal',
                    'Use appropriate spacing',
                    'Maintain readability'
                ],
                'total_slides': 5
            },
            'default': {
                'template_name': 'default',
                'available_layouts': ['content', 'two_column', 'title_slide'],
                'design_elements': {
                    'blue_sidebar': False,
                    'accent_colors': ['#333333', '#666666', '#999999']
                },
                'positioning_rules': [
                    'Use standard presentation layouts',
                    'Maintain professional appearance',
                    'Ensure content readability'
                ],
                'color_scheme': {
                    'primary': '#333333',
                    'secondary': '#666666',
                    'accent': '#999999'
                },
                'constraints': [
                    'Follow standard presentation guidelines',
                    'Use professional language',
                    'Maintain consistent formatting'
                ],
                'total_slides': 4
            }
        }
    
    def get_available_templates(self) -> List[str]:
        """Get list of available template names"""
        return list(self.template_configs.keys())
    
    def add_custom_template(self, template_name: str, config: Dict[str, Any]) -> bool:
        """
        Add a custom template configuration
        
        Args:
            template_name: Name of the template
            config: Template configuration
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.template_configs[template_name] = config
            logger.info(f"Added custom template: {template_name}")
            return True
        except Exception as e:
            logger.error(f"Error adding custom template: {e}")
            return False
