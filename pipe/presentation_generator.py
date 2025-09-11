# 2025-09-10 13:00:00 - Orchestrator for the presentation generation pipeline
import os
import time
import re
from logger_config import logger
from .content_processor import ContentProcessor
from .design_manager import DesignManager
from .slide_builder import SlideBuilder

class PresentationGenerator:
    """
    Orchestrates the end-to-end presentation generation process.

    - Takes raw user text, theme, and slide count preferences.
    - Uses ContentProcessor to generate a structured JSON blueprint.
    - Uses DesignManager to load the correct PowerPoint template.
    - Uses SlideBuilder to render each slide from the JSON blueprint.
    - Saves the final .pptx file to the GeneratedPresentations directory.
    """

    def __init__(self, model_name: str):
        self.model_name = model_name
        self.content_processor = ContentProcessor(model_name=model_name)
        self.design_manager = DesignManager()
        self.slide_builder = SlideBuilder(self.design_manager)
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "GeneratedPresentations")
        os.makedirs(self.output_dir, exist_ok=True)

    def _generate_filename(self, title: str) -> str:
        """Creates a safe and unique filename for the presentation."""
        # Sanitize title to make it filesystem-safe
        safe_title = re.sub(r'[^\w\s-]', '', title).strip().replace(' ', '_')
        safe_title = safe_title[:50] # Truncate to a reasonable length
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        return f"{safe_title}_{timestamp}.pptx"

    def _prepare_template_for_content(self, presentation, total_slides_needed: int) -> None:
        """
        Prepare template by storing design elements. Don't modify the template.
        
        Args:
            presentation: The PowerPoint presentation object
            total_slides_needed: Total number of slides required by content JSON
        """
        current_slides = len(presentation.slides)
        logger.info(f"Template has {current_slides} slides, content needs {total_slides_needed} slides")
        
        # 2025-01-10 18:45:00 - Don't modify template at all - just store for design elements
        if current_slides > 0:
            self._template_slide_for_design = presentation.slides[0]
            logger.info(f"Stored first template slide for design element copying")
        
        logger.info(f"Template prepared: {len(presentation.slides)} slides available for content")

    def _remove_template_slides(self, presentation, user_slide_count: int) -> None:
        """
        Remove template slides, keeping only the user-generated slides.
        
        Args:
            presentation: The PowerPoint presentation object
            user_slide_count: Number of user slides that were added
        """
        total_slides = len(presentation.slides)
        template_slides = total_slides - user_slide_count
        
        if template_slides > 0:
            logger.info(f"Removing {template_slides} template slides, keeping {user_slide_count} user slides")
            
            # 2025-01-10 18:50:00 - Remove slides from the beginning (template slides)
            # Store slide IDs to remove
            slides_to_remove = []
            for i in range(template_slides):
                if i < len(presentation.slides):
                    slide = presentation.slides[i]
                    slides_to_remove.append(slide.slide_id)
            
            # Remove slides by their IDs
            for slide_id in slides_to_remove:
                for slide_id_elem in presentation.slides._sldIdLst:
                    if slide_id_elem.get('id') == str(slide_id):
                        presentation.slides._sldIdLst.remove(slide_id_elem)
                        break
            
            logger.info(f"Template slides removed. Final slide count: {len(presentation.slides)}")
        else:
            logger.info("No template slides to remove")

    def generate(self, text: str, theme_name: str, min_slides: int = 3, max_slides: int = 8, json_blueprint: dict = None) -> str:
        """
        Generates a complete PowerPoint presentation.

        Args:
            text: The raw user text (used if no blueprint is provided).
            theme_name: The name of the design theme (e.g., "1", "Amex1").
            min_slides: The minimum number of slides for the LLM to generate.
            max_slides: The maximum number of slides for the LLM to generate.
            json_blueprint: (Optional) A pre-generated JSON blueprint. If provided,
                            the call to the ContentProcessor will be skipped.

        Returns:
            The file path to the generated .pptx presentation, or None on failure.
        """
        logger.info(f"Starting presentation generation for theme '{theme_name}'.")

        # 1. Get the structured JSON blueprint from the LLM, if not provided
        if json_blueprint is None:
            logger.info("Step 1: Generating content blueprint with ContentProcessor...")
            json_blueprint = self.content_processor.process(text, min_slides, max_slides)
        else:
            logger.info("Step 1: Using pre-generated JSON blueprint.")
        
        if not json_blueprint or not json_blueprint.get("slides"):
            logger.error("Failed to generate a valid content blueprint. Aborting.")
            return None
        
        # 2. Load the specified PowerPoint design template
        logger.info(f"Step 2: Loading template '{theme_name}' with DesignManager...")
        presentation = self.design_manager.load_template(theme_name)
        layout_map = self.design_manager.get_layout_map(presentation)

        # 2.5. Prepare template for content (manage existing slides)
        slides_data = json_blueprint.get("slides", [])
        total_slides_needed = len(slides_data)
        logger.info(f"Step 2.5: Preparing template for {total_slides_needed} content slides...")
        self._prepare_template_for_content(presentation, total_slides_needed)

        # 3. Build each slide
        logger.info("Step 3: Building individual slides with SlideBuilder...")
        for slide_json in slides_data:
            logger.info(f"Building slide {slide_json.get('id')}: '{slide_json.get('title')}'")
            # Pass the stored template slide to the slide builder
            if hasattr(self, '_template_slide_for_design'):
                self.slide_builder._template_slide_for_design = self._template_slide_for_design
            self.slide_builder.build_slide(presentation, slide_json)
        
        # 4. Post-process: Remove template slides, keep only user slides
        logger.info("Step 4: Post-processing - removing template slides...")
        self._remove_template_slides(presentation, len(slides_data))
        
        # 5. Save the final presentation
        logger.info("Step 5: Saving the final presentation file...")
        try:
            filename = self._generate_filename(json_blueprint.get("presentation_title", "Generated_Presentation"))
            output_path = os.path.join(self.output_dir, filename)
            presentation.save(output_path)
            logger.info(f"Presentation successfully saved to: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Failed to save the presentation file. Error: {e}")
            return None
