# 2025-01-11 17:56:00 - Presentation builder for new pipe system
"""
Presentation Builder for PowerSlideGPT
Builds presentations using the new template-aware system
"""

import logging
from typing import Dict, Any, Optional
import os
import sys
from datetime import datetime

# No longer importing legacy PowerPoint generation components
# This system focuses on template-aware content generation only

logger = logging.getLogger(__name__)

class PresentationBuilder:
    """
    Builds presentations using the new template-aware system
    """
    
    def __init__(self, model_name: str = "mistral:7b"):
        """
        Initialize presentation builder for template-aware content generation
        
        Args:
            model_name: LLM model name to use
        """
        self.model_name = model_name
        logger.info(f"PresentationBuilder initialized for template-aware content generation")
    
    def build_presentation(self, content: Dict[str, Any], template_name: str = "blue_technical") -> Optional[Dict[str, Any]]:
        """
        Process template-aware content and return JSON for UI
        Only enhances if LLM didn't provide complete structure
        
        Args:
            content: Template-aware content dictionary from LLM
            template_name: Name of template used
            
        Returns:
            Content dictionary (enhanced only if necessary), or None if failed
        """
        try:
            logger.info(f"Processing template-aware content with template: {template_name}")
            
            # Validate basic content structure
            if not self._validate_basic_content(content):
                logger.error("Basic content validation failed")
                return None
            
            # Check if LLM provided complete structure
            if self._is_complete_llm_response(content):
                logger.info("LLM provided complete JSON structure, using as-is")
                return content
            else:
                logger.info("LLM response incomplete, enhancing with missing fields")
                enhanced_content = self._enhance_content_with_template_info(content, template_name)
                logger.info(f"Successfully processed {len(enhanced_content.get('slides', []))} slides")
                return enhanced_content
            
        except Exception as e:
            logger.error(f"Error processing content: {e}")
            return None
    
    def _validate_basic_content(self, content: Dict[str, Any]) -> bool:
        """Validate basic content structure (slides array exists)"""
        try:
            if 'slides' not in content:
                return False
            
            slides = content['slides']
            if not isinstance(slides, list) or len(slides) == 0:
                return False
            
            # Check each slide has required fields
            for slide in slides:
                if not all(field in slide for field in ['title', 'content', 'layout', 'smart_art_type', 'smart_art_layout']):
                    return False
                
                # Check color fields are strings
                color_fields = ['title_color', 'content_color', 'background_color', 'accent_color']
                for field in color_fields:
                    if field in slide and not isinstance(slide[field], str):
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating basic content: {e}")
            return False
    
    def _is_complete_llm_response(self, content: Dict[str, Any]) -> bool:
        """Check if LLM provided complete JSON structure"""
        try:
            # Check for top-level metadata
            required_top_level = ['template_aware', 'generated_by', 'template_info', 'processing_info']
            if not all(field in content for field in required_top_level):
                return False
            
            # Check template_info structure
            template_info = content.get('template_info', {})
            required_template_info = ['template_name', 'processed_at', 'total_slides', 'layouts_used']
            if not all(field in template_info for field in required_template_info):
                return False
            
            # Check processing_info structure
            processing_info = content.get('processing_info', {})
            required_processing_info = ['system', 'version', 'model_used']
            if not all(field in processing_info for field in required_processing_info):
                return False
            
            # Check slides have all required fields
            for slide in content.get('slides', []):
                required_slide_fields = ['slide_number', 'template_aware', 'column_info']
                if not all(field in slide for field in required_slide_fields):
                    return False
                
                # Check column_info structure
                column_info = slide.get('column_info', {})
                required_column_info = ['total_bullets', 'estimated_columns', 'content_length', 'has_balanced_content']
                if not all(field in column_info for field in required_column_info):
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking complete LLM response: {e}")
            return False
    
    def _validate_content(self, content: Dict[str, Any]) -> bool:
        """Validate content structure"""
        try:
            if 'slides' not in content:
                return False
            
            slides = content['slides']
            if not isinstance(slides, list) or len(slides) == 0:
                return False
            
            # Check each slide has required fields
            for slide in slides:
                if not all(field in slide for field in ['title', 'content', 'layout', 'smart_art_type', 'smart_art_layout']):
                    return False
                
                # Check color fields are strings
                color_fields = ['title_color', 'content_color', 'background_color', 'accent_color']
                for field in color_fields:
                    if field in slide and not isinstance(slide[field], str):
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating content: {e}")
            return False
    
    def _enhance_content_with_template_info(self, content: Dict[str, Any], template_name: str) -> Dict[str, Any]:
        """Enhance content with template information for UI display"""
        try:
            enhanced_content = content.copy()
            
            # Add template information
            enhanced_content['template_info'] = {
                'template_name': template_name,
                'processed_at': datetime.now().isoformat(),
                'total_slides': len(content.get('slides', [])),
                'layouts_used': list(set(slide.get('layout', 'content') for slide in content.get('slides', [])))
            }
            
            # Add processing metadata
            enhanced_content['processing_info'] = {
                'system': 'template_aware_pipe',
                'version': '1.0',
                'model_used': self.model_name
            }
            
            # Enhance each slide with additional metadata
            for i, slide in enumerate(enhanced_content.get('slides', [])):
                slide['slide_number'] = i + 1
                slide['template_aware'] = True
                
                # Add column information for multi-column layouts
                if slide.get('layout') in ['two_column', 'three_column']:
                    slide['column_info'] = self._analyze_column_content(slide.get('content', ''))
            
            return enhanced_content
            
        except Exception as e:
            logger.error(f"Error enhancing content: {e}")
            return content
    
    def _analyze_column_content(self, content: str) -> Dict[str, Any]:
        """Analyze content for column layout information"""
        try:
            # Handle case where content might be a list
            if isinstance(content, list):
                content = '\n'.join(content)
            
            content = str(content)
            
            # Count bullet points
            bullet_count = content.count('•')
            
            # Estimate column distribution
            if bullet_count >= 4:
                return {
                    'total_bullets': bullet_count,
                    'estimated_columns': 2 if bullet_count <= 6 else 3,
                    'content_length': len(content),
                    'has_balanced_content': bullet_count % 2 == 0
                }
            else:
                return {
                    'total_bullets': bullet_count,
                    'estimated_columns': 1,
                    'content_length': len(content),
                    'has_balanced_content': True
                }
                
        except Exception as e:
            logger.error(f"Error analyzing column content: {e}")
            return {'error': str(e)}