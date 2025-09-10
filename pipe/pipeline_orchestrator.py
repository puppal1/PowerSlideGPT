# 2025-09-10 10:45:00
from logger_config import logger
from .image_processor import ImageProcessor
from .text_processor import TextProcessor

class PipelineOrchestrator:
    """
    Acts as the high-level orchestrator for the content generation pipeline.
    It arbitrates between the different input combinations (text, image, or both)
    and calls the appropriate processor classes.
    """
    def __init__(self, vision_model, text_model, is_reasoning):
        self.image_processor = ImageProcessor(vision_model)
        self.text_processor = TextProcessor(text_model, is_reasoning)

    def process(self, uploaded_files=None, free_text=None):
        """
        Main orchestration method. Determines the correct workflow based on the inputs.
        Returns the raw OCR, raw descriptions, and final refined content.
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
            combined_ocr = f"USER-PROVIDED TEXT:\\n{free_text}\\n\\n--- (New Image) ---\\n{ocr_text}" if ocr_text else free_text
        else:
            combined_ocr = ocr_text

        # If there's no content at all, we can't proceed.
        if not combined_ocr and not descriptions:
            logger.warning("Orchestrator: No content to process.")
            return "", "", ""

        # Call the text processor with the final combined content
        refined_content = self.text_processor.process(combined_ocr, descriptions)

        return ocr_text, descriptions, refined_content
