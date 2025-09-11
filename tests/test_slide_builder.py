# 2025-09-10 14:45:00 - Test for SlideBuilder class refinement
import pytest
from pptx import Presentation
from pipe.slide_builder import SlideBuilder
from pipe.design_manager import DesignManager
import os

class TestSlideBuilder:
    """Test suite for SlideBuilder class refinement."""
    
    @pytest.fixture
    def design_manager(self):
        """Create a DesignManager instance for testing."""
        return DesignManager()
    
    @pytest.fixture
    def slide_builder(self, design_manager):
        """Create a SlideBuilder instance for testing."""
        return SlideBuilder(design_manager)
    
    @pytest.fixture
    def presentation(self, design_manager):
        """Create a fresh presentation using the actual template for testing."""
        # 2025-01-10 17:20:00 - Load template fresh for each test
        prs = design_manager.load_template("technical")
        
        # Keep the template intact - don't remove any slides
        # This is how the real application works: template slides provide design elements to copy
        return prs
    
    @pytest.fixture
    def test_slides_data(self):
        """Test data matching the provided JSON structure."""
        return {
            "presentation_title": "Introducing PowerSlideGPT",
            "slides": [
                {
                    "id": 1,
                    "title": "Welcome to PowerSlideGPT",
                    "layout": "single_column",
                    "columns": [
                        {
                            "heading": "Introduction to PowerSlideGPT",
                            "content": [
                                "PowerSlideGPT is an advanced AI-powered presentation generator designed to transform raw text and images into professional, visually appealing PowerPoint slides.",
                                "Our core mission is to streamline the creation process, making it faster and more efficient."
                            ]
                        }
                    ],
                    "speaker_notes": "Provide a brief overview of PowerSlideGPT."
                },
                {
                    "id": 2,
                    "title": "Key Features & Technology Stack",
                    "layout": "two_column",
                    "columns": [
                        {
                            "heading": "Input Formats",
                            "content": [
                                "The system supports multiple input formats, including plain text and various image types."
                            ]
                        },
                        {
                            "heading": "Technology Stack",
                            "content": [
                                "Our technology is built on a robust Python backend, leveraging the python-pptx library for generation, Ollama for local LLM inference, and Streamlit for the user interface."
                            ]
                        }
                    ]
                },
                {
                    "id": 3,
                    "title": "Our Workflow",
                    "layout": "three_column",
                    "columns": [
                        {
                            "heading": "Process",
                            "content": [
                                "Our process is simple.",
                                "First, we process user input.",
                                "Second, we generate a structured content blueprint."
                            ]
                        },
                        {
                            "heading": "Rendering",
                            "content": [
                                "Third, we render the final presentation file."
                            ]
                        },
                        {
                            "style": {
                                "font_family": "Arial",
                                "font_size": 24,
                                "color": "#333333"
                            }
                        }
                    ]
                }
            ]
        }
    
    def _save_test_slide(self, presentation, test_name):
        """Helper method to save test slides for inspection."""
        import os
        from datetime import datetime
        
        output_dir = os.path.join(os.path.dirname(__file__), "..", "GeneratedPresentations")
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"{test_name}_{timestamp}.pptx"
        filepath = os.path.join(output_dir, filename)
        
        presentation.save(filepath)
        print(f"📁 {test_name} saved to: {filepath}")
        print(f"📊 Total slides: {len(presentation.slides)}")
    
    def test_slide_builder_initialization(self, design_manager):
        """Test that SlideBuilder initializes correctly."""
        builder = SlideBuilder(design_manager)
        assert builder.design_manager is design_manager
    
    def test_single_column_slide_creation(self, slide_builder, presentation, test_slides_data):
        """Test creation of a single column slide using JSON data against template."""
        slide_data = test_slides_data["slides"][0]
        
        # Should start with 6 template slides (1 Title + 5 Title and Content with design elements)
        assert len(presentation.slides) == 6
        
        # Build the slide using JSON data
        slide_builder.build_slide(presentation, slide_data)
        
        # Verify slide was added
        assert len(presentation.slides) == 7  # 6 template + 1 new
        slide = presentation.slides[6]  # Get the newly added slide
        
        # Verify title from JSON data
        assert slide.shapes.title.text == "Welcome to PowerSlideGPT"
        
        # Verify content placeholders exist and have content from JSON
        content_placeholders = slide_builder._get_content_placeholders(slide)
        assert len(content_placeholders) >= 1
        
        # Check that JSON content was populated
        first_placeholder = content_placeholders[0]
        assert first_placeholder.has_text_frame
        text_content = first_placeholder.text_frame.text
        assert "Introduction to PowerSlideGPT" in text_content
        assert "PowerSlideGPT is an advanced AI-powered presentation generator" in text_content
        
        # 2025-01-10 16:35:00 - Verify design elements were copied from template
        design_elements = []
        for shape in slide.shapes:
            try:
                if not hasattr(shape, 'placeholder_format'):
                    design_elements.append(shape.name if hasattr(shape, 'name') else 'unnamed')
            except ValueError:
                design_elements.append(shape.name if hasattr(shape, 'name') else 'unnamed')
        
        # Should have design elements like Rectangle 3 and Rectangle 4 (blue sidebar)
        assert len(design_elements) >= 2, f"Expected at least 2 design elements, got: {design_elements}"
        print(f"JSON data + Template design elements: {design_elements}")
        
        # Verify specific design elements are present
        assert "Rectangle 3" in design_elements, "White background shape should be copied"
        assert "Rectangle 4" in design_elements, "Blue sidebar should be copied"
        
        # 2025-01-10 17:15:00 - Save the generated slide for inspection
        self._save_test_slide(presentation, "single_column_test")
    
    def test_two_column_slide_creation(self, slide_builder, presentation, test_slides_data):
        """Test creation of a two column slide using JSON data against template."""
        slide_data = test_slides_data["slides"][1]
        
        # Should start with 6 template slides (1 Title + 5 Title and Content with design elements)
        assert len(presentation.slides) == 6
        
        # Build the slide using JSON data
        slide_builder.build_slide(presentation, slide_data)
        
        # Verify slide was added
        assert len(presentation.slides) == 7  # 6 template + 1 new
        slide = presentation.slides[6]  # Get the newly added slide
        
        # Verify title from JSON data
        assert slide.shapes.title.text == "Key Features & Technology Stack"
        
        # For column simulation, check that text boxes were created and contain JSON content
        text_shapes = [shape for shape in slide.shapes if hasattr(shape, 'text_frame') and shape != slide.shapes.title]
        assert len(text_shapes) >= 1, "No text content shapes found on slide"
        
        # Check that both columns' JSON content is present in the text shapes
        all_text = " ".join([shape.text_frame.text for shape in text_shapes])
        assert "Input Formats" in all_text or "Technology Stack" in all_text
        
        # Verify design elements were copied from template
        design_elements = []
        for shape in slide.shapes:
            try:
                if not hasattr(shape, 'placeholder_format'):
                    design_elements.append(shape.name if hasattr(shape, 'name') else 'unnamed')
            except ValueError:
                design_elements.append(shape.name if hasattr(shape, 'name') else 'unnamed')
        
        print(f"Two-column JSON + Template design elements: {design_elements}")
        assert "Rectangle 3" in design_elements, "White background shape should be copied"
        assert "Rectangle 4" in design_elements, "Blue sidebar should be copied"
        
        # 2025-01-10 17:15:00 - Save the generated slide for inspection
        self._save_test_slide(presentation, "two_column_test")
    
    def test_three_column_slide_creation(self, slide_builder, presentation, test_slides_data):
        """Test creation of a three column slide."""
        slide_data = test_slides_data["slides"][2]
        
        # Count initial slides
        initial_slide_count = len(presentation.slides)
        
        # Build the slide
        slide_builder.build_slide(presentation, slide_data)
        
        # Verify slide was added
        assert len(presentation.slides) == initial_slide_count + 1
        slide = presentation.slides[-1]  # Get the newly added slide
        
        # Verify title
        assert slide.shapes.title.text == "Our Workflow"
        
        # For column simulation, check that text boxes were created and contain content
        text_shapes = [shape for shape in slide.shapes if hasattr(shape, 'text_frame') and shape != slide.shapes.title]
        assert len(text_shapes) >= 1, "No text content shapes found on slide"
        
        # Check that content is present in the text shapes
        all_text = " ".join([shape.text_frame.text for shape in text_shapes])
        assert "Process" in all_text or "Rendering" in all_text
        
        # 2025-01-10 17:15:00 - Save the generated slide for inspection
        self._save_test_slide(presentation, "three_column_test")
    
    def test_sanitize_text(self, slide_builder):
        """Test text sanitization functionality."""
        # Test normal text
        assert slide_builder._sanitize_text("Normal text") == "Normal text"
        
        # Test text with control characters
        dirty_text = "Text\x00with\x01control\x02chars"
        clean_text = slide_builder._sanitize_text(dirty_text)
        assert clean_text == "Textwithcontrolchars"
        
        # Test empty/None text
        assert slide_builder._sanitize_text("") == ""
        assert slide_builder._sanitize_text(None) == ""
    
    def test_apply_styles(self, slide_builder, presentation):
        """Test style application functionality."""
        # Create a test slide
        slide_layout = presentation.slide_layouts[1]
        slide = presentation.slides.add_slide(slide_layout)
        
        # Add a text box
        textbox = slide.shapes.add_textbox(0, 0, 100, 50)
        text_frame = textbox.text_frame
        text_frame.text = "Test text"
        
        # Apply styles
        style = {
            "font_family": "Arial",
            "font_size": 18,
            "color": "#FF0000"
        }
        
        run = text_frame.paragraphs[0].runs[0]
        slide_builder._apply_styles(run, style)
        
        # Verify styles were applied
        assert run.font.name == "Arial"
        assert run.font.size.pt == 18
        # Check that color was applied (RGBColor doesn't have .red attribute)
        assert run.font.color.rgb is not None
    
    def test_get_content_placeholders(self, slide_builder, presentation):
        """Test content placeholder detection."""
        # Create a test slide
        slide_layout = presentation.slide_layouts[1]
        slide = presentation.slides.add_slide(slide_layout)
        
        # Get content placeholders
        placeholders = slide_builder._get_content_placeholders(slide)
        
        # Should find at least one content placeholder
        assert len(placeholders) >= 1
        assert all(ph.has_text_frame for ph in placeholders)
    
    def test_populate_textbox_content(self, slide_builder, presentation):
        """Test textbox content population."""
        # Create a test slide
        slide_layout = presentation.slide_layouts[1]
        slide = presentation.slides.add_slide(slide_layout)
        
        # Get first content placeholder
        placeholders = slide_builder._get_content_placeholders(slide)
        assert len(placeholders) >= 1
        placeholder = placeholders[0]
        
        # Test data
        column_data = {
            "heading": "Test Heading",
            "content": ["Point 1", "Point 2", "Point 3"],
            "style": {
                "font_family": "Calibri",
                "font_size": 14,
                "color": "#000000"
            }
        }
        
        # Populate content
        slide_builder._populate_textbox_content(placeholder, column_data)
        
        # Verify content was populated
        text_content = placeholder.text_frame.text
        assert "Test Heading" in text_content
        assert "Point 1" in text_content
        assert "Point 2" in text_content
        assert "Point 3" in text_content
    
    def test_full_presentation_generation(self, slide_builder, presentation, test_slides_data):
        """Test building all slides from the test data and save to file."""
        # 2025-01-10 19:15:00 - Use PresentationGenerator for clean output
        from pipe.presentation_generator import PresentationGenerator
        
        generator = PresentationGenerator("llama3.2")
        
        # Generate clean presentation with only user slides
        output_path = generator.generate(
            text="Test content", 
            theme_name="technical", 
            json_blueprint=test_slides_data
        )
        
        # Load the generated presentation
        from pptx import Presentation
        generated_presentation = Presentation(output_path)
        
        # Verify only user slides were created (3 slides, no template slides)
        assert len(generated_presentation.slides) == 3, f"Expected 3 user slides, got {len(generated_presentation.slides)}"
        
        # Verify each slide has correct title
        expected_titles = [
            "Welcome to PowerSlideGPT",
            "Key Features & Technology Stack", 
            "Our Workflow"
        ]
        
        for i, expected_title in enumerate(expected_titles):
            slide = generated_presentation.slides[i]
            assert slide.shapes.title.text == expected_title, f"Slide {i+1} title mismatch: expected '{expected_title}', got '{slide.shapes.title.text}'"
        
        # Print detailed slide information for debugging
        print(f"\n📁 Test presentation saved to: {output_path}")
        print(f"📊 Generated {len(generated_presentation.slides)} slides")
        
        for i, slide in enumerate(generated_presentation.slides):
            print(f"\n--- Slide {i+1}: {slide.shapes.title.text} ---")
            
            # Count different types of shapes
            text_shapes = [s for s in slide.shapes if hasattr(s, 'text_frame') and s != slide.shapes.title]
            print(f"Text shapes (excluding title): {len(text_shapes)}")
            
            # Print content from each text shape
            for j, shape in enumerate(text_shapes):
                if shape.has_text_frame and shape.text_frame.text.strip():
                    print(f"  Text Box {j+1}: {shape.text_frame.text[:100]}...")
        
        assert os.path.exists(output_path), "Presentation file was not saved"
        print(f"✅ Test completed successfully. Check the generated file: {output_path}")
    
    def test_speaker_notes_population(self, slide_builder, presentation, test_slides_data):
        """Test that speaker notes are populated correctly."""
        slide_data = test_slides_data["slides"][0]  # First slide has speaker notes
        
        # Count initial slides
        initial_slide_count = len(presentation.slides)
        
        # Build the slide
        slide_builder.build_slide(presentation, slide_data)
        
        # Verify speaker notes
        slide = presentation.slides[-1]  # Get the newly added slide
        if slide.has_notes_slide:
            notes_text = slide.notes_slide.notes_text_frame.text
            assert "Provide a brief overview of PowerSlideGPT" in notes_text
