# 2025-09-10 11:25:00 - Added dynamic theme detection for Design-Amex1
import streamlit as st
import os
from logger_config import logger
from LLMInterface.ollama_connector import get_ollama_models
from pipe.pipeline_orchestrator import PipelineOrchestrator
from pipe.powerpoint_processor import PowerPointProcessor
from pipe.presentation_builder import PresentationBuilder

# Main function for the Streamlit app
def main():
    st.title("PowerSlideGPT: AI Presentation Generator")
    logger.info("Application started.")

    st.sidebar.header("Model Selection")
    text_models, vision_models, reasoning_models = get_ollama_models()

    if not vision_models or not text_models:
        st.sidebar.warning("Could not find models. Is Ollama running?")
        return

    selected_vision_model = st.sidebar.selectbox("Select Vision Model", vision_models)
    selected_text_model = st.sidebar.selectbox("Select Text Model", text_models)
    is_reasoning = selected_text_model in reasoning_models
    
    st.write("### Option 1: Provide Content via Text")
    free_text = st.text_area("Enter any text, topic, or summary to be converted into a presentation.", height=150, key="free_text_input")
    
    st.write("### Option 2: Provide Content via Images")
    uploaded_files = st.file_uploader("Upload one or more images (max 5)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

    # Initialize session state keys
    for key in ['ocr_text', 'descriptions', 'refined_content']:
        if key not in st.session_state:
            st.session_state[key] = ""

    if st.button("Process Inputs"):
        # --- INPUT VALIDATION ---
        word_count = len(free_text.split())
        
        if len(uploaded_files) > 5:
            st.error("Validation Error: You can upload a maximum of 5 images.")
            st.stop()
        
        if free_text and word_count < 150:
            st.error(f"Validation Error: Your text input is too short ({word_count} words). Please provide at least 150 words.")
            st.stop()
            
        if word_count > 10000:
            st.error(f"Validation Error: Your text input is too long ({word_count} words). The maximum is 10,000 words.")
            st.stop()
            
        if not uploaded_files and not free_text:
            st.warning("Please provide either text or image input.")
            st.stop()
        # --- END VALIDATION ---

        # Instantiate and run the high-level orchestrator
        orchestrator = PipelineOrchestrator(selected_vision_model, selected_text_model, is_reasoning)
        st.session_state['ocr_text'], st.session_state['descriptions'], st.session_state['refined_content'] = orchestrator.process(
            uploaded_files=uploaded_files,
            free_text=free_text
        )
    
    # Display content for review and editing
    if st.session_state['refined_content']:
        st.write("---")
        st.write("### Review Your Content")
        
        # Only show the OCR/Description sections if images were uploaded
        if st.session_state['ocr_text'] or st.session_state['descriptions']:
            st.write("#### Raw Extracted Content")
            st.text_area("Raw text extracted from images:", st.session_state['ocr_text'], height=150, key="ocr_display")
            st.text_area("AI-generated image descriptions:", st.session_state['descriptions'], height=150, key="desc_display")

        st.write("#### Final Refined Content (Editable)")
        final_content_for_ppt = st.text_area(
            "This content will be used for the presentation:", 
            value=st.session_state['refined_content'], 
            height=250
        )

        st.write("---")
        st.write("### Presentation Options")
        
        topic = st.text_input("Enter the topic", "AI Generated Presentation")
        slides = st.slider("Number of slides", min_value=3, max_value=15, value=5)
        
        # Dynamically detect available design themes
        designs_dir = os.path.join(os.path.dirname(__file__), "Designs")
        available_themes = []
        if os.path.exists(designs_dir):
            for f in os.listdir(designs_dir):
                if f.startswith("Design-") and f.endswith(".pptx"):
                    theme_name = f.replace("Design-", "").replace(".pptx", "")
                    available_themes.append((theme_name, f))
        
        if available_themes:
            theme_options = [f"Design-{name}" for name, _ in available_themes]
            selected_theme = st.selectbox("Select a theme", theme_options)
            theme = selected_theme.replace("Design-", "")
        else:
            st.warning("No design themes found. Using default theme.")
            theme = "1"

        if st.button("Generate Presentation"):
            # Stage 3: PowerPoint Processing (Content Strategy)
            ppt_processor = PowerPointProcessor(selected_text_model, is_reasoning)
            
            with st.spinner("Structuring content for PowerPoint..."):
                ppt_xml = ppt_processor.process(final_content_for_ppt, slides)
                logger.info(f"Final XML generated by PowerPointProcessor:\n{ppt_xml}")

            # Stage 4: Presentation Building (Visual Construction)
            builder = PresentationBuilder(theme)
            with st.spinner("Building final presentation file..."):
                ppt_path = builder.build(ppt_xml, topic)
                
                st.success("Presentation generated successfully!")
                with open(ppt_path, "rb") as file:
                    st.download_button(
                        label="Download Presentation",
                        data=file,
                        file_name=os.path.basename(ppt_path)
                    )

if __name__ == "__main__":
    main()
