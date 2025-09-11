# 2025-09-10 13:30:00 - Content processor for layout-driven JSON generation
import os
import json
import ollama
from logger_config import logger
from prompts.generation_prompts import create_json_blueprint_prompt
import re

class ContentProcessor:
    """
    Converts raw text into a structured JSON blueprint for a presentation.

    - Constructs a detailed prompt explaining the desired JSON schema.
    - Makes an API call to an LLM to get the structured content.
    - Validates the LLM's JSON output against the schema.
    - Provides a safe fallback if the LLM fails or returns invalid data.
    """

    def __init__(self, model_name: str):
        self.model_name = model_name
        # The ollama client will use environment variables like OLLAMA_HOST automatically
        self.client = ollama.Client()

    def _make_api_call(self, prompt: str) -> dict:
        """Makes the API call to the LLM using the official ollama client."""
        try:
            response = self.client.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': prompt}],
                format='json' # This tells Ollama to expect and return valid JSON
            )
            
            raw_content = response['message']['content']
            
            # Find the JSON block within the response
            # Models can sometimes add extra text or markdown
            json_match = re.search(r'```json\n({.*?})\n```', raw_content, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # If no markdown block, assume the whole content is the JSON string
                json_str = raw_content

            # The ollama library with format='json' should already return a dict,
            # but we parse from the extracted string for robustness.
            return json.loads(json_str)

        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON from LLM response. Content: '{raw_content}'. Error: {e}")
            return None
        except Exception as e:
            logger.error(f"Ollama API call failed: {e}")
            return None # Return None to indicate failure

    def _validate_and_repair_json(self, data: dict) -> dict:
        """
        Performs validation on the JSON structure and repairs common LLM errors.

        Returns the repaired data, or None if the structure is irreparable.
        """
        if not isinstance(data, dict) or "slides" not in data or not isinstance(data["slides"], list):
            logger.error("JSON is missing 'slides' list. Cannot repair.")
            return None

        repaired_slides = []
        for i, slide in enumerate(data["slides"]):
            if not all(k in slide for k in ["title", "layout", "columns"]):
                logger.warning(f"Slide {i+1} is missing required keys. Skipping.")
                continue

            layout = slide.get("layout")
            columns = slide.get("columns", [])
            
            expected_cols = {"single_column": 1, "two_column": 2, "three_column": 3}
            if layout not in expected_cols:
                logger.warning(f"Slide {i+1} has invalid layout '{layout}'. Defaulting to single_column.")
                layout = "single_column"
                slide["layout"] = layout

            # --- The Repair Logic ---
            if len(columns) > expected_cols[layout]:
                logger.warning(f"Repairing slide {i+1}: Layout '{layout}' requires {expected_cols[layout]} column(s) but found {len(columns)}. Merging extra columns.")
                
                primary_column = columns[0]
                extra_columns = columns[1:]

                for extra_col in extra_columns:
                    if extra_col.get("heading"):
                        primary_column.setdefault("content", []).insert(0, f"--- {extra_col['heading']} ---")
                    primary_column.setdefault("content", []).extend(extra_col.get("content", []))
                
                slide["columns"] = [primary_column]
                # After merging, the layout must be single_column.
                slide["layout"] = "single_column"

            repaired_slides.append(slide)
        
        data["slides"] = repaired_slides
        return data

    def process(self, text: str, min_slides: int = 3, max_slides: int = 8) -> dict:
        """
        Processes raw text to generate a structured JSON presentation blueprint.

        Args:
            text: The raw user text to be converted.
            min_slides: The minimum number of slides to generate.
            max_slides: The maximum number of slides to generate.

        Returns:
            A dictionary containing the structured presentation data, or None on failure.
        """
        prompt = create_json_blueprint_prompt(text, min_slides, max_slides)
        llm_response = self._make_api_call(prompt)

        if not llm_response:
            logger.error("Failed to get a response from the LLM.")
            return None
            
        repaired_json = self._validate_and_repair_json(llm_response)

        if repaired_json:
            slide_count = len(repaired_json.get('slides', []))
            logger.info(f"Successfully processed and repaired JSON blueprint with {slide_count} slides.")
            return repaired_json
        else:
            logger.error("Failed to generate and validate the JSON blueprint from the LLM.")
            return None
