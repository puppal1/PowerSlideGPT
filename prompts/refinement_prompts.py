# 2025-09-10 09:00:00
def make_refine_prompt(ocr_text, description_text, is_reasoning_model=False):
    """
    Creates a structured prompt with separate system and user messages.
    Uses a more direct, restrictive prompt for reasoning models.
    """
    if is_reasoning_model:
        system_prompt = """You are a direct-output text processor. Your only task is to refine the Primary Text into a bulleted list.
- You MUST NOT include any reasoning, explanations, or conversational text.
- Your entire response MUST consist ONLY of the final bulleted list.
- Use the Supporting Context only to correct errors in the Primary Text."""
    else:
        system_prompt = """You are an expert content editor preparing text for a PowerPoint slide.
Your task is to refine the **Primary Text** into a clean and concise bulleted list.
Use the **Supporting Context** only to understand the document's purpose and to correct any obvious errors in the Primary Text.
- Do not add any new information that is not present in the Primary Text.
- Focus on formatting the Primary Text into a clear, easy-to-read list.
- Return ONLY the bulleted list."""

    user_prompt = f"""**Primary Text (from OCR):**
---
{ocr_text}
---

**Supporting Context (from Image Description):**
---
{description_text}
---

**Refined Bullet Points:**
- """
    
    return system_prompt, user_prompt
