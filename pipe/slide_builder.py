# 2025-09-10 17:20:00 - Completely rewritten SlideBuilder with clean, simple approach
from pptx import Presentation
from pptx.slide import Slide
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_PARAGRAPH_ALIGNMENT, MSO_AUTO_SIZE
from logger_config import logger
import re
from pipe.design_manager import DesignManager

class SlideBuilder:
    """Builds individual slides from JSON blueprint with clean, simple approach."""

    def __init__(self, design_manager: DesignManager):
        """Initializes the SlideBuilder with a DesignManager instance."""
        self.design_manager = design_manager
        self.theme_colors = None

    def _extract_theme_colors(self, presentation):
        """Extract theme colors from the presentation template."""
        try:
            # Get the slide master
            slide_master = presentation.slide_masters[0]
            
            # Extract theme colors
            theme_colors = {
                'primary': None,
                'secondary': None,
                'accent': None,
                'background': None,
                'text': None
            }
            
            # Try to get colors from the color scheme
            if hasattr(slide_master, 'color_scheme') and slide_master.color_scheme:
                color_scheme = slide_master.color_scheme
                if hasattr(color_scheme, 'accent1') and color_scheme.accent1:
                    theme_colors['primary'] = color_scheme.accent1.rgb
                if hasattr(color_scheme, 'accent2') and color_scheme.accent2:
                    theme_colors['secondary'] = color_scheme.accent2.rgb
                if hasattr(color_scheme, 'accent3') and color_scheme.accent3:
                    theme_colors['accent'] = color_scheme.accent3.rgb
                if hasattr(color_scheme, 'background1') and color_scheme.background1:
                    theme_colors['background'] = color_scheme.background1.rgb
                if hasattr(color_scheme, 'text1') and color_scheme.text1:
                    theme_colors['text'] = color_scheme.text1.rgb
            
            # Fallback to default blue theme if no colors found
            if not any(theme_colors.values()):
                theme_colors = {
                    'primary': RGBColor(0, 102, 204),      # Blue
                    'secondary': RGBColor(0, 51, 102),     # Dark blue
                    'accent': RGBColor(70, 130, 180),      # Steel blue
                    'background': RGBColor(255, 255, 255), # White
                    'text': RGBColor(0, 0, 0)              # Black
                }
            
            self.theme_colors = theme_colors
            logger.info(f"Extracted theme colors: {list(theme_colors.keys())}")
            return theme_colors
            
        except Exception as e:
            logger.warning(f"Failed to extract theme colors: {e}")
            # Use default blue theme
            self.theme_colors = {
                'primary': RGBColor(0, 102, 204),
                'secondary': RGBColor(0, 51, 102),
                'accent': RGBColor(70, 130, 180),
                'background': RGBColor(255, 255, 255),
                'text': RGBColor(0, 0, 0)
            }
            return self.theme_colors

    def _sanitize_text(self, text: str) -> str:
        """Sanitizes text for PowerPoint compatibility."""
        if not text:
            return ""
        # Remove or replace problematic characters (allow & for titles)
        text = re.sub(r'[^\w\s\-.,!?():;&]', '', str(text))
        return text.strip()

    def _apply_theme_styling_to_textbox(self, text_box, column_index: int, total_columns: int):
        """Apply theme colors and borders to a text box for column simulation."""
        try:
            # Apply border with theme color
            if self.theme_colors and self.theme_colors.get('primary'):
                line = text_box.line
                line.color.rgb = self.theme_colors['primary']
                line.width = Pt(2)  # 2pt border width
            
            # 2025-09-10 22:00:00 - Fix column background to be white with blue border
            fill = text_box.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor(255, 255, 255)  # White background
            
            # Apply text color
            if self.theme_colors and self.theme_colors.get('text'):
                # This will be applied when content is populated
                pass
                
        except Exception as e:
            logger.warning(f"Failed to apply theme styling to text box: {e}")

    def _apply_styles(self, run, style: dict):
        """Applies styling from JSON to a text run."""
        if not style:
            return
        
        if "font_family" in style and style["font_family"]:
            run.font.name = style["font_family"]
        
        if "font_size" in style and style["font_size"]:
            run.font.size = Pt(style["font_size"])
        
        if "color" in style and style["color"]:
            hex_color = str(style["color"]).replace("#", "")
            try:
                run.font.color.rgb = RGBColor.from_string(hex_color)
            except ValueError:
                logger.warning(f"Invalid hex color '{style['color']}'. Using default.")

    def _estimate_text_height(self, text: str, font_size: int, width: int) -> int:
        """Estimates text height based on content length and available width."""
        # Rough estimation: ~50 characters per line, ~20 points per line
        chars_per_line = max(1, width // 1000)  # Rough chars per line based on width
        lines = max(1, len(text) // chars_per_line)
        estimated_height = lines * font_size * 1.2  # 1.2 for line spacing
        return int(estimated_height)

    def _check_text_overflow(self, shape, content_text: str) -> bool:
        """Checks if text content will overflow the shape boundaries."""
        if not content_text.strip():
            return False
        
        # Get shape dimensions
        shape_height = shape.height
        shape_width = shape.width
        
        # Estimate text height (rough calculation)
        estimated_height = self._estimate_text_height(content_text, 12, shape_width)
        
        # Add buffer for margins and multiple paragraphs
        buffer = 200000  # EMU units (roughly 0.2 inches)
        return estimated_height > (shape_height - buffer)

    def _auto_fit_text(self, text_frame, max_height: int):
        """Attempts to auto-fit text by reducing font size."""
        # Get all paragraphs
        paragraphs = text_frame.paragraphs
        
        # Start with a reasonable font size and reduce if needed
        font_size = 11
        min_font_size = 8
        
        while font_size >= min_font_size:
            # Apply font size to all runs
            for p in paragraphs:
                for run in p.runs:
                    run.font.size = Pt(font_size)
            
            # Simple check: if we've reduced font size significantly, it should fit better
            if font_size <= 10:  # If we're at 10pt or below, assume it fits
                logger.info(f"Auto-fitted text with font size {font_size}pt")
                return True
            
            font_size -= 1
        
        logger.warning(f"Could not auto-fit text below {min_font_size}pt")
        return False

    def _apply_global_text_settings(self, text_frame):
        """
        Apply global text settings to ensure proper wrapping and display.
        This is applied to ALL text in slides for consistency.
        """
        try:
            # 2025-09-10 22:00:00 - Global text wrapping settings
            text_frame.word_wrap = True
            text_frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
            
            # Ensure all paragraphs have proper wrapping
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.LEFT
                
        except Exception as e:
            logger.warning(f"Failed to apply global text settings: {e}")

    def _populate_textbox_content(self, shape, column_data: dict):
        """Populates a given shape with content from a column block with overflow protection."""
        text_frame = shape.text_frame
        
        # 2025-09-10 22:00:00 - Apply global text wrapping settings
        self._apply_global_text_settings(text_frame)
        
        # Collect all content first to check for overflow
        all_content = []
        
        # Heading
        if "heading" in column_data:
            heading_text = self._sanitize_text(column_data["heading"])
            all_content.append(heading_text)
        
        # Content
        if "content" in column_data:
            for point in column_data["content"]:
                all_content.append(self._sanitize_text(point))
        
        # Check for potential overflow
        full_text = "\n".join(all_content)
        if self._check_text_overflow(shape, full_text):
            logger.warning(f"Text overflow detected in shape. Attempting auto-fit...")
            # Try to auto-fit by reducing content or font size
            if len(all_content) > 3:  # If too many content items
                # Truncate content to fit better
                all_content = all_content[:3]
                all_content.append("...")
                logger.info("Truncated content to prevent overflow")
        
        # Now populate the content
        # Heading
        if "heading" in column_data and all_content:
            p = text_frame.add_paragraph()
            run = p.add_run()
            run.text = all_content[0]
            run.font.bold = True
            # Use LLM's font size recommendation or default to 18pt
            default_heading_size = 18
            run.font.size = Pt(default_heading_size)
            # Apply theme color to heading
            if self.theme_colors and self.theme_colors.get('primary'):
                run.font.color.rgb = self.theme_colors['primary']
            self._apply_styles(run, column_data.get("style"))
        
        # Content
        if "content" in column_data:
            start_idx = 1 if "heading" in column_data else 0
            for i, point in enumerate(all_content[start_idx:], start=start_idx):
                p = text_frame.add_paragraph()
                run = p.add_run()
                run.text = point
                p.level = 1
                # Use LLM's font size recommendation or default to 14pt
                default_content_size = 14
                run.font.size = Pt(default_content_size)
                # Apply theme color to content
                if self.theme_colors and self.theme_colors.get('text'):
                    run.font.color.rgb = self.theme_colors['text']
                self._apply_styles(run, column_data.get("style"))
        
        # Only auto-fit if content is still too long after LLM's recommendations
        if self._check_text_overflow(shape, text_frame.text):
            logger.warning("Content still overflows after LLM styling. Applying auto-fit...")
            self._auto_fit_text(text_frame, shape.height)

    def _get_content_placeholders(self, slide: Slide) -> list:
        """Finds and sorts all non-title, text-accepting placeholders on a slide."""
        placeholders = []
        for shape in slide.shapes:
            try:
                if hasattr(shape, 'placeholder_format') and shape.placeholder_format.idx >= 1:
                    if hasattr(shape, 'text_frame'):
                        placeholders.append(shape)
            except ValueError:
                # This is not a placeholder (likely a design element), skip it
                continue
        return sorted(placeholders, key=lambda x: x.placeholder_format.idx)

    def _get_title_placeholder(self, slide: Slide):
        """Finds the title placeholder on a slide."""
        for shape in slide.shapes:
            try:
                if hasattr(shape, 'placeholder_format') and shape.placeholder_format.idx == 0:
                    return shape
            except ValueError:
                # This is not a placeholder (likely a design element), skip it
                continue
        return None

    def _copy_design_elements_from_template(self, presentation, new_slide):
        """
        Copy design elements (like blue sidebar) from template slides to new slide.
        """
        try:
            # Find a template slide with design elements
            template_slide = None
            for slide in presentation.slides:
                # Check if this slide has non-placeholder shapes (design elements)
                design_shapes = []
                for shape in slide.shapes:
                    try:
                        # Try to access placeholder_format - if it fails, it's not a placeholder
                        hasattr(shape, 'placeholder_format')
                        # If we get here, it's a placeholder, so skip
                    except ValueError:
                        # This is a design element (not a placeholder)
                        design_shapes.append(shape)
                
                if len(design_shapes) > 0:
                    template_slide = slide
                    logger.info(f"Found template slide with {len(design_shapes)} design elements")
                    break
            
            if not template_slide:
                logger.warning("No template slide with design elements found")
                return
            
            # Copy design elements from template slide
            design_elements_copied = 0
            for shape in template_slide.shapes:
                try:
                    # Check if this is a design element (not a placeholder)
                    hasattr(shape, 'placeholder_format')
                    # If we get here, it's a placeholder, so skip
                    continue
                except ValueError:
                    # This is a design element, copy it
                    try:
                        # Get shape properties
                        left = shape.left
                        top = shape.top
                        width = shape.width
                        height = shape.height
                        
                        # Create a similar shape on the new slide
                        if hasattr(shape, 'auto_shape_type'):
                            new_shape = new_slide.shapes.add_shape(
                                shape.auto_shape_type,
                                left, top, width, height
                            )
                        else:
                            # Fallback for other shape types
                            new_shape = new_slide.shapes.add_shape(
                                1,  # Rectangle as fallback
                                left, top, width, height
                            )
                        
                        # Copy fill properties
                        if hasattr(shape, 'fill') and shape.fill:
                            if hasattr(shape.fill, 'type') and shape.fill.type == 1:  # SOLID
                                new_shape.fill.solid()
                                try:
                                    if hasattr(shape.fill, 'fore_color') and shape.fill.fore_color.rgb:
                                        new_shape.fill.fore_color.rgb = shape.fill.fore_color.rgb
                                        # Log the color being copied for debugging
                                        color = shape.fill.fore_color.rgb
                                        logger.debug(f"Copied fill color: {color}")
                                except Exception as e:
                                    logger.debug(f"Could not copy fill color: {e}")
                        
                        # Copy line properties
                        if hasattr(shape, 'line') and shape.line:
                            try:
                                if hasattr(shape.line, 'color') and shape.line.color.rgb:
                                    new_shape.line.color.rgb = shape.line.color.rgb
                                if hasattr(shape.line, 'width'):
                                    new_shape.line.width = shape.line.width
                            except Exception as e:
                                logger.debug(f"Could not copy line properties: {e}")
                        
                        design_elements_copied += 1
                        logger.debug(f"Copied design element: {type(shape).__name__}")
                        
                    except Exception as e:
                        logger.warning(f"Failed to copy design element: {e}")
            
            logger.info(f"Copied {design_elements_copied} design elements from template")
            
        except Exception as e:
            logger.warning(f"Failed to copy design elements: {e}")

    def _get_first_template_slide_with_design_elements(self, presentation):
        """
        Find the first template slide that has design elements (like blue sidebar).
        This ensures design elements are always copied to new slides.
        """
        try:
            logger.info("Searching for first template slide with design elements")
            
            for i, slide in enumerate(presentation.slides):
                # Check if it has design elements
                has_design_elements = False
                design_count = 0
                for shape in slide.shapes:
                    try:
                        hasattr(shape, 'placeholder_format')
                    except ValueError:
                        has_design_elements = True
                        design_count += 1
                
                logger.debug(f"Slide {i+1}: {design_count} design elements found")
                
                if has_design_elements:
                    logger.info(f"Found template slide {i+1} with {design_count} design elements")
                    return slide
            
            # If no slide with design elements found, return first slide
            if len(presentation.slides) > 0:
                logger.info("No design elements found, using first slide as template")
                return presentation.slides[0]
            
            return None
        except Exception as e:
            logger.error(f"Error finding template slide with design elements: {e}")
            return None

    def _get_template_slide_for_layout(self, presentation, layout_name):
        """
        Find a template slide that matches the requested layout and has design elements.
        """
        try:
            logger.info(f"Searching for template slide with layout: '{layout_name}'")
            
            for i, slide in enumerate(presentation.slides):
                slide_layout_name = slide.slide_layout.name
                logger.debug(f"Checking slide {i+1}: layout='{slide_layout_name}'")
                
                # Check if this slide uses the requested layout
                if hasattr(slide, 'slide_layout') and slide_layout_name == layout_name:
                    # Check if it has design elements
                    has_design_elements = False
                    design_count = 0
                    for shape in slide.shapes:
                        try:
                            hasattr(shape, 'placeholder_format')
                        except ValueError:
                            has_design_elements = True
                            design_count += 1
                    
                    logger.debug(f"Slide {i+1}: {design_count} design elements found")
                    
                    if has_design_elements:
                        logger.info(f"Found template slide {i+1} with layout '{layout_name}' and {design_count} design elements")
                        return slide
            
            # If no slide with design elements found, return first slide with matching layout
            for i, slide in enumerate(presentation.slides):
                if hasattr(slide, 'slide_layout') and slide.slide_layout.name == layout_name:
                    logger.info(f"Found template slide {i+1} with layout '{layout_name}' (no design elements)")
                    return slide
            
            logger.warning(f"No template slide found for layout '{layout_name}'")
            return None
            
        except Exception as e:
            logger.warning(f"Failed to find template slide for layout '{layout_name}': {e}")
            return None

    def _clone_template_slide(self, presentation, template_slide):
        """
        Clone a template slide by directly copying the shape XML elements.
        """
        try:
            from copy import deepcopy

            # --- Step 1: Create a new slide with the same layout ---
            new_slide = presentation.slides.add_slide(template_slide.slide_layout)
            shape_tree = new_slide.shapes._spTree

            # --- Step 2: Deep copy each shape's XML element ---
            # 2025-09-11 16:20:00 - Drastic change: copy raw XML element
            for old_shape in template_slide.shapes:
                if old_shape.is_placeholder:
                    continue

                new_element = deepcopy(old_shape.element)
                shape_tree.append(new_element)

            logger.info(f"Cloned {len(template_slide.shapes) - 2} design elements via XML copy.")
            return new_slide

        except Exception as e:
            logger.error(f"Failed to clone template slide via XML copy: {e}", exc_info=True)
            # Fallback to standard slide creation
            return presentation.slides.add_slide(template_slide.slide_layout)

    def build_slide(self, presentation, slide_json: dict):
        """
        Builds a single slide with design elements preserved from template.
        """
        # Extract theme colors if not already done
        if self.theme_colors is None:
            self._extract_theme_colors(presentation)
        
        layout_request = slide_json.get("layout", "single_column")
        
        # Get the correct layout from the design manager
        layout_map = self.design_manager.get_layout_map(presentation)
        layout_name = layout_map.get(layout_request, layout_map["single_column"])
        
        # 2025-01-10 18:10:00 - Use stored template slide for design elements
        template_slide = getattr(self, '_template_slide_for_design', None)
        if not template_slide:
            template_slide = self._get_first_template_slide_with_design_elements(presentation)
        logger.info(f"Looking for template slide with design elements")
        
        if template_slide:
            # Clone the template slide to preserve design elements
            slide = self._clone_template_slide(presentation, template_slide)
        else:
            # Fallback: try to find a template slide with "Title and Content" layout
            if layout_name == "Two Content":
                logger.info("No template slide found for 'Two Content', trying 'Title and Content' fallback")
                template_slide = self._get_template_slide_for_layout(presentation, "Title and Content")
                if template_slide:
                    slide = self._clone_template_slide(presentation, template_slide)
                else:
                    # Final fallback to standard layout creation
                    slide_layout = None
                    for layout in presentation.slide_layouts:
                        if layout.name == layout_name:
                            slide_layout = layout
                            break
                    
                    if not slide_layout:
                        logger.error(f"Layout '{layout_name}' not found in template.")
                        return
                    
                    slide = presentation.slides.add_slide(slide_layout)
            else:
                # Fallback to standard layout creation
                slide_layout = None
                for layout in presentation.slide_layouts:
                    if layout.name == layout_name:
                        slide_layout = layout
                        break
                
                if not slide_layout:
                    logger.error(f"Layout '{layout_name}' not found in template.")
                    return
                
                slide = presentation.slides.add_slide(slide_layout)
        
        # Populate title
        title_shape = self._get_title_placeholder(slide)
        if title_shape:
            title_shape.text = self._sanitize_text(slide_json.get("title", "No Title"))
            # 2025-09-10 22:00:00 - Apply global text settings to title
            if hasattr(title_shape, 'text_frame'):
                self._apply_global_text_settings(title_shape.text_frame)

        # --- Content Population Logic ---
        columns_data = slide_json.get("columns", [])
        if not columns_data:
            return

        content_placeholders = self._get_content_placeholders(slide)
        num_columns_needed = len(columns_data)
        num_placeholders_found = len(content_placeholders)

        # Case 1: The template has enough distinct placeholders for each column.
        if num_placeholders_found >= num_columns_needed:
            logger.info(f"Using {num_placeholders_found} native placeholders for {num_columns_needed} columns.")
            for i, column_data in enumerate(columns_data):
                placeholder = content_placeholders[i]
                placeholder.text_frame.clear()
                # 2025-09-10 22:00:00 - Apply global text settings to placeholder
                self._apply_global_text_settings(placeholder.text_frame)
                self._populate_textbox_content(placeholder, column_data)

        # Case 2: We need multiple columns but the template only has one content box.
        # This activates the "Simple Column Simulation".
        elif num_columns_needed > 1 and num_placeholders_found == 1:
            logger.info(f"Simulating {num_columns_needed} columns on single-placeholder slide.")
            source_placeholder = content_placeholders[0]
            
            # Get dimensions for splitting the area
            total_width = source_placeholder.width
            padding = Inches(0.2)
            col_width = (total_width - (padding * (num_columns_needed - 1))) / num_columns_needed
            left = source_placeholder.left
            top = source_placeholder.top
            height = source_placeholder.height

            # Create new text boxes for each column with theme styling
            for i, column_data in enumerate(columns_data):
                col_left = left + (i * (col_width + padding))
                text_box = slide.shapes.add_textbox(col_left, top, col_width, height)
                
                # Apply theme colors and borders
                self._apply_theme_styling_to_textbox(text_box, i, num_columns_needed)
                
                # 2025-09-10 22:00:00 - Apply global text settings to text box
                if hasattr(text_box, 'text_frame'):
                    self._apply_global_text_settings(text_box.text_frame)
                
                # Populate the content
                self._populate_textbox_content(text_box, column_data)

            # Hide the original placeholder
            sp_element = source_placeholder.element
            sp_element.getparent().remove(sp_element)
        
        # Case 3: Fallback - append extra content to available placeholders
        else:
            logger.warning(f"Layout mismatch: need {num_columns_needed}, found {num_placeholders_found}. Using fallback.")
            for i, column_data in enumerate(columns_data):
                if i < num_placeholders_found:
                    placeholder = content_placeholders[i]
                    placeholder.text_frame.clear()
                    self._populate_textbox_content(placeholder, column_data)
                else:
                    # Append extra columns to the last placeholder
                    last_placeholder = content_placeholders[-1]
                    self._populate_textbox_content(last_placeholder, column_data)

        # --- Populate Speaker Notes ---
        speaker_notes = slide_json.get("speaker_notes")
        if speaker_notes and slide.has_notes_slide:
            notes_slide = slide.notes_slide
            notes_text_frame = notes_slide.notes_text_frame
            notes_text_frame.text = self._sanitize_text(speaker_notes)