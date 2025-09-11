# 2025-09-10 16:45:00 - Test for PipelineOrchestrator with text-only input using technical styled blue templatt 
import pytest
import os
import sys
from unittest.mock import Mock, patch

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pipe.pipeline_orchestrator import PipelineOrchestrator

# Mock text for testing
MOCK_TEXT_INPUT = """
PowerSlideGPT is an advanced AI-powered presentation generator designed to transform raw text and images into professional, visually appealing PowerPoint slides. 

Our core mission is to streamline the creation process, making it faster and more efficient. The system supports multiple input formats, including plain text and various image types.

Our technology is built on a robust Python backend, leveraging the python-pptx library for generation, Ollama for local LLM inference, and Streamlit for the user interface.

The workflow is simple: First, we process user input. Second, we generate a structured content blueprint. Third, we render the final presentation file.
"""

class TestPipelineOrchestrator:
    """Test suite for PipelineOrchestrator with text-only input."""
    
    @pytest.fixture
    def orchestrator(self):
        """Create a PipelineOrchestrator instance for testing."""
        return PipelineOrchestrator(
            vision_model="dummy_vision_model",
            text_model="mistral:7b",
            is_reasoning=False
        )
    
    def test_text_only_content_processing(self, orchestrator):
        """Test processing text-only input through the orchestrator."""
        print("\n🚀 Testing PipelineOrchestrator with text-only input...")
        
        # Mock the text processor to return refined content
        with patch.object(orchestrator.text_processor, 'process') as mock_text_process:
            mock_text_process.return_value = "Refined content for presentation generation"
            
            # Process text-only content
            ocr_text, descriptions, refined_content = orchestrator.process_content(
                uploaded_files=None,
                free_text=MOCK_TEXT_INPUT
            )
            
            # Verify the results
            assert ocr_text == "", "OCR text should be empty for text-only input"
            assert descriptions == "", "Descriptions should be empty for text-only input"
            assert refined_content == "Refined content for presentation generation", "Refined content should be processed"
            
            # Verify text processor was called with the user text
            mock_text_process.assert_called_once()
            call_args = mock_text_process.call_args[0]
            # For text-only input, it should just pass the text directly (no label needed)
            assert MOCK_TEXT_INPUT in call_args[0], "Should include the user text"
            
            print("   ✅ Text-only content processing successful")
    
    def test_empty_content_handling(self, orchestrator):
        """Test handling of empty content input."""
        print("\n🚀 Testing empty content handling...")
        
        # Test with no content
        ocr_text, descriptions, refined_content = orchestrator.process_content(
            uploaded_files=None,
            free_text=""
        )
        
        assert ocr_text == "", "OCR text should be empty"
        assert descriptions == "", "Descriptions should be empty"
        assert refined_content == "", "Refined content should be empty"
        
        print("   ✅ Empty content handling successful")
    
    @pytest.mark.live
    def test_full_pipeline_text_only(self, orchestrator):
        """Test the complete pipeline with text-only input (requires live LLM)."""
        print("\n🚀 Testing full pipeline with text-only input...")
        
        # Process content
        ocr_text, descriptions, refined_content = orchestrator.process_content(
            uploaded_files=None,
            free_text=MOCK_TEXT_INPUT
        )
        
        # Verify content was processed
        assert refined_content, "Refined content should not be empty"
        print(f"   - Refined content length: {len(refined_content)} characters")
        
        # Generate presentation
        output_path = orchestrator.generate_presentation(
            content=refined_content,
            theme="technical",  # Design-technical template (styled blue template)
            min_slides=2,
            max_slides=4
        )
        
        # Verify presentation was generated
        assert output_path is not None, "Presentation generation should succeed"
        assert os.path.exists(output_path), "Presentation file should exist"
        
        # Verify it's a valid PowerPoint file
        from pptx import Presentation
        prs = Presentation(output_path)
        slide_count = len(prs.slides)
        assert slide_count >= 2, f"Should have at least 2 slides, got {slide_count}"
        
        print(f"   ✅ Full pipeline successful - Generated {slide_count} slides")
        print(f"   📁 Presentation saved to: {output_path}")
        
        # Print slide analysis
        for i, slide in enumerate(prs.slides):
            title = slide.shapes.title.text if slide.shapes.title else "No Title"
            print(f"   - Slide {i+1}: {title}")
        
        return output_path
    
    def test_presentation_generation_with_empty_content(self, orchestrator):
        """Test presentation generation with empty content."""
        print("\n🚀 Testing presentation generation with empty content...")
        
        output_path = orchestrator.generate_presentation(
            content="",
            theme="technical",
            min_slides=2,
            max_slides=4
        )
        
        assert output_path is None, "Should return None for empty content"
        print("   ✅ Empty content handling in presentation generation successful")
    
    def test_presentation_generation_with_valid_content(self, orchestrator):
        """Test presentation generation with valid content (mocked)."""
        print("\n🚀 Testing presentation generation with valid content...")
        
        # Mock the presentation generator
        with patch.object(orchestrator.presentation_generator, 'generate') as mock_generate:
            mock_generate.return_value = "/path/to/generated/presentation.pptx"
            
            output_path = orchestrator.generate_presentation(
                content="Valid content for presentation",
                theme="technical",
                min_slides=2,
                max_slides=4
            )
            
            assert output_path == "/path/to/generated/presentation.pptx"
            mock_generate.assert_called_once_with("Valid content for presentation", "technical", 2, 4)
            
            print("   ✅ Presentation generation with valid content successful")
