# 2025-01-11 17:56:00 - Enhanced prompt builder with template awareness
"""
Enhanced Prompt Builder for PowerSlideGPT
Builds enhanced prompts with template context for better LLM responses
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class EnhancedPromptBuilder:
    """
    Builds enhanced prompts with template context
    """
    
    def __init__(self):
        self.base_prompt = self._get_base_prompt()
    
    def build_prompt(self, user_text: str, template_context: Dict[str, Any], 
                    slide_count: int = 3) -> str:
        """
        Build enhanced prompt with template context
        
        Args:
            user_text: User's input text
            template_context: Template context from TemplateContextGenerator
            slide_count: Number of slides requested
            
        Returns:
            Enhanced prompt for LLM
        """
        try:
            # Format template context
            context_text = self._format_template_context(template_context)
            
            # Build enhanced prompt
            enhanced_prompt = f"""
{self.base_prompt}

{context_text}

USER REQUEST:
{user_text}

SLIDE COUNT REQUESTED: {slide_count}

INSTRUCTIONS:
1. Generate content for exactly {slide_count} slides
2. Follow the template guidelines above
3. Use appropriate layouts for each slide
4. Ensure content works with the blue sidebar design
5. Include specific layout suggestions for each slide
6. Make content engaging and professional

Please generate the slide content JSON following the template constraints.
"""
            
            logger.info(f"Built enhanced prompt with template context for {slide_count} slides")
            return enhanced_prompt.strip()
            
        except Exception as e:
            logger.error(f"Error building prompt: {e}")
            return self._get_fallback_prompt(user_text, slide_count)
    
    def _format_template_context(self, context: Dict[str, Any]) -> str:
        """Format template context for prompt"""
        return f"""
TEMPLATE CONTEXT for {context['template_name'].upper()}:

AVAILABLE LAYOUTS: {', '.join(context['available_layouts'])}

DESIGN ELEMENTS:
- Blue Sidebar: {'Yes' if context['design_elements']['blue_sidebar'] else 'No'}
- Accent Colors: {', '.join(context['design_elements']['accent_colors'])}

POSITIONING RULES:
{chr(10).join(f"- {rule}" for rule in context['positioning_rules'])}

COLOR SCHEME:
{chr(10).join(f"- {key}: {value}" for key, value in context['color_scheme'].items())}

CONSTRAINTS:
{chr(10).join(f"- {constraint}" for constraint in context['constraints'])}

TOTAL SLIDES AVAILABLE: {context['total_slides']}
"""
    
    def _get_base_prompt(self) -> str:
        """Get base prompt for slide generation"""
        return """
You are PowerSlideGPT, an AI that generates professional PowerPoint presentations.

Your task is to create engaging slide content that follows template guidelines and works with the provided design elements.

CRITICAL: You MUST return ONLY valid JSON. No explanations, no markdown, no code blocks - just pure JSON.

For each slide, provide:
- title: Clear, engaging title (string)
- layout: One of: "content", "two_column", "three_column", "title_slide" (string)
- smart_art_type: One of: "Basic Bullet List", "Process Layout", "Cycle Layout", "Timeline Layout", "Hierarchy Layout", "Relationship Layout", "Grid Layout", "Two Column Layout", "Three Column Layout", "Title and Content" (string)
- smart_art_layout: Specific instructions for how to arrange content in the layout (string)
- title_color: Hex color code for title (string)
- content_color: Hex color code for content (string)
- background_color: Hex color code for background (string)
- accent_color: Hex color code for accents (string)
- slide_number: Sequential number starting from 1 (integer)
- template_aware: Always true (boolean)
- content: Single string with \n-separated bullets for quick reading (string)
- layout_info: Object describing how to place every bullet/element on the slide
  - total_columns: Integer (1-3) matching the layout
  - columns: Array of column objects (see below)
  - visual_guidance: String with positioning tips (optional but recommended)
- layout_info.columns[] structure:
  - id: Column index starting at 1
  - label: Short descriptive heading for the column (string)
  - bullets: Array of bullet strings (must map 1:1 and in the same order as the content string)
  - visuals: Optional object with icon/accent/background guidance (e.g., {"icon": "🔍", "accent_color": "#A23B72"})
