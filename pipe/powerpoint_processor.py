# 2025-09-10 11:30:00 - Added fallback XML generation and better error handling
import os
import requests
import json
import xml.etree.ElementTree as ET
from logger_config import logger
from prompts.generation_prompts import make_content_structure_prompt, make_visual_layout_prompt, make_xml_correction_prompt

class PowerPointProcessor:
    """
    Acts as the "content strategist" for the presentation.
    - Takes the final, user-approved content.
    - Uses a two-stage LLM process to structure content and select layouts.
    - Returns a definitive XML structure for the presentation.
    """
    def __init__(self, text_model_name, is_reasoning_model):
        self.text_model = text_model_name
        self.is_reasoning = is_reasoning_model
        
        # Direct API call setup
        self.HOST = "localhost:11434"
        self.URL = f"http://{self.HOST}/api/generate"
        
        # Setup paths for layout detection
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.DESIGNS_DIR = os.path.join(self.BASE_DIR, "..", "Designs")

    def _get_available_layouts(self):
        """Helper method to find available SmartArt layout files."""
        layouts = ["SimpleText"]  # Always include SimpleText as fallback
        if os.path.exists(self.DESIGNS_DIR):
            for f in os.listdir(self.DESIGNS_DIR):
                if f.endswith("Layout.pptx"):
                    layout_name = os.path.splitext(f)[0]
                    layouts.append(layout_name)
                    logger.info(f"Found SmartArt layout: {layout_name}")
        
        # If no custom layouts found, add some default options
        if len(layouts) == 1:  # Only SimpleText
            layouts.extend(["ProcessLayout", "CycleLayout", "HierarchyLayout"])
            logger.warning("No custom layouts found. Using default SmartArt options.")
        
        logger.info(f"Available layouts: {layouts}")
        return layouts

    def _make_api_call(self, llm_prompt):
        """Private method for making direct API calls for generation."""
        request = {"model": self.text_model, "prompt": llm_prompt, "stream": False, "format": "json"}
        try:
            response = requests.post(self.URL, json=request)
            response.raise_for_status()
            # The API response is a string of a JSON object, so we parse it twice.
            response_text = response.json()['response']
            logger.debug(f"Raw LLM response: {response_text}")
            
            # Try to parse as JSON first
            try:
                parsed_response = json.loads(response_text)
                xml_output = parsed_response.get("xml_output", "")
                if not xml_output:
                    logger.warning("LLM returned empty xml_output, using raw response")
                    xml_output = response_text
                return xml_output
            except json.JSONDecodeError:
                # If not JSON, use raw response
                logger.warning("LLM response is not valid JSON, using raw response")
                return response_text
                
        except (requests.exceptions.RequestException, json.JSONDecodeError) as e:
            logger.error(f"Generation API call failed: {e}")
            raise

    def _generate_fallback_xml(self, content, slides, available_layouts):
        """
        Generates a simple fallback XML when LLM fails to generate valid XML.
        """
        logger.info("Generating fallback XML structure")
        
        # Split content into chunks for slides
        words = content.split()
        words_per_slide = max(10, len(words) // slides)
        
        xml_parts = ["<slides>"]
        
        for i in range(slides):
            start_idx = i * words_per_slide
            end_idx = min((i + 1) * words_per_slide, len(words))
            slide_content = " ".join(words[start_idx:end_idx])
            
            # Choose a simple layout
            layout = "SimpleText" if i % 2 == 0 else available_layouts[1] if len(available_layouts) > 1 else "SimpleText"
            
            xml_parts.append(f"""<slide>
    <type>{layout}</type>
    <title>Slide {i + 1}</title>
    <content>
        <point>{slide_content}</point>
    </content>
</slide>""")
        
        xml_parts.append("</slides>")
        return "\n".join(xml_parts)

    def _validate_and_correct_layouts(self, xml_content, available_layouts):
        """
        Post-processes the XML to ensure all layout names are valid.
        Replaces any hallucinated layout names with valid ones.
        """
        try:
            root = ET.fromstring(f"<root>{xml_content}</root>")
            corrected = False
            
            for slide_elem in root.findall('slides/slide'):
                type_elem = slide_elem.find('type')
                if type_elem is not None:
                    current_layout = type_elem.text.strip()
                    if current_layout not in available_layouts:
                        # Replace with a contextually appropriate valid layout
                        if 'financial' in current_layout.lower() or 'expense' in current_layout.lower():
                            replacement = 'GridLayout'  # Good for structured financial data
                        elif 'process' in current_layout.lower() or 'step' in current_layout.lower():
                            replacement = 'ProcessLayout'
                        elif 'hierarchy' in current_layout.lower() or 'organization' in current_layout.lower():
                            replacement = 'HierarchyLayout'
                        elif 'cycle' in current_layout.lower() or 'loop' in current_layout.lower():
                            replacement = 'CycleLayout'
                        elif 'timeline' in current_layout.lower() or 'chronological' in current_layout.lower():
                            replacement = 'TimelineLayout'
                        else:
                            replacement = 'SimpleText'  # Safe fallback
                        
                        logger.warning(f"Replacing hallucinated layout '{current_layout}' with '{replacement}'")
                        type_elem.text = replacement
                        corrected = True
            
            if corrected:
                # Reconstruct the XML without the root wrapper
                slides_elem = root.find('slides')
                if slides_elem is not None:
                    return ET.tostring(slides_elem, encoding='unicode')
            
            return xml_content
            
        except ET.ParseError as e:
            logger.error(f"Failed to parse XML for layout validation: {e}")
            return xml_content

    def process(self, final_content, slides):
        """
        Performs the two-stage LLM calls to get the final XML.
        Includes a self-healing loop to correct malformed XML and validate layouts.
        Returns the XML string.
        """
        # Get available layouts automatically
        available_layouts = self._get_available_layouts()
        
        logger.info("Starting Stage 1: Content Structuring.")
        content_prompt = make_content_structure_prompt(final_content, slides, self.is_reasoning)
        structured_text_response = self._make_api_call(content_prompt)
        logger.info(f"Stage 1 response: {structured_text_response[:200]}...")
        
        logger.info("Stage 1 complete. Starting Stage 2: Visual Layout Selection.")
        visual_prompt = make_visual_layout_prompt(structured_text_response, available_layouts, self.is_reasoning)
        final_xml_response = self._make_api_call(visual_prompt)
        logger.info(f"Stage 2 response: {final_xml_response[:200]}...")
        
        # Check if XML is empty or invalid
        if not final_xml_response or final_xml_response.strip() in ['{}', 'null', '']:
            logger.error("LLM returned empty or invalid XML. Generating fallback XML.")
            final_xml_response = self._generate_fallback_xml(final_content, slides, available_layouts)
        
        # --- Self-Healing XML Loop ---
        for i in range(3): # Allow up to 3 attempts
            try:
                # Attempt to parse the XML to check for well-formedness
                ET.fromstring(f"<root>{final_xml_response}</root>")
                logger.info("XML validation successful.")
                
                # Validate and correct layout names
                final_xml_response = self._validate_and_correct_layouts(final_xml_response, available_layouts)
                
                logger.info("Stage 2 complete. Final XML is ready.")
                return final_xml_response
            except ET.ParseError as e:
                logger.warning(f"Attempt {i+1} failed: Generated XML is not well-formed. Error: {e}")
                logger.debug(f"Malformed XML:\n{final_xml_response}")
                
                if i < 2: # Don't try to correct on the last attempt
                    logger.info("Attempting to self-correct the XML...")
                    correction_prompt = make_xml_correction_prompt(final_xml_response, str(e))
                    final_xml_response = self._make_api_call(correction_prompt)
                else:
                    logger.error("XML self-correction failed after 3 attempts. Using fallback XML.")
                    final_xml_response = self._generate_fallback_xml(final_content, slides, available_layouts)
                    break
        
        return final_xml_response
