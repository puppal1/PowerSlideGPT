# 2025-09-10 10:00:00
import os
import streamlit as st
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from logger_config import logger
from LLMInterface.ollama_connector import call_vision_model

class ImageProcessor:
    """
    Handles all image-related processing tasks:
    - Saving uploaded files.
    - Running vision model analysis in parallel.
    - Collating the raw OCR and description results.
    """
    def __init__(self, vision_model_name):
        self.vision_model = vision_model_name
        self.upload_dir = "uploads"
        if not os.path.exists(self.upload_dir):
            os.makedirs(self.upload_dir)

    def _save_uploaded_file(self, uploaded_file):
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        file_path = os.path.join(self.upload_dir, f"{timestamp}-{uploaded_file.name}")
        try:
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            logger.info(f"Successfully saved uploaded file to: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save uploaded file {uploaded_file.name}: {e}")
            return None

    def process(self, uploaded_files):
        """
        Analyzes all uploaded images in parallel and returns the collated raw text.
        """
        vision_results = {}

        with ThreadPoolExecutor(max_workers=5) as executor:
            future_to_index = {}
            for i, file in enumerate(uploaded_files):
                saved_path = self._save_uploaded_file(file)
                if saved_path:
                    future = executor.submit(
                        call_vision_model,
                        os.path.abspath(saved_path),
                        self.vision_model
                    )
                    future_to_index[future] = i
            
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                file_name = uploaded_files[index].name
                try:
                    with st.spinner(f"Analyzing {file_name}..."):
                        ocr_text, description = future.result()
                        vision_results[index] = (ocr_text, description)
                    logger.info(f"Successfully analyzed {file_name}.")
                except Exception as e:
                    logger.error(f"Vision analysis failed for {file_name}: {e}", exc_info=True)
                    st.error(f"An error occurred while analyzing {file_name}: {e}")
                    vision_results[index] = ("Vision analysis failed.", f"Error: {e}")

        # Collate results in the correct order
        all_ocr_text = [vision_results[i][0] for i in sorted(vision_results.keys())]
        all_descriptions = [vision_results[i][1] for i in sorted(vision_results.keys())]
        
        collated_ocr = "\\n--- (New Image) ---\\n".join(all_ocr_text)
        collated_descriptions = "\\n--- (New Image) ---\\n".join(all_descriptions)

        return collated_ocr, collated_descriptions
