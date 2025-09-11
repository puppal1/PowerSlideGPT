# 2025-09-10 13:00:00 - Design manager for PowerPoint templates and layouts
import os
from pptx import Presentation
from logger_config import logger

class DesignManager:
    """
    Manages PowerPoint design templates.

    - Loads .pptx template files from the /Designs directory.
    - Intelligently maps abstract layout types (e.g., "two_column") to the
      actual, specific layout names available in a given template file.
    - Handles fallbacks if a requested theme or a specific layout is not available.
    """

    def __init__(self):
        # 2025-09-10 21:50:00 - Updated to use blue-themed templates from template_gen
        self.designs_dir = os.path.join(os.path.dirname(__file__), "..", "Designs")
        self.blue_templates_dir = os.path.join(os.path.dirname(__file__), "..", "..", "template_gen", "templates")

    def load_template(self, theme_name: str = "technical") -> Presentation:
        """
        Loads a .pptx template file with blue theme support.

        Args:
            theme_name: The name of the theme. Supports:
                       - "technical", "executive", "marketing", "process", "analytics" (blue templates)
                       - "1", "2", etc. (legacy designs)

        Returns:
            A python-pptx Presentation object. Falls back to a default.
        """
        # 2025-09-10 21:50:00 - Try blue templates first
        blue_template_mapping = {
            "technical": "technical_styled_blue_template.pptx",
            "executive": "executive_styled_blue_template.pptx", 
            "marketing": "marketing_styled_blue_template.pptx",
            "process": "process_styled_blue_template.pptx",
            "analytics": "analytics_styled_blue_template.pptx"
        }
        
        # Try blue template first
        if theme_name in blue_template_mapping:
            template_filename = blue_template_mapping[theme_name]
            template_path = os.path.join(self.blue_templates_dir, template_filename)
            
            if os.path.exists(template_path):
                logger.info(f"Loading blue template: {template_path}")
                try:
                    return Presentation(template_path)
                except Exception as e:
                    logger.error(f"Failed to load blue template '{template_path}'. Error: {e}")
            else:
                logger.warning(f"Blue template '{template_path}' not found. Trying fallback...")
        
        # Fallback to legacy designs
        template_path = os.path.join(self.designs_dir, f"Design-{theme_name}.pptx")
        
        if os.path.exists(template_path):
            logger.info(f"Loading legacy design template: {template_path}")
            try:
                return Presentation(template_path)
            except Exception as e:
                logger.error(f"Failed to load template '{template_path}'. Error: {e}")
        
        # Fallback to technical blue template
        fallback_path = os.path.join(self.blue_templates_dir, "technical_styled_blue_template.pptx")
        if os.path.exists(fallback_path):
            logger.warning(f"Theme '{theme_name}' not found. Using blue template fallback: {fallback_path}")
            try:
                return Presentation(fallback_path)
            except Exception as e:
                logger.error(f"Failed to load blue template fallback '{fallback_path}'. Error: {e}")

        # Ultimate fallback: create a new presentation with default layouts
        logger.error("No valid templates found. Creating a new presentation from scratch.")
        return Presentation()

    def get_layout_map(self, prs: Presentation) -> dict:
        """
        Inspects a presentation object and maps abstract layout types to real layout names.

        This is a critical step. It allows the LLM to request "two_column" without needing
        to know if the template calls it "Title and Two Content" or "2 Column Layout".

        Args:
            prs: The python-pptx Presentation object (the loaded template).

        Returns:
            A dictionary mapping abstract names to real layout names.
        """
        layout_map = {}
        available_layouts = [layout.name for layout in prs.slide_layouts]
        logger.info(f"Available layouts in template: {available_layouts}")

        # --- Mapping Logic ---
        # The order of checks is important (from more specific to less specific)

        # Map 'title_slide'
        title_candidates = ["Title Slide", "Title Only", "Title"]
        for candidate in title_candidates:
            if candidate in available_layouts:
                layout_map["title_slide"] = candidate
                break
        
        # Map 'single_column'
        single_col_candidates = ["Title and Content", "Title and Body", "Content with Caption"]
        for candidate in single_col_candidates:
            if candidate in available_layouts:
                layout_map["single_column"] = candidate
                break

        # Map 'two_column' - prioritize actual two-column layouts
        two_col_candidates = ["Two Content", "Zwei Inhalte", "Comparison", "Vergleich", "Title and Two Content"]
        for candidate in two_col_candidates:
            if candidate in available_layouts:
                layout_map["two_column"] = candidate
                break
        
        # If no dedicated two-column layout found, fall back to Title and Content
        if "two_column" not in layout_map and "Title and Content" in available_layouts:
            layout_map["two_column"] = "Title and Content"
            logger.info("Using 'Title and Content' as fallback for two_column layout")
        
        # Map 'three_column'
        three_col_candidates = ["Three Content", "3 Content", "Vergleich", "Comparison"]
        for candidate in three_col_candidates:
            if candidate in available_layouts:
                layout_map["three_column"] = candidate
                break
        
        # --- Fallback Logic ---
        # Ensure every abstract layout has at least some mapping
        if "title_slide" not in layout_map and available_layouts:
            layout_map["title_slide"] = available_layouts[0] # Usually a title slide
        if "single_column" not in layout_map and "title_slide" in layout_map:
            layout_map["single_column"] = layout_map["title_slide"]
        if "two_column" not in layout_map and "single_column" in layout_map:
            layout_map["two_column"] = layout_map["single_column"] # Fallback to single column
        if "three_column" not in layout_map and "two_column" in layout_map:
            layout_map["three_column"] = layout_map["two_column"] # Fallback to two column

        logger.info(f"Final layout map: {layout_map}")
        return layout_map
