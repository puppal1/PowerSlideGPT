# 2025-01-11 17:56:00 - New UI for template-aware pipe system
"""
New Streamlit UI for PowerSlideGPT Template-Aware System
Enhanced interface for the new pipe system with template awareness
"""

import streamlit as st
import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any, Optional

# Add pipe_new to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pipe_new'))

# Import new pipe system components
from pipe_new.llm.template_aware_llm import TemplateAwareLLM
from pipe_new.llm.enhanced_prompt_builder import EnhancedPromptBuilder
from pipe_new.template.context_generator import TemplateContextGenerator
from pipe_new.validation.content_validator import ContentValidator
from pipe_new.validation.layout_validator import LayoutValidator
from pipe_new.core.presentation_builder import PresentationBuilder

# Import original system components for image processing
from pipe.image_processor import ImageProcessor
from pipe.text_processor import TextProcessor
from LLMInterface.ollama_connector import get_ollama_models

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="PowerSlideGPT - Template-Aware System",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #2E86AB;
        text-align: center;
        margin-bottom: 2rem;
    }
    .template-card {
        border: 2px solid #2E86AB;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #f8f9fa;
    }
    .success-message {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        color: #155724;
    }
    .error-message {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'generated_content' not in st.session_state:
        st.session_state.generated_content = None
    if 'generated_presentation_path' not in st.session_state:
        st.session_state.generated_presentation_path = None
    if 'template_context' not in st.session_state:
        st.session_state.template_context = None
    if 'ocr_text' not in st.session_state:
        st.session_state.ocr_text = ""
    if 'descriptions' not in st.session_state:
        st.session_state.descriptions = ""
    if 'refined_content' not in st.session_state:
        st.session_state.refined_content = ""
    if 'image_processor' not in st.session_state:
        st.session_state.image_processor = None
    if 'text_processor' not in st.session_state:
        st.session_state.text_processor = None
    if 'generated_prompt' not in st.session_state:
        st.session_state.generated_prompt = ""
    if 'generating' not in st.session_state:
        st.session_state.generating = False

def display_header():
    """Display application header"""
    st.markdown('<h1 class="main-header">🎨 PowerSlideGPT - Template-Aware System</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Generate professional presentations with template awareness and enhanced content generation
        </p>
    </div>
    """, unsafe_allow_html=True)

def display_model_selection():
    """Display model selection interface"""
    st.subheader("🤖 Model Selection")
    
    # Load available models
    @st.cache_data
    def load_models():
        try:
            return get_ollama_models()
        except Exception as e:
            logger.warning(f"Could not load Ollama models: {e}")
            return [], [], []
    
    text_models, vision_models, reasoning_models = load_models()
    
    if not vision_models or not text_models:
        st.warning("⚠️ Could not find Ollama models. Using mock implementations.")
        return "mock_vision", "mock_text", False
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_vision_model = st.selectbox(
            "Vision Model (for image analysis):",
            vision_models,
            help="Select model for OCR and image description"
        )
    
    with col2:
        selected_text_model = st.selectbox(
            "Text Model (for content generation):",
            text_models,
            help="Select model for content refinement and generation"
        )
    
    is_reasoning = selected_text_model in reasoning_models
    
    return selected_vision_model, selected_text_model, is_reasoning

def get_color_name(hex_color):
    """Convert hex color to readable color name"""
    color_map = {
        '#2E86AB': 'Ocean Blue',
        '#A23B72': 'Deep Rose',
        '#F18F01': 'Golden Orange',
        '#1E3A8A': 'Royal Blue',
        '#3B82F6': 'Bright Blue',
        '#60A5FA': 'Light Blue',
        '#333333': 'Dark Gray',
        '#666666': 'Medium Gray',
        '#999999': 'Light Gray'
    }
    return color_map.get(hex_color, hex_color)

def display_template_selection():
    """Display template selection interface"""
    st.subheader("🎨 Template Selection")
    
    # Initialize template context generator
    context_generator = TemplateContextGenerator()
    available_templates = context_generator.get_available_templates()
    
    # Template selection
    selected_template = st.selectbox(
        "Choose a template:",
        available_templates,
        help="Select a template that matches your presentation style"
    )
    
    # Display template details
    if selected_template:
        template_context = context_generator.get_template_context(selected_template)
        st.session_state.template_context = template_context
        
        with st.expander("📋 Template Details", expanded=False):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Available Layouts:**")
                for layout in template_context['available_layouts']:
                    st.write(f"• {layout}")
                
                st.write("**Design Elements:**")
                st.write(f"• Blue Sidebar: {'Yes' if template_context['design_elements']['blue_sidebar'] else 'No'}")
                
                # Display accent colors with names
                accent_colors = template_context['design_elements']['accent_colors']
                color_names = [get_color_name(color) for color in accent_colors]
                st.write(f"• Accent Colors: {', '.join(color_names)}")
            
            with col2:
                st.write("**Color Scheme:**")
                for color_name, color_value in template_context['color_scheme'].items():
                    color_display = f"{get_color_name(color_value)} ({color_value})"
                    st.write(f"• {color_name}: {color_display}")
                
                st.write("**Constraints:**")
                for constraint in template_context['constraints']:
                    st.write(f"• {constraint}")
    
    return selected_template

def display_content_input():
    """Display content input interface"""
    st.subheader("📝 Content Input")
    
    content_text = ""
    uploaded_files = []
    
    # Text input - always visible
    content_text = st.text_area(
        "Enter your presentation content:",
        height=150,
        placeholder="Enter your presentation content here...\n\nExample:\nIntroduction to AI and Machine Learning.\nAI and ML are transforming industries worldwide.\nKey applications include healthcare, finance, and automation.",
        help="Provide detailed content for your presentation. The system will automatically structure it into slides."
    )
    
    # File upload - accepts both images and text files
    st.write("📁 **Upload Files (Images or Text)**")
    uploaded_files = st.file_uploader(
        "Upload images or text files:",
        type=["png", "jpg", "jpeg", "gif", "bmp", "webp", "txt", "md"],
        accept_multiple_files=True,
        help="Upload images for OCR analysis or text files (.txt, .md) containing your content. Maximum 5 files."
    )
    
    if uploaded_files:
        if len(uploaded_files) > 5:
            st.error("❌ Maximum 5 files allowed")
            uploaded_files = uploaded_files[:5]
        
        # Separate images from text files
        image_files = []
        text_files = []
        
        for file in uploaded_files:
            if file.type.startswith('image/'):
                image_files.append(file)
            elif file.name.endswith(('.txt', '.md')):
                text_files.append(file)
        
        # Process text files
        if text_files:
            for text_file in text_files:
                try:
                    file_content = text_file.read().decode('utf-8')
                    content_text += f"\n\n--- Content from {text_file.name} ---\n{file_content}"
                    st.success(f"✅ Text file processed: {text_file.name}")
                except Exception as e:
                    st.error(f"❌ Error reading {text_file.name}: {e}")
        
        # Display uploaded images
        if image_files:
            st.success(f"✅ {len(image_files)} image(s) uploaded for OCR analysis")
            cols = st.columns(min(len(image_files), 3))
            for i, file in enumerate(image_files):
                with cols[i % 3]:
                    st.image(file, caption=file.name, use_column_width=True)
    
    return content_text, uploaded_files

def display_content_processing(content_text: str, uploaded_files: list, vision_model: str, text_model: str, is_reasoning: bool):
    """Display content processing interface"""
    st.subheader("🔄 Content Processing")
    
    # Initialize processors if not already done
    if st.session_state.image_processor is None and vision_model != "mock_vision":
        try:
            st.session_state.image_processor = ImageProcessor(vision_model)
        except Exception as e:
            logger.warning(f"Could not initialize image processor: {e}")
            st.session_state.image_processor = None
    
    if st.session_state.text_processor is None and text_model != "mock_text":
        try:
            st.session_state.text_processor = TextProcessor(text_model, is_reasoning)
        except Exception as e:
            logger.warning(f"Could not initialize text processor: {e}")
            st.session_state.text_processor = None
    
    # Process content button
    if st.button("🔄 Process Content", type="primary"):
        # Check if we have any content to process
        has_text = content_text.strip()
        has_images = any(file.type.startswith('image/') for file in uploaded_files) if uploaded_files else False
        
        if not has_text and not has_images:
            st.error("❌ Please provide content (text or images)")
            return
        
        # Process images if uploaded
        image_files = [file for file in uploaded_files if file.type.startswith('image/')] if uploaded_files else []
        if image_files:
            with st.spinner("🔄 Processing images..."):
                try:
                    if st.session_state.image_processor:
                        ocr_text, descriptions = st.session_state.image_processor.process(image_files)
                        st.session_state.ocr_text = ocr_text
                        st.session_state.descriptions = descriptions
                        st.success("✅ Images processed successfully")
                    else:
                        st.warning("⚠️ Image processor not available, using mock data")
                        st.session_state.ocr_text = "Mock OCR text from images"
                        st.session_state.descriptions = "Mock AI descriptions of images"
                except Exception as e:
                    st.error(f"❌ Error processing images: {e}")
                    st.session_state.ocr_text = f"Error processing images: {e}"
                    st.session_state.descriptions = f"Error generating descriptions: {e}"
        
        # Process text content
        if content_text or st.session_state.ocr_text:
            with st.spinner("🔄 Refining content..."):
                try:
                    # Combine user text with OCR text
                    if content_text and st.session_state.ocr_text:
                        combined_text = f"USER-PROVIDED TEXT:\n{content_text}\n\n--- (Image Content) ---\n{st.session_state.ocr_text}"
                    elif content_text:
                        combined_text = content_text
                    else:
                        combined_text = st.session_state.ocr_text
                    
                    if st.session_state.text_processor:
                        refined_content = st.session_state.text_processor.process(combined_text, st.session_state.descriptions)
                        st.session_state.refined_content = refined_content
                        st.success("✅ Content refined successfully")
                    else:
                        st.warning("⚠️ Text processor not available, using raw content")
                        st.session_state.refined_content = combined_text
                except Exception as e:
                    st.error(f"❌ Error refining content: {e}")
                    st.session_state.refined_content = combined_text
    
    # Display processed content
    if st.session_state.ocr_text or st.session_state.descriptions:
        with st.expander("📄 Raw Extracted Content", expanded=False):
            if st.session_state.ocr_text:
                st.text_area("OCR Text:", st.session_state.ocr_text, height=150, key="ocr_display")
            if st.session_state.descriptions:
                st.text_area("AI Descriptions:", st.session_state.descriptions, height=150, key="desc_display")
    
    if st.session_state.refined_content:
        st.write("#### Final Refined Content (Editable)")
        final_content = st.text_area(
            "This content will be used for the presentation:",
            value=st.session_state.refined_content,
            height=200,
            key="final_content_edit"
        )
        st.session_state.refined_content = final_content
        return final_content
    
    return content_text

def display_generation_settings():
    """Display generation settings"""
    st.subheader("⚙️ Generation Settings")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        slide_count = st.slider(
            "Number of slides:",
            min_value=1,
            max_value=10,
            value=3,
            help="Number of slides to generate"
        )
    
    with col2:
        model_name = st.selectbox(
            "LLM Model:",
            ["mistral:7b", "llama3.2", "llama3.1", "codellama"],
            help="Select the language model to use for content generation"
        )
    
    with col3:
        enable_validation = st.checkbox(
            "Enable validation",
            value=True,
            help="Enable content and layout validation"
        )
    
    return slide_count, model_name, enable_validation

def generate_presentation(content_text: str, template_name: str, slide_count: int, 
                         model_name: str, enable_validation: bool):
    """Generate presentation using new pipe system"""
    
    if not content_text.strip():
        st.error("❌ Please provide content for the presentation")
        return
    
    try:
        # Initialize components
        with st.spinner("🔄 Initializing components..."):
            llm = TemplateAwareLLM(model_name)
            prompt_builder = EnhancedPromptBuilder()
            context_generator = TemplateContextGenerator()
            content_validator = ContentValidator()
            layout_validator = LayoutValidator()
            presentation_builder = PresentationBuilder(model_name)
        
        # Get template context
        template_context = context_generator.get_template_context(template_name)
        
        # Build enhanced prompt
        with st.spinner("🔄 Building enhanced prompt..."):
            enhanced_prompt = prompt_builder.build_prompt(
                content_text, 
                template_context, 
                slide_count
            )
            
            # Store the prompt for display
            st.session_state.generated_prompt = enhanced_prompt
        
        # Generate content
        with st.spinner("🔄 Generating content with LLM..."):
            generated_content = llm.generate_content(enhanced_prompt)
        
        # Validate content if enabled
        if enable_validation:
            with st.spinner("🔄 Validating content..."):
                is_valid, errors = content_validator.validate_content(generated_content)
                
                if not is_valid:
                    st.warning("⚠️ Content validation found issues:")
                    for error in errors:
                        st.write(f"• {error}")
                    
                    # Attempt to repair content
                    with st.spinner("🔄 Repairing content..."):
                        generated_content = content_validator.repair_content(generated_content)
                        st.success("✅ Content repaired successfully")
                
                # Validate layouts
                layout_valid, layout_errors = layout_validator.validate_layouts(generated_content)
                if not layout_valid:
                    st.warning("⚠️ Layout validation found issues:")
                    for error in layout_errors:
                        st.write(f"• {error}")
                
                # Get layout suggestions
                suggestions = layout_validator.suggest_layout_improvements(generated_content)
                if suggestions:
                    st.info("💡 Layout improvement suggestions:")
                    for suggestion in suggestions:
                        st.write(f"• {suggestion}")
        
        # Store generated content
        st.session_state.generated_content = generated_content
        
        # Build presentation (now returns enhanced JSON)
        with st.spinner("🔄 Processing presentation content..."):
            enhanced_content = presentation_builder.build_presentation(
                generated_content, 
                template_name
            )
        
        if enhanced_content:
            st.session_state.generated_presentation = enhanced_content
            st.success("✅ Presentation content generated successfully!")
            
            # Display the enhanced JSON content
            st.subheader("📋 Generated Slides")
            for slide in enhanced_content.get('slides', []):
                with st.expander(f"Slide {slide.get('slide_number', '?')}: {slide.get('title', 'Untitled')}"):
                    st.write(f"**Layout:** {slide.get('layout', 'N/A')}")
                    st.write(f"**Content:**")
                    st.text(slide.get('content', ''))
                    if slide.get('notes'):
                        st.write(f"**Notes:** {slide.get('notes', '')}")
                    if slide.get('column_info'):
                        st.write(f"**Column Analysis:** {slide.get('column_info', {})}")
            
            # Download JSON button
            import json
            from datetime import datetime
            json_data = json.dumps(enhanced_content, indent=2)
            st.download_button(
                label="📥 Download JSON Content",
                data=json_data,
                file_name=f"presentation_{template_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
            
            # Show generated prompt in collapsible section
            if hasattr(st.session_state, 'generated_prompt') and st.session_state.generated_prompt:
                with st.expander("🔍 View Generated Prompt (Debug)", expanded=False):
                    st.write("**Prompt sent to LLM:**")
                    st.code(st.session_state.generated_prompt, language="text")
                    
                    # Show prompt statistics
                    prompt_length = len(st.session_state.generated_prompt)
                    st.write(f"**Prompt Statistics:**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Characters", prompt_length)
                    with col2:
                        st.metric("Words", len(st.session_state.generated_prompt.split()))
                    with col3:
                        st.metric("Lines", len(st.session_state.generated_prompt.split('\n')))
                    
                    # Download prompt button
                    st.download_button(
                        label="📥 Download Prompt",
                        data=st.session_state.generated_prompt,
                        file_name=f"prompt_{template_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                        mime="text/plain"
                    )
            
            # Show raw LLM JSON response
            if hasattr(st.session_state, 'generated_content') and st.session_state.generated_content:
                with st.expander("🤖 Raw LLM JSON Response", expanded=False):
                    st.write("**Raw JSON generated by LLM (before enhancement):**")
                    import json
                    raw_json = json.dumps(st.session_state.generated_content, indent=2)
                    st.code(raw_json, language="json")
                    
                    # Show raw JSON statistics
                    st.write(f"**Raw JSON Statistics:**")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Characters", len(raw_json))
                    with col2:
                        st.metric("Slides", len(st.session_state.generated_content.get('slides', [])))
                    with col3:
                        st.metric("Fields per Slide", len(st.session_state.generated_content.get('slides', [{}])[0]) if st.session_state.generated_content.get('slides') else 0)
                    
                    # Download raw JSON button
                    st.download_button(
                        label="📥 Download Raw LLM JSON",
                        data=raw_json,
                        file_name=f"raw_llm_response_{template_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
        else:
            st.error("❌ Failed to process presentation content")
    
    except Exception as e:
        st.error(f"❌ Error generating presentation: {e}")
        logger.error(f"Presentation generation error: {e}")

def display_generated_content():
    """Display generated content"""
    if st.session_state.generated_content:
        st.subheader("📄 Generated Content")
        
        with st.expander("🔍 View Generated JSON", expanded=False):
            st.json(st.session_state.generated_content)
        
        # Display slides
        slides = st.session_state.generated_content.get('slides', [])
        
        for i, slide in enumerate(slides):
            with st.container():
                st.markdown(f"### Slide {i+1}: {slide.get('title', 'Untitled')}")
                
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write("**Content:**")
                    st.write(slide.get('content', 'No content'))
                
                with col2:
                    st.write("**Layout:**")
                    st.write(slide.get('layout', 'Unknown'))
                    
                    if slide.get('notes'):
                        st.write("**Notes:**")
                        st.write(slide.get('notes'))

def display_sidebar():
    """Display sidebar with additional information"""
    with st.sidebar:
        st.header("ℹ️ System Information")
        
        st.write("**Template-Aware Features:**")
        st.write("• Enhanced prompt building")
        st.write("• Template-specific context")
        st.write("• Layout validation")
        st.write("• Content repair")
        
        st.write("**Image Processing:**")
        st.write("• OCR text extraction")
        st.write("• AI image descriptions")
        st.write("• Multiple image support")
        st.write("• Parallel processing")
        
        st.write("**Available Templates:**")
        context_generator = TemplateContextGenerator()
        templates = context_generator.get_available_templates()
        for template in templates:
            st.write(f"• {template}")
        
        st.header("📊 Processing Status")
        
        if st.session_state.ocr_text:
            st.write("✅ Images processed")
        if st.session_state.refined_content:
            st.write("✅ Content refined")
        if st.session_state.generated_content:
            st.write("✅ Presentation generated")
        
        st.header("🔧 Debug Information")
        
        if st.session_state.generated_content:
            st.write("**Last Generation:**")
            st.write(f"• Template: {st.session_state.generated_content.get('template_aware', 'Unknown')}")
            st.write(f"• Generated by: {st.session_state.generated_content.get('generated_by', 'Unknown')}")
            st.write(f"• Slides: {len(st.session_state.generated_content.get('slides', []))}")
        
        if st.session_state.ocr_text:
            st.write("**Image Processing:**")
            st.write(f"• OCR length: {len(st.session_state.ocr_text)} chars")
            st.write(f"• Descriptions: {'Yes' if st.session_state.descriptions else 'No'}")
        
        if st.button("🗑️ Clear Session"):
            st.session_state.clear()
            st.rerun()

def main():
    """Main application function"""
    initialize_session_state()
    display_header()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Model selection
        vision_model, text_model, is_reasoning = display_model_selection()
        
        # Template selection
        selected_template = display_template_selection()
        
        # Content input
        content_text, uploaded_files = display_content_input()
        
        # Content processing
        final_content = display_content_processing(
            content_text, 
            uploaded_files, 
            vision_model, 
            text_model, 
            is_reasoning
        )
        
        # Generation settings
        slide_count, model_name, enable_validation = display_generation_settings()
        
        # Generate button
        if st.button("🚀 Generate Presentation", type="primary", use_container_width=True, key="generate_presentation_main"):
            # Prevent duplicate execution
            if not st.session_state.get('generating', False):
                st.session_state.generating = True
                
                # Use final_content if available, otherwise use original content_text
                content_to_use = final_content if final_content.strip() else content_text
                
                if not content_to_use.strip():
                    st.error("❌ Please process content first or provide text input")
                else:
                    generate_presentation(
                        content_to_use, 
                        selected_template, 
                        slide_count, 
                        model_name, 
                        enable_validation
                    )
                
                st.session_state.generating = False
        
        # Display generated content
        # display_generated_content()  # Removed redundant section
    
    with col2:
        display_sidebar()

if __name__ == "__main__":
    main()
