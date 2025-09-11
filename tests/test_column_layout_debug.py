# 2025-09-10 17:05:00 - Debug test for perfected column simulation
import pytest
from pptx import Presentation
from pipe.slide_builder import SlideBuilder
from pipe.design_manager import DesignManager
import os
from datetime import datetime
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches


class TestColumnLayoutDebug:
    """Debug test for perfected column simulation with style transfer."""
    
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
        """Create a presentation with Design-2 template."""
        return design_manager.load_template("2")
    
    def test_column_simulation_with_style_transfer(self, slide_builder, presentation):
        """
        Debug test to verify column simulation and correct style transfer.
        """
        
        # Test data with clear column separation and styling
        test_slide_data = {
            "id": 1,
            "title": "Column Layout Test - Improved Styling",
            "layout": "three_column",
            "columns": [
                {
                    "heading": "LEFT COLUMN",
                    "content": [
                        "This is the left column content.",
                        "It should appear on the left side of the slide.",
                        "Each bullet point should be clearly visible."
                    ],
                    "style": {
                        "font_family": "Arial",
                        "font_size": 14,
                        "color": "#2E86AB"
                    }
                },
                {
                    "heading": "MIDDLE COLUMN", 
                    "content": [
                        "This is the middle column content.",
                        "It should appear in the center of the slide.",
                        "This demonstrates proper column separation."
                    ],
                    "style": {
                        "font_family": "Calibri",
                        "font_size": 14,
                        "color": "#A23B72"
                    }
                },
                {
                    "heading": "RIGHT COLUMN",
                    "content": [
                        "This is the right column content.",
                        "It should appear on the right side of the slide.",
                        "All three columns should be side by side."
                    ],
                    "style": {
                        "font_family": "Verdana",
                        "font_size": 14,
                        "color": "#F18F01"
                    }
                }
            ]
        }
        
        print("\n🔍 Building slide with 3 simulated columns...")
        slide_builder.build_slide(presentation, test_slide_data)
        
        # Save the presentation
        output_dir = os.path.join(os.path.dirname(__file__), "..", "GeneratedPresentations")
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"Column_Layout_Debug_{timestamp}.pptx"
        filepath = os.path.join(output_dir, filename)
        
        presentation.save(filepath)
        print(f"\n📁 Debug presentation saved to: {filepath}")
        
        # --- Analysis ---
        slide = presentation.slides[0]
        print(f"\n📊 Slide Analysis:")
        print(f"  - Title: {slide.shapes.title.text}")
        print(f"  - Layout Used: '{slide.slide_layout.name}'")

        # Find the original placeholder from the layout to compare styles
        original_placeholder = None
        for shape in slide.slide_layout.placeholders:
            if shape.placeholder_format.idx >= 1:
                original_placeholder = shape
                break
        
        assert original_placeholder is not None, "Could not find a content placeholder on the master slide to compare styles."
        master_font = original_placeholder.text_frame.paragraphs[0].font

        # Find the new text boxes created by the simulation
        text_boxes = [s for s in slide.shapes if s.has_text_frame and not s.is_placeholder]
        print(f"  - Text Boxes Created: {len(text_boxes)}")

        # --- Assertions ---
        assert len(text_boxes) == 3, "Column simulation should have created 3 text boxes."

        # Verify style transfer and content for each new text box
        for i, shape in enumerate(text_boxes):
            print(f"\n--- Verifying Text Box {i+1} ---")
            new_font = shape.text_frame.paragraphs[0].font
            
            # 1. Verify that master styles were copied
            print(f"  - Master Font: {master_font.name}, {master_font.size}")
            print(f"  - New Box Font: {new_font.name}, {new_font.size}")
            assert new_font.name == master_font.name, "Font name should be inherited from master."
            assert new_font.size == master_font.size, "Font size should be inherited from master."

            # 2. Verify content is correct
            column_data = test_slide_data["columns"][i]
            full_text = shape.text_frame.text
            heading = column_data["heading"]
            content = column_data["content"][0] # Check first line of content
            assert heading in full_text
            assert content in full_text
            print(f"  - Content verified.")

        print(f"\n✅ Style transfer and column simulation test completed successfully!")
        print(f"Check the generated file: {filepath}")
        return filepath
