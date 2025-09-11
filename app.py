# 2025-09-10 13:00:00 - Updated to use the new PresentationGenerator pipeline
import streamlit as st
import os
from logger_config import logger
from LLMInterface.ollama_connector import get_ollama_models
from pipe.pipeline_orchestrator import PipelineOrchestrator

# Main function for the Streamlit app
def main():
    st.title("PowerSlideGPT: AI Presentation Generator")
    logger.info("Application started.")

    st.sidebar.header("Model Selection")
    # Use st.cache_data to avoid re-running this on every interaction
    @st.cache_data
    def load_models():
        return get_ollama_models()
    
    text_models, vision_models, reasoning_models = load_models()

    if not vision_models or not text_models:
        st.sidebar.error("Could not find any Ollama models. Is Ollama running and have you pulled models (e.g., 'ollama pull llama3')?")
        st.stop()

    selected_vision_model = st.sidebar.selectbox("Select Vision Model", vision_models)
    selected_text_model = st.sidebar.selectbox("Select Text Model", text_models)
    is_reasoning = selected_text_model in reasoning_models
    
    st.write("### Option 1: Provide Content via Text")
    free_text = st.text_area("Enter any text, topic, or summary to be converted into a presentation.", height=150, key="free_text_input")
    
    st.write("### Option 2: Provide Content via Images")
    uploaded_files = st.file_uploader("Upload one or more images (max 5)", type=["png", "jpg", "jpeg"], accept_multiple_files=True)

    # Initialize session state keys
    for key in ['ocr_text', 'descriptions', 'refined_content', 'orchestrator']:
        if key not in st.session_state:
            st.session_state[key] = "" if key != 'orchestrator' else None

    # Instantiate the orchestrator once and store it in the session state
    if st.session_state.orchestrator is None:
        st.session_state.orchestrator = PipelineOrchestrator(selected_vision_model, selected_text_model, is_reasoning)

    if st.button("1. Process Inputs"):
        # --- INPUT VALIDATION ---
        word_count = len(free_text.split())
        
        if len(uploaded_files) > 5:
            st.error("Validation Error: You can upload a maximum of 5 images.")
            st.stop()
        
        if free_text and word_count < 100:
            st.error(f"Validation Error: Your text input is too short ({word_count} words). Please provide at least 100 words for better results.")
            st.stop()
            
        if word_count > 10000:
            st.error(f"Validation Error: Your text input is too long ({word_count} words). The maximum is 10,000 words.")
            st.stop()
            
        if not uploaded_files and not free_text:
            st.warning("Please provide either text or image input.")
            st.stop()
        # --- END VALIDATION ---

        with st.spinner("Processing and refining content... This may take a moment."):
            st.session_state['ocr_text'], st.session_state['descriptions'], st.session_state['refined_content'] = st.session_state.orchestrator.process_content(
                uploaded_files=uploaded_files,
                free_text=free_text
            )
        st.success("Content processing complete. Please review the refined content below.")
    
    # Display content for review and editing
    if st.session_state['refined_content']:
        st.write("---")
        st.write("### 2. Review and Edit Your Content")
        
        # Only show the OCR/Description sections if images were uploaded
        if st.session_state['ocr_text'] or st.session_state['descriptions']:
            with st.expander("Show Raw Extracted Content"):
                st.text_area("Raw text extracted from images:", st.session_state['ocr_text'], height=150, key="ocr_display")
                st.text_area("AI-generated image descriptions:", st.session_state['descriptions'], height=150, key="desc_display")

        st.write("#### Final Refined Content (Editable)")
        final_content_for_ppt = st.text_area(
            "This content will be used for the presentation:", 
            value=st.session_state['refined_content'], 
            height=300
        )

        st.write("---")
        st.write("### 3. Generate Presentation")
        
        topic = st.text_input("Enter a filename for the presentation", "AI_Generated_Presentation")
        
        col1, col2 = st.columns(2)
        with col1:
            min_slides = st.slider("Minimum number of slides", min_value=2, max_value=15, value=4)
        with col2:
            max_slides = st.slider("Maximum number of slides", min_value=2, max_value=20, value=7)
        
        # Dynamically detect available design themes
        @st.cache_data
        def get_available_themes():
            designs_dir = os.path.join(os.path.dirname(__file__), "Designs")
            themes = []
            if os.path.exists(designs_dir):
                for f in os.listdir(designs_dir):
                    if f.startswith("Design-") and f.endswith(".pptx"):
                        theme_name = f.replace("Design-", "").replace(".pptx", "")
                        themes.append(theme_name)
            return themes if themes else ["1"]

        available_themes = get_available_themes()
        selected_theme = st.selectbox("Select a Design Theme", available_themes)

        if st.button("Generate Presentation"):
            if not final_content_for_ppt.strip():
                st.error("The content for the presentation cannot be empty.")
                st.stop()

            with st.spinner("Generating presentation... This can take up to a minute."):
                ppt_path = st.session_state.orchestrator.generate_presentation(
                    content=final_content_for_ppt,
                    theme=selected_theme,
                    min_slides=min_slides,
                    max_slides=max_slides
                )
            
            if ppt_path and os.path.exists(ppt_path):
                st.success("Presentation generated successfully!")
                with open(ppt_path, "rb") as file:
                    st.download_button(
                        label="Download Presentation",
                        data=file,
                        file_name=os.path.basename(ppt_path),
                        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                    )
            else:
                st.error("Failed to generate the presentation. Please check the logs for more details.")

if __name__ == "__main__":
    main()
