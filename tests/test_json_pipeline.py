# 2025-09-10 13:30:00 - End-to-end test for the new JSON-based generation pipeline
import os
import sys
from pptx import Presentation
import pytest

# Add the project root to the Python path to allow importing from 'pipe'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipe.presentation_generator import PresentationGenerator
from pipe.content_processor import ContentProcessor

# --- Test Setup ---
# This mock text will be used for the functional test.
MOCK_TEXT = """
Introduction to PowerSlideGPT.
PowerSlideGPT is an advanced AI-powered presentation generator designed to transform raw text and images into professional, visually appealing PowerPoint slides. 
Our core mission is to streamline the creation process, making it faster and more efficient.

Key Features & Technology Stack.
The system supports multiple input formats, including plain text and various image types. It excels at complex content structuring, automatically detecting the best layouts and ensuring consistent theming.
Our technology is built on a robust Python backend, leveraging the python-pptx library for generation, Ollama for local LLM inference, and Streamlit for the user interface.

Our Workflow.
Our process is simple. First, we process user input. Second, we generate a structured content blueprint. Third, we render the final presentation file.
"""

# This marker allows us to run this specific test only when a live LLM is available.
# To run this test, use the command: pytest --run-live
@pytest.mark.live
def test_presentation_generator_with_mock_text_and_theme():
    """
    Functional test for the PresentationGenerator.generate() method.
    
    This test uses a predefined block of mock text and specifies the 'Design-1'
    theme to verify the end-to-end generation process. It requires a live
    Ollama instance with a model like 'mistral:7b' available.
    """
    print("🚀 Starting functional test for PresentationGenerator.generate()...")

    # --- 1. Arrange: Set up test parameters ---
    model_name = "mistral:7b" # Using the specified model for this test
    theme_name = "2"  # This corresponds to the "Design-2.pptx" template
    min_slides = 2
    max_slides = 4
    
    # --- Diagnostic Step: Inspect the LLM's JSON output ---
    # This is kept intentionally for debugging and prompt refinement.
    print("\n🕵️  Inspecting the raw JSON blueprint from the LLM...")
    import json
    content_processor = ContentProcessor(model_name=model_name)
    json_blueprint = content_processor.process(MOCK_TEXT, min_slides, max_slides)
    print("------------------------- LLM JSON BLUEPRINT START -------------------------")
    print(json.dumps(json_blueprint, indent=2))
    print("-------------------------- LLM JSON BLUEPRINT END --------------------------\n")
    assert json_blueprint is not None, "ContentProcessor failed to produce a blueprint."
    # --- End Diagnostic Step ---

    generator = PresentationGenerator(model_name=model_name)

    print(f"   - Model: '{model_name}'")
    print(f"   - Theme: '{theme_name}' (maps to Design-1.pptx)")
    print(f"   - Text Length: {len(MOCK_TEXT)} chars")
    print(f"   - Slide Range: {min_slides}-{max_slides}")

    # --- 2. Act: Call the method under test ---
    print("\n🔬 Calling generator.generate() with the pre-fetched blueprint...")
    # We pass the blueprint we captured in the diagnostic step to ensure
    # what we see is what gets rendered, and to avoid a second LLM call.
    output_path = generator.generate(
        text=MOCK_TEXT, # This text is now only used for the filename.
        theme_name=theme_name,
        min_slides=min_slides,
        max_slides=max_slides,
        json_blueprint=json_blueprint
    )
    print(f"   - Method returned path: {output_path}")

    # --- 3. Assert: Validate the results ---
    print("\n🔍 Asserting test conditions...")
    
    assert output_path is not None, "Generation failed, method returned None."
    assert os.path.exists(output_path), "The presentation file was not created."
    print(f"   ✅ File exists: {output_path}")

    try:
        prs = Presentation(output_path)
        slide_count = len(prs.slides)
        assert slide_count >= min_slides, f"Expected at least {min_slides} slides, but got {slide_count}."
        print(f"   ✅ File is a valid presentation with {slide_count} slides.")
        
        # Verify that at least 80% of slides have a title
        titles_found = sum(1 for slide in prs.slides if slide.shapes.title and slide.shapes.title.has_text_frame and slide.shapes.title.text)
        assert (titles_found / slide_count) >= 0.8, f"Only {titles_found}/{slide_count} slides have titles."
        print(f"   ✅ Found titles on {titles_found} slides.")

    except Exception as e:
        pytest.fail(f"The generated file is invalid or corrupt. Error: {e}")

    print("\n🎉 Functional Test PASSED.")

# --- Unit Test for Validation Logic (No LLM required) ---
def test_content_processor_validation_failure():
    """
    Unit test for the ContentProcessor's validation logic to ensure it
    correctly identifies malformed JSON blueprints.
    """
    print("\n🚀 Testing ContentProcessor's JSON validation...")
    processor = ContentProcessor(model_name="dummy_model")

    # Test case 1: Too many columns for layout (should be repaired)
    invalid_json_too_many_columns = {
        "presentation_title": "Test",
        "slides": [{"id": 1, "title": "Mismatch", "layout": "two_column", "columns": [{}, {}, {}] }]
    }
    # The method repairs the JSON, so it should return the repaired version, not False
    repaired_json = processor._validate_and_repair_json(invalid_json_too_many_columns)
    assert repaired_json is not None, "Should return repaired JSON"
    assert repaired_json["slides"][0]["layout"] == "single_column", "Should have been repaired to single_column"
    assert len(repaired_json["slides"][0]["columns"]) == 1, "Should have merged columns into one"
    print("   ✅ Correctly identified layout/column mismatch.")

    # Test case 2: A slide object is missing required keys (should be skipped)
    invalid_json_missing_keys = {
        "presentation_title": "Test",
        "slides": [{"id": 1, "title": "Missing Keys"}]
    }
    repaired_json_missing = processor._validate_and_repair_json(invalid_json_missing_keys)
    assert repaired_json_missing is not None, "Should return repaired JSON"
    assert len(repaired_json_missing["slides"]) == 0, "Should have skipped invalid slide"
    print("   ✅ Correctly identified missing required keys.")

    print("\n🎉 Unit Test PASSED.")
