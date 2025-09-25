# 2025-01-11 17:56:00 - Layout validator for new pipe system
"""
Layout Validator for PowerSlideGPT
Validates layout consistency and compatibility
"""

import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger(__name__)

class LayoutValidator:
    """
    Validates layout consistency and compatibility
    """
    
    def __init__(self):
        self.layout_requirements = {
            'content': {'min_columns': 1, 'max_columns': 1},
            'two_column': {'min_columns': 2, 'max_columns': 2},
            'three_column': {'min_columns': 3, 'max_columns': 3},
            'title_slide': {'min_columns': 1, 'max_columns': 1}
        }
    
    def validate_layouts(self, content: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate layout consistency
        
        Args:
            content: Content to validate
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        try:
            if 'slides' not in content:
                return True, errors  # No slides to validate
            
            slides = content['slides']
            for i, slide in enumerate(slides):
                slide_errors = self._validate_slide_layout(slide, i)
                errors.extend(slide_errors)
            
            return len(errors) == 0, errors
            
        except Exception as e:
            logger.error(f"Error validating layouts: {e}")
            errors.append(f"Layout validation error: {str(e)}")
            return False, errors
    
    def _validate_slide_layout(self, slide: Dict[str, Any], slide_index: int) -> List[str]:
        """Validate individual slide layout"""
        errors = []
        
        if 'layout' not in slide:
            return errors  # Layout validation skipped if no layout specified
        
        layout = slide['layout']
        
        # Check if layout is supported
        if layout not in self.layout_requirements:
            errors.append(f"Slide {slide_index + 1} uses unsupported layout: {layout}")
            return errors
        
        # Check layout requirements
        requirements = self.layout_requirements[layout]
        
        # For template-aware system, we don't have explicit columns
        # but we can validate based on content structure
        if 'content' in slide:
            content = slide['content']
            
            # Basic content validation
            if layout == 'two_column' and '•' in content:
                # Check if content seems suitable for two columns
                bullet_points = content.count('•')
                if bullet_points < 2:
                    errors.append(f"Slide {slide_index + 1} two_column layout has insufficient content for two columns")
            
            elif layout == 'three_column' and '•' in content:
                # Check if content seems suitable for three columns
                bullet_points = content.count('•')
                if bullet_points < 3:
                    errors.append(f"Slide {slide_index + 1} three_column layout has insufficient content for three columns")
        
        return errors
    
    def suggest_layout_improvements(self, content: Dict[str, Any]) -> List[str]:
        """
        Suggest layout improvements
        
        Args:
            content: Content to analyze
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        try:
            if 'slides' not in content:
                return suggestions
            
            slides = content['slides']
            for i, slide in enumerate(slides):
                slide_suggestions = self._suggest_slide_improvements(slide, i)
                suggestions.extend(slide_suggestions)
            
            return suggestions
            
        except Exception as e:
            logger.error(f"Error suggesting improvements: {e}")
            return suggestions
    
    def _suggest_slide_improvements(self, slide: Dict[str, Any], slide_index: int) -> List[str]:
        """Suggest improvements for individual slide"""
        suggestions = []
        
        if 'layout' not in slide or 'content' not in slide:
            return suggestions
        
        layout = slide['layout']
        content = slide['content']
        
        # Count bullet points
        bullet_count = content.count('•')
        
        # Suggest layout changes based on content
        if layout == 'content' and bullet_count > 4:
            suggestions.append(f"Slide {slide_index + 1}: Consider using 'two_column' layout for better readability")
        
        elif layout == 'two_column' and bullet_count < 2:
            suggestions.append(f"Slide {slide_index + 1}: Consider using 'content' layout for single-column content")
        
        elif layout == 'three_column' and bullet_count < 3:
            suggestions.append(f"Slide {slide_index + 1}: Consider using 'two_column' or 'content' layout")
        
        return suggestions
    
    def get_optimal_layout(self, content: str) -> str:
        """
        Suggest optimal layout for given content
        
        Args:
            content: Content to analyze
            
        Returns:
            Suggested layout
        """
        try:
            bullet_count = content.count('•')
            
            if bullet_count <= 2:
                return 'content'
            elif bullet_count <= 4:
                return 'two_column'
            else:
                return 'three_column'
                
        except Exception as e:
            logger.error(f"Error determining optimal layout: {e}")
            return 'content'
