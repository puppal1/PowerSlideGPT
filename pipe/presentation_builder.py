# 2025-09-10 11:30:00 - Fixed slide formatting issues and permission errors
import os
import re
import xml.etree.ElementTree as ET
import html
from pptx import Presentation
from logger_config import logger

class PresentationBuilder:
    """
    Acts as the "presentation builder".
    - Takes a definitive XML structure.
    - Uses python-pptx to build and save the final .pptx file.
    """
    def __init__(self, theme):
        self.theme = theme
        self.BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        self.DESIGNS_DIR = os.path.join(self.BASE_DIR, "..", "Designs")
        self.GENERATED_DIR = os.path.join(self.BASE_DIR, "..", "GeneratedPresentations")
        os.makedirs(self.GENERATED_DIR, exist_ok=True)

    def _sanitize_text(self, text):
        """
        Sanitizes text by decoding HTML entities and cleaning up formatting.
        """
        if not text:
            return ""
        
        # Decode HTML entities like &amp; &lt; &gt; etc.
        text = html.unescape(text)
        
        # Clean up extra whitespace and normalize line breaks
        text = re.sub(r'\s+', ' ', text.strip())
        
        return text

    def _extract_content_points(self, content_elem):
        """
        Extracts all content points from a content element, handling both
        regular points and sublists.
        """
        points = []
        
        # Get regular points
        for point_elem in content_elem.findall('point'):
            if point_elem.text:
                points.append(self._sanitize_text(point_elem.text))
        
        # Get sublist points (indented)
        for sublist_elem in content_elem.findall('sublist'):
            for point_elem in sublist_elem.findall('point'):
                if point_elem.text:
                    # Add indentation for sublist items
                    points.append(f"  • {self._sanitize_text(point_elem.text)}")
        
        return points

    def build(self, final_ppt_xml, topic):
        """
        Parses the XML and generates the final .pptx file.
        """
        logger.info(f"Building presentation for topic: '{topic}'")
        safe_topic = re.sub(r'[^\w\s.-]', '', topic).strip().replace(' ', '_')

        try:
            design_path = os.path.join(self.DESIGNS_DIR, f"Design-{self.theme}.pptx")
            prs = Presentation(design_path)

            # The LLM returns a complete <slides> block. We wrap it in a root for parsing.
            xml_to_parse = f"<root>{final_ppt_xml}</root>"
            root = ET.fromstring(xml_to_parse)

            # FIX: The <slide> elements are nested inside the <slides> tag.
            # The findall query must reflect this structure.
            for slide_elem in root.findall('slides/slide'):
                slide_type_elem = slide_elem.find('type')
                slide_title_elem = slide_elem.find('title')
                content_elem = slide_elem.find('content')

                # Defensive coding: ensure elements exist before accessing .text
                slide_type = self._sanitize_text(slide_type_elem.text) if slide_type_elem is not None else 'SimpleText'
                slide_title = self._sanitize_text(slide_title_elem.text) if slide_title_elem is not None else 'Untitled Slide'
                
                # Extract content points using the new method
                content_points = []
                if content_elem is not None:
                    content_points = self._extract_content_points(content_elem)

                slide_layout = None
                try:
                    # Attempt to find the custom layout by name in the slide master
                    if slide_type != 'SimpleText':
                        slide_layout = prs.slide_layouts.get_by_name(slide_type)
                        logger.info(f"Found custom layout: '{slide_type}'")
                except KeyError:
                    logger.warning(f"Custom layout '{slide_type}' not found in the template. Using fallback.")
                
                # If no custom layout is found, use the default 'Title and Content'
                if slide_layout is None:
                    slide_layout = prs.slide_layouts[1] 

                slide = prs.slides.add_slide(slide_layout)
                
                # Populate title and body/SmartArt placeholders
                if slide.shapes.title:
                    slide.shapes.title.text = slide_title
                
                # Find the main content placeholder (could be body text or SmartArt)
                body_shape = None
                for shape in slide.placeholders:
                    if shape.placeholder_format.idx == 1: # 1 is typically the main content placeholder
                        body_shape = shape
                        break
                
                if body_shape and content_points:
                    # Check if it's a text frame (regular content)
                    if hasattr(body_shape, 'has_text_frame') and body_shape.has_text_frame:
                        tf = body_shape.text_frame
                        # Use proper newlines instead of \\n
                        tf.text = "\n".join(f"• {p}" for p in content_points)
                    
                    # Check if it's a SmartArt graphic
                    elif hasattr(body_shape, 'smart_art'):
                        logger.info(f"Populating SmartArt on slide titled '{slide_title}'")
                        smart_art = body_shape.smart_art
                        # This logic assumes a simple, linear SmartArt graphic (like a process or list)
                        # It will populate the top-level nodes.
                        for i, point in enumerate(content_points):
                            if i < len(smart_art.nodes):
                                smart_art.nodes[i].text = point
                            else:
                                # If there are more points than nodes, add new nodes
                                new_node = smart_art.nodes.add_node(smart_art.nodes[0].lvl)
                                new_node.text = point
                    else:
                        # Fallback: treat as text frame
                        if hasattr(body_shape, 'text_frame'):
                            tf = body_shape.text_frame
                            tf.text = "\n".join(f"• {p}" for p in content_points)
            
            # Generate unique filename to avoid permission errors
            import time
            timestamp = time.strftime("%Y%m%d-%H%M%S")
            output_filename = f'{safe_topic}_{timestamp}.pptx'
            output_path = os.path.join(self.GENERATED_DIR, output_filename)
            prs.save(output_path)
            logger.info(f"Successfully saved presentation to {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Failed to build presentation file: {e}", exc_info=True)
            raise
