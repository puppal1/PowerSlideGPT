# 2025-09-10 13:00:00 - Updated to include the final presentation generation step
from logger_config import logger
from .image_processor import ImageProcessor
from .text_processor import TextProcessor
from .presentation_generator import PresentationGenerator

class PipelineOrchestrator:
    """
    Acts as the high-level orchestrator for the entire pipeline, from
    content processing to final presentation generation.
    """
    def __init__(self, vision_model: str, text_model: str, is_reasoning: bool):
        self.image_processor = ImageProcessor(vision_model)
        self.text_processor = TextProcessor(text_model, is_reasoning)
        self.presentation_generator = PresentationGenerator(text_model)

    def process_content(self, uploaded_files=None, free_text=None) -> tuple[str, str, str]:
        """
        Orchestrates the initial content processing stages (image and text).

        Returns:
            A tuple of (raw_ocr, raw_descriptions, final_refined_content).
        """
        ocr_text = ""
        descriptions = ""

        # Scenario 1: Images are provided (either alone or with text)
        if uploaded_files:
            logger.info(f"Orchestrator: Processing {len(uploaded_files)} image(s).")
            ocr_text, descriptions = self.image_processor.process(uploaded_files)

        # Combine image text with free text if both are provided
        if free_text:
            logger.info("Orchestrator: Processing free-text input.")
            # We prepend the user's text to give it priority and context.
            combined_ocr = f"USER-PROVIDED TEXT:\n{free_text}\n\n--- (Image Content) ---\n{ocr_text}" if ocr_text else free_text
        else:
            combined_ocr = ocr_text

        # If there's no content at all, we can't proceed.
        if not combined_ocr and not descriptions:
            logger.warning("Orchestrator: No content to process.")
            return "", "", ""

        # Call the text processor with the final combined content
        logger.info("Orchestrator: Refining content with TextProcessor...")
        refined_content = self.text_processor.process(combined_ocr, descriptions)

        return ocr_text, descriptions, refined_content
    
    def generate_presentation(self, content: str, theme: str, min_slides: int, max_slides: int) -> str:
        """
        Orchestrates the final presentation generation.

        Args:
            content: The refined text content for the presentation.
            theme: The design theme name (e.g., "1").
            min_slides: The minimum number of slides to generate.
            max_slides: The maximum number of slides to generate.

        Returns:
            The file path of the generated .pptx file, or None on failure.
        """
        logger.info("Orchestrator: Starting final presentation generation...")
        if not content:
            logger.error("Cannot generate presentation: No content provided.")
            return None
        
        return self.presentation_generator.generate(content, theme, min_slides, max_slides)