- column_info: Object with total_bullets, estimated_columns, content_length, has_balanced_content (derived from layout_info)

Also include these top-level fields:
- template_aware: Always true (boolean)
- generated_by: Always "template_aware_llm" (string)
- template_info: Object with template_name, processed_at (ISO timestamp), total_slides, layouts_used array
- processing_info: Object with system: "template_aware_pipe", version: "1.0", model_used: "mistral:7b"

SLIDE NUMBERING HINT:
- Slide 1: Usually introduction/overview (use "title_slide" or "content")
- Middle slides: Detailed content (use "content", "two_column", or "three_column")
- Final slide: Summary/conclusion (use "content" or "title_slide")

EXAMPLE JSON FORMAT (EXACT STRUCTURE REQUIRED):
{
  "slides": [
    {
      "title": "Introduction to AI and Machine Learning",
      "layout": "content",
      "smart_art_type": "Basic Bullet List",
      "smart_art_layout": "Single column with left-aligned bullets. Use blue accent bullets with icons for each point.",
      "title_color": "#2E86AB",
      "content_color": "#333333",
      "background_color": "#FFFFFF",
      "accent_color": "#A23B72",
      "slide_number": 1,
      "template_aware": true,
      "content": "• Overview of Artificial Intelligence\\n• Key concepts and principles\\n• Applications in modern technology\\n• Future potential and trends",
      "layout_info": {
        "total_columns": 1,
        "columns": [
          {
            "id": 1,
            "label": "Overview",
            "bullets": [
              "Overview of Artificial Intelligence",
              "Key concepts and principles",
              "Applications in modern technology",
              "Future potential and trends"
            ],
            "visuals": {
              "icon": "🤖",
              "accent_color": "#A23B72"
            }
          }
        ],
        "visual_guidance": "Left-align the column inside the blue sidebar and use icon bullets."
      },
      "column_info": {
        "total_bullets": 4,
        "estimated_columns": 1,
        "content_length": 156,
        "has_balanced_content": true
      }
    },
    {
      "title": "Key Features and Benefits",
      "layout": "two_column",
      "smart_art_type": "Two Column Layout",
      "smart_art_layout": "Split bullets 1-3 in left column, bullets 4-6 in right column. Left column: Technical benefits. Right column: Business benefits. Use connecting arrows between related points.",
      "title_color": "#2E86AB",
      "content_color": "#333333",
      "background_color": "#F8F9FA",
      "accent_color": "#A23B72",
      "slide_number": 2,
      "template_aware": true,
      "content": "• Advanced capabilities and performance\\n• Real-world applications\\n• Cost-effectiveness\\n• Scalability and flexibility\\n• Integration benefits\\n• Future-proof technology",
      "layout_info": {
        "total_columns": 2,
        "columns": [
          {
            "id": 1,
            "label": "Technical Benefits",
            "bullets": [
              "Advanced capabilities and performance",
              "Scalability and flexibility",
              "Future-proof technology"
            ],
            "visuals": {
              "icon": "⚙️",
              "accent_color": "#2E86AB"
            }
          },
          {
            "id": 2,
            "label": "Business Benefits",
            "bullets": [
              "Real-world applications",
              "Cost-effectiveness",
              "Integration benefits"
            ],
            "visuals": {
              "icon": "💼",
              "accent_color": "#A23B72"
            }
          }
        ],
        "visual_guidance": "Place columns side by side with equal width. Draw light connectors between related bullets across columns."
      },
      "column_info": {
        "total_bullets": 6,
        "estimated_columns": 2,
        "content_length": 198,
        "has_balanced_content": true
      }
    },
    {
      "title": "Implementation Strategies",
      "layout": "three_column",
      "smart_art_type": "Process Layout",
      "smart_art_layout": "Arrange bullets 1-3 in left column (Planning), bullets 4-6 in middle column (Implementation), bullets 7-8 in right column (Monitoring). Use arrows connecting each phase with progress indicators.",
      "title_color": "#2E86AB",
      "content_color": "#333333",
      "background_color": "#FFFFFF",
      "accent_color": "#A23B72",
      "slide_number": 3,
      "template_aware": true,
      "content": "• Step-by-step implementation process\\n• Best practices and methodologies\\n• Common challenges and solutions\\n• Success metrics and KPIs\\n• Timeline and milestones\\n• Resource requirements\\n• Risk assessment\\n• Quality assurance",
      "layout_info": {
        "total_columns": 3,
        "columns": [
          {
            "id": 1,
            "label": "Planning",
            "bullets": [
              "Step-by-step implementation process",
              "Best practices and methodologies",
              "Common challenges and solutions"
            ],
            "visuals": {
              "icon": "🧭",
              "accent_color": "#1F4E79"
            }
          },
          {
            "id": 2,
            "label": "Implementation",
            "bullets": [
              "Success metrics and KPIs",
              "Timeline and milestones",
              "Resource requirements"
            ],
            "visuals": {
              "icon": "🚀",
              "accent_color": "#2E86AB"
            }
          },
          {
            "id": 3,
            "label": "Monitoring",
            "bullets": [
              "Risk assessment",
              "Quality assurance"
            ],
            "visuals": {
              "icon": "📊",
              "accent_color": "#A23B72"
            }
          }
        ],
        "visual_guidance": "Place columns with equal spacing. Add arrows from Planning → Implementation → Monitoring with subtle progress indicators."
      },
      "column_info": {
        "total_bullets": 8,
        "estimated_columns": 3,
        "content_length": 312,
        "has_balanced_content": false
      }
    }
  ],
  "template_aware": true,
  "generated_by": "template_aware_llm",
  "template_info": {
    "template_name": "blue_technical",
    "processed_at": "2025-01-11T18:00:00.000000",
    "total_slides": 3,
    "layouts_used": ["content", "two_column", "three_column"]
  },
  "processing_info": {
    "system": "template_aware_pipe",
    "version": "1.0",
    "model_used": "mistral:7b"
  }
}

