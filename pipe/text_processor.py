# 2025-09-10 10:05:00
import streamlit as st
from logger_config import logger
from LLMInterface.ollama_connector import call_text_model

class TextProcessor:
    """
    Handles all text-related processing tasks:
    - Taking collated raw text from the ImageProcessor.
    - Calling the text LLM to refine it into a final summary.
    """
    def __init__(self, text_model_name, is_reasoning_model):
        self.text_model = text_model_name
        self.is_reasoning = is_reasoning_model

    def process(self, collated_ocr, collated_descriptions):
        """
        Makes a single call to the text model to refine the combined context.
        """
        with st.spinner("Refining the combined content from all images..."):
            final_refined_content = call_text_model(
                collated_ocr,
                collated_descriptions,
                self.text_model,
                self.is_reasoning
            )
        return final_refined_content
