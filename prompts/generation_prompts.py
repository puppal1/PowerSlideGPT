# 2025-09-10 11:15:00 - Enhanced prompts to prevent malformed XML

def make_content_structure_prompt(final_content, slides, is_reasoning_model):
    """
    Creates the prompt for the first stage LLM call (Content Structuring).
    """
    prompt = f"""
SYSTEM: You are a presentation content strategist. Your task is to convert a block of text into a well-structured presentation.
You MUST follow these rules:
- Create a concise title for each slide.
- Break the content for each slide into a list of clear, simple bullet points.
- Ensure the total number of slides is approximately {slides}.
- EVERY <point> tag MUST contain actual content - never leave them empty.
- Extract meaningful information from the provided text and organize it logically.
- The entire response must be a single JSON object containing a key "xml_output".
- The value of "xml_output" must be a string containing well-formed XML.

The XML must follow this exact format:
<slides>
  <slide>
    <title>Your Slide Title</title>
    <content>
      <point>First bullet point with actual content.</point>
      <point>Second bullet point with actual content.</point>
    </content>
  </slide>
  <slide>
    <title>Another Slide Title</title>
    <content>
      <point>Content for the second slide with real information.</point>
    </content>
  </slide>
</slides>

IMPORTANT: 
- Use only <point> elements inside <content>
- Do NOT use <sublist> or other complex structures
- Keep content simple and clean
- Avoid special characters that need HTML encoding

USER: Here is the content for the presentation:
---
{final_content}
---

ASSISTANT:
```json
{{
    "xml_output": "<slides>...</slides>"
}}
```
"""
    return prompt

def make_visual_layout_prompt(structured_text, layouts, is_reasoning_model):
    """
    Creates the prompt for the second stage LLM call (Visual Layout Selection).
    """
    layout_str = ", ".join(f"'{layout}'" for layout in layouts)
    prompt = f"""
SYSTEM: You are a presentation design expert. Your task is to analyze pre-structured presentation content and choose the best visual layout for each slide.
You MUST follow these rules:
- You must choose a layout for each slide from the available options. The default is 'SimpleText'.
- The available slide layouts are: {layout_str}.
- You MUST reproduce the input XML exactly, but with a new `<type>` tag added to each slide, containing your chosen layout.
- CRITICAL: DO NOT create new layout names - only use the ones provided above.
- CRITICAL: If you create any layout name that is not in the list above, your response will be rejected.
- The entire response must be a single JSON object containing a key "xml_output".
- The value of "xml_output" must be a string containing the complete, updated, well-formed XML.

Layout Guidelines:
- Use 'SimpleText' for basic text slides
- Use 'ProcessLayout' for step-by-step processes
- Use 'CycleLayout' for cyclical or recurring processes
- Use 'HierarchyLayout' for organizational charts or hierarchical information
- Use 'TimelineLayout' for chronological information
- Use 'GridLayout' for structured data or comparisons

VALID LAYOUTS ONLY: {layout_str}

Example of the final output format:
<slides>
  <slide>
    <type>ProcessLayout</type>
    <title>The Original Title</title>
    <content>
      <point>The first original point.</point>
      <point>The second original point.</point>
    </content>
  </slide>
</slides>

USER: Here is the structured content XML:
---
{structured_text}
---

ASSISTANT:
```json
{{
    "xml_output": "<slides>...</slides>"
}}
```
"""
    return prompt

def make_xml_correction_prompt(malformed_xml, error_message):
    """
    Creates a prompt to instruct the LLM to correct its own malformed XML.
    """
    prompt = f"""
SYSTEM: You are an XML correction bot. Your task is to fix malformed XML provided by a user.
You MUST follow these rules:
- Analyze the provided XML and the associated error message.
- Correct the XML so that it is well-formed.
- The entire response must be a single JSON object containing a key "xml_output".
- The value of "xml_output" must be a string containing ONLY the complete, corrected XML. Do not add any commentary or explanations.

USER: The following XML is malformed and failed to parse.
Error: {error_message}

Malformed XML:
```xml
{malformed_xml}
```

Correct the XML and provide the full, valid version.

ASSISTANT:
```json
{{
    "xml_output": "<slides>...</slides>"
}}
```
"""
    return prompt