LAYOUT RULES:
- "content": 3-5 bullet points
- "two_column": 4-8 bullet points
- "three_column": 6+ bullet points
- "title_slide": Introduction/conclusion slides

SMART ART TYPES:
- "Basic Bullet List", "Process Layout", "Cycle Layout", "Timeline Layout", "Hierarchy Layout", "Relationship Layout", "Grid Layout", "Two Column Layout", "Three Column Layout", "Title and Content"

SMART ART LAYOUT INSTRUCTIONS:
For each slide, provide specific smart_art_layout instructions that tell a non-LLM system exactly how to arrange the content, and ensure layout_info columns align 1:1 with bullets:

- "content" layout: total_columns = 1 with a single column listing every bullet in order. smart_art_layout should mention left alignment, icons, and spacing.
- "two_column" layout: total_columns = 2 with explicit mapping of bullet ranges to each column label (e.g., Column 1 = bullets 1-3). smart_art_layout should mention relationships/visual connectors.
- "three_column" layout: total_columns = 3 with explicit mapping of bullet ranges to column labels (e.g., Column 1 (Planning) = bullets 1-3). smart_art_layout should mention flow arrows.
- "title_slide" layout: total_columns = 1 with minimal bullets; smart_art_layout should describe centered positioning and styling.

CRITICAL: The layout_info.columns array is the authoritative source for where each bullet goes. smart_art_layout must reinforce these instructions verbally for designers.

COLOR RULES:
- title_color: "#2E86AB" (blue)
- content_color: "#333333" (dark gray)
- background_color: "#FFFFFF" or "#F8F9FA"
- accent_color: "#A23B72" (purple)

COLUMN INFO CALCULATION:
- total_bullets: Count the number of • symbols in content
- estimated_columns: 1 for content, 2 for two_column, 3 for three_column
- content_length: Total character count of content string
- has_balanced_content: true if total_bullets is even, false if odd

METADATA REQUIREMENTS:
- processed_at: Use current timestamp in ISO format (YYYY-MM-DDTHH:MM:SS.ffffff)
- total_slides: Count of slides in the array
- layouts_used: Array of unique layout values used across all slides
- template_name: Use the template name provided in the context
- model_used: Use "mistral:7b"

Return ONLY the complete JSON object with all fields, nothing else.
"""
    
    def _get_fallback_prompt(self, user_text: str, slide_count: int) -> str:
        """Fallback prompt if template context fails"""
        return f"""
Generate {slide_count} slides based on: {user_text}

Return as JSON with slides array containing title, content, layout, and notes for each slide.
"""
