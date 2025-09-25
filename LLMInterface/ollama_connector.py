# 2025-09-10 09:30:00
import streamlit as st
import ollama
import re
from logger_config import logger
from prompts.vision_prompts import make_vision_prompt
from prompts.refinement_prompts import make_refine_prompt

@st.cache_data
def get_ollama_models():
    """
    Fetches the list of all available Ollama models and categorizes them.
    """
    logger.info("Attempting to fetch and categorize Ollama models.")
    try:
        all_models = ollama.list()
        text_models = []
        vision_models = []
        reasoning_models = []
        
        for model in all_models['models']:
            model_name = model['name']
            logger.info(f"--- Inspecting model: {model_name} ---")
            details = ollama.show(model_name)
            
            model_info = details.get('model_info', {})
            is_vision_model = any('vision' in key for key in model_info) or \
                              any('llava' in key for key in model_info) or \
                              any('clip' in key for key in model_info)
            
            if is_vision_model:
                logger.info(f"Categorized '{model_name}' as VISION based on its architecture.")
                vision_models.append(model_name)
            else:
                logger.info(f"Categorized '{model_name}' as TEXT.")
                text_models.append(model_name)
                if 'instruct' in model_name.lower() or 'agent' in model_name.lower() or 'llama3' in model_name.lower():
                    logger.info(f"Identified '{model_name}' as a potential REASONING model.")
                    reasoning_models.append(model_name)
                
        logger.info(f"--- Model Categorization Complete ---")
        logger.info(f"Found {len(text_models)} text models: {text_models}")
        logger.info(f"Found {len(vision_models)} vision models: {vision_models}")
        logger.info(f"Found {len(reasoning_models)} reasoning models: {reasoning_models}")
        
        if not vision_models:
             logger.warning("No dedicated vision models found. All models will be available in the vision dropdown as a fallback.")
             vision_models.extend(text_models)

        return text_models, vision_models, reasoning_models

    except Exception as e:
        logger.error(f"Could not connect to Ollama to get models: {e}")
        st.error(f"Could not connect to Ollama to get models. Is Ollama running? Error: {e}")
        return [], [], []

@st.cache_data
def call_vision_model(image_path, model_name):
    """
    Makes a call to the selected vision model with a structured prompt.
    Parses the XML response to extract OCR text and a description.
    """
    logger.info(f"Calling vision model '{model_name}' for image: {image_path}")
    try:
        prompt = make_vision_prompt()
        response = ollama.chat(
            model=model_name,
            messages=[{'role': 'user', 'content': prompt, 'images': [image_path]}]
        )
        content = response['message']['content']
        ocr_text_match = re.search(r'<ocr_text>(.*?)</ocr_text>', content, re.DOTALL)
        description_match = re.search(r'<description>(.*?)</description>', content, re.DOTALL)
        ocr_text = ocr_text_match.group(1).strip() if ocr_text_match else "OCR failed or no text found."
        description = description_match.group(1).strip() if description_match else "Description failed."
        return ocr_text, description
    except Exception as e:
        logger.error(f"Error during vision model call: {e}")
        st.error(f"Error analyzing image: {e}")
        return "Image analysis failed.", "Image analysis failed."

@st.cache_data
def call_text_model(ocr_text=None, description_text=None, model_name=None, is_reasoning_model=False, custom_prompt=None, system_prompt=None):
    """
    Makes a call to the selected text model for content refinement or custom text generation.
    
    Args:
        ocr_text: OCR text from images (for content refinement)
        description_text: Image descriptions (for content refinement)
        model_name: Name of the model to use
        is_reasoning_model: Whether to use reasoning model prompts
        custom_prompt: Custom prompt for non-refinement tasks
        system_prompt: Custom system prompt for non-refinement tasks
    
    Returns:
        The LLM response content
    """
    if custom_prompt:
        # Custom text generation (e.g., template-aware generation)
        logger.info(f"Calling text model '{model_name}' for custom text generation.")
        try:
            messages = []
            if system_prompt:
                messages.append({'role': 'system', 'content': system_prompt})
            messages.append({'role': 'user', 'content': custom_prompt})
            
            response = ollama.chat(
                model=model_name,
                messages=messages
            )
            return response['message']['content']
        except Exception as e:
            logger.error(f"Error during custom text model call: {e}")
            st.error(f"Error calling LLM: {e}")
            return "LLM call failed."
    else:
        # Original content refinement functionality
        logger.info(f"Calling text model '{model_name}' for content refinement.")
        try:
            system_prompt, user_prompt = make_refine_prompt(ocr_text, description_text, is_reasoning_model)
            response = ollama.chat(
                model=model_name,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ]
            )
            return "- " + response['message']['content']
        except Exception as e:
            logger.error(f"Error during text model call: {e}")
            st.error(f"Error refining content: {e}")
            return "Content refinement failed."

