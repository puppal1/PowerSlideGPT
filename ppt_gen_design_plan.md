# PowerPoint Generation Design Plan
*Updated: 2025-09-10 13:30:00*

## Overview
This document outlines the architecture for a robust, layout-driven PowerPoint generation system. It decouples the LLM's creative role (content and structure) from the code's deterministic role (rendering and layout implementation) via a well-defined JSON "blueprint."

## 1. Guiding Principles
1.  **LLM as Creative Director**: The LLM determines the narrative flow, slide count, titles, and content. It *recommends* visual elements (SmartArt, images) but remains agnostic to the final template's specific capabilities.
2.  **Code as Layout Engine**: The Python code is a high-fidelity rendering engine. It interprets the LLM's JSON blueprint, intelligently selects the best-fit layouts from a given PowerPoint template, and populates them with the specified content.
3.  **Layout-Driven JSON**: The entire system hinges on a "slide block" JSON object. A `layout` key within this object dictates the expected structure of its `columns` array, providing a predictable contract for the rendering engine to follow.

## 2. The JSON Blueprint
*Updated: 2025-09-10 17:00:00 - Final version based on definitive research*
The LLM's sole output is a single JSON object. This object serves as the universal API between all components of the generation pipeline.

### Top-Level Structure
```json
{
  "presentation_title": "AI-Powered Presentation on [Topic]",
  "slides": [
    // ... An array of "slide block" objects ...
  ]
}
```

### The "Slide Block" Schema (Detailed Example)
This example shows a multi-slide presentation with varied layouts and visual recommendations.

```json
{
  "id": 1,
  "title": "Introduction to PowerSlideGPT",
  "layout": "single_column",
  "columns": [
    {
      "heading": "Transforming Ideas into Presentations",
      "content": [
        "An AI-powered generator for professional PowerPoint slides.",
        "Converts raw text and images into structured, visually appealing presentations."
      ],
      "image": {
        "keywords": "abstract technology, data visualization, futuristic blue background",
        "position_hint": "full_background"
      }
    }
  ],
  "speaker_notes": "Start with a strong opening about the problem we're solving."
},
{
  "id": 2,
  "title": "Core Features & Technology",
  "layout": "two_column",
  "columns": [
    {
      "heading": "Key Features",
      "content": [
        "Multiple Input Formats (Text, Images)",
        "Complex Content Structuring",
        "Automatic Layout Detection",
        "Consistent Theming"
      ]
    },
    {
      "heading": "Optional Heading for Column 2",
      "smartart": {
        "type": "basic_cycle",
        "data": ["Step 1", "Step 2", "Step 3"]
      },
      "image": {
        "keywords": "search terms for stock image",
        "position_hint": "bottom_right_corner"
      },
      "style": {
        "font_family": "Arial",
        "font_size": 14,
        "color": "#595959"
      }
    }
  ],
  "speaker_notes": "Optional notes for the presenter."
}
```

## 3. Class Structure & Responsibilities

#### A. ContentProcessor
**Responsibility**: To reliably convert raw text into a valid JSON blueprint.
- **Method**: `process(text, min_slides, max_slides) -> dict | None`
- **Internal Logic**:
    1.  Calls `prompts.create_json_blueprint_prompt()` to construct the detailed prompt, including the full schema, glossaries, and a few-shot example.
    2.  Makes the API call to the LLM.
    3.  Upon receiving a response, it immediately calls `_validate_json()`.
    4.  The validation is strict: it checks for the presence of all required keys and, most importantly, verifies that the number of objects in the `columns` array matches the requirement of the `layout` key (e.g., `"two_column"` must have 2 items).
- **Error Handling**: Per our "fail-fast" design, if the API call fails or if `_validate_json` returns `False`, this method returns `None`. It does **not** generate a fallback.

#### B. DesignManager
**Responsibility**: To be the expert on PowerPoint templates. It is completely decoupled from the LLM and JSON.
- **Methods**:
    - `load_template(theme_name) -> Presentation`
    - `get_layout_map(prs: Presentation) -> dict`
- **Internal Logic (`get_layout_map`)**:
    1.  It gets a list of all available layout names from the provided presentation object.
    2.  It then attempts to find the best match for our abstract layout types (`"single_column"`, `"two_column"`, etc.) by searching for common, conventional names in a specific order of preference (e.g., for `"two_column"`, it looks for `"Two Content"` first, then `"Comparison"`, then `"Title and Two Content"`).
    3.  If a direct match isn't found, it implements a graceful fallback (e.g., if `"two_column"` is missing, it will be mapped to whatever `"single_column"` was mapped to). This ensures the app never crashes due to a missing layout.

#### C. SlideBuilder
**Responsibility**: To be the rendering expert for a single slide, correctly
simulating multi-column layouts when necessary.
- **Method**: `build_slide(prs, slide_json)`
- **Internal Logic**:
1.  It determines the correct `python-pptx` layout name to use from the
    `DesignManager`.
2.  It adds a new slide and populates the title.
3.  It checks if the number of columns in the JSON (`len(columns)`) is greater
    than the number of available content placeholders on the slide.
4.  **If a multi-column layout needs to be rendered on a single-placeholder
    slide, it activates the "Column Simulation" logic:**
    a.  It inspects the single placeholder to get its dimensions (left, top,
        width, height) and, crucially, its default font and paragraph
        styles from the slide master.
    b.  It calculates the correct positions and widths for the new text
        boxes that will represent the columns.
    c.  It programmatically creates new text boxes using `slide.shapes.add_textbox()`.
    d.  **It meticulously applies the master styles (font, alignment, etc.)
        from the original placeholder to each new text box.**
    e.  It then populates these styled text boxes with the content from the
        JSON.
    f.  Finally, it hides or deletes the original placeholder.
5.  If there are enough placeholders, it populates them directly.

#### D. PresentationGenerator
**Responsibility**: The project manager; orchestrates the entire generation
pipeline.
- **Method**: `generate(text, theme_name, min_slides, max_slides) -> str | None`
- **Workflow**:
    1.  Calls `ContentProcessor` to get the JSON blueprint. If it receives `None`, it logs the error and immediately returns `None` to the orchestrator.
    2.  Calls `DesignManager` to load the template and get the layout map.
    3.  Loops through the `slides` array from the blueprint.
    4.  For each slide, it calls `SlideBuilder` to render it.
    5.  Saves the final presentation object and returns the file path.

## 4. Advanced Features & Known Limitations (Based on Research)

### 4.1 Text Frame Auto-Fitting
- **Limitation**: The library does not automatically resize text to fit a
  shape.
- **Solution**: The `SlideBuilder` can be configured to use `MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE`
  on text frames, which is the standard PowerPoint behavior. This should be
  applied to both native placeholders and simulated text boxes.

### 4.2 Multi-Column Layouts
- **Limitation**: `python-pptx` does not support creating multiple columns
  within a single text frame.
- **Solution**: The `SlideBuilder` must simulate columns by creating multiple,
  precisely positioned text box shapes. It is critical to transfer master
  styles to these new shapes to ensure visual consistency.

### 4.3 SmartArt Graphics
- **Limitation**: `python-pptx` cannot create or modify SmartArt.
- **Workaround**: The `DesignManager` can be taught to recognize templates
  that have pre-built SmartArt graphics with placeholder text. The `SlideBuilder`
  can then be updated to find these specific shapes and populate the text,
  but it cannot change the SmartArt structure.

### 4.3 Stock Images
- **Limitation**: The library cannot connect to online stock image libraries.
- **Solution**: A future `ImageProcessor` class could be implemented to use a
  third-party API (e.g., Pexels, Unsplash) to download images based on the
  LLM's keywords, save them locally, and then have the `SlideBuilder` insert
  them using `shapes.add_picture()`.

## 5. Implementation Plan & Status
1.  **Update Design Plan**: [COMPLETED] Update the design plan to reflect the
    correct, final column simulation strategy.
2.  **Refactor `SlideBuilder`**: [**Next Step**] Re-implement the perfected
    column simulation with style transfer.
3.  **Update Debug Test**: Update the test to correctly validate the
    simulation, checking for multiple text boxes with correct styling.
4.  **Run All Tests**: Confirm the final fix with the full test suite.
5.  **Manual Testing & QA**: Manually run the app to test the full, live
    workflow.
6.  **Future: Implement Visuals**: Add the logic to `SlideBuilder` to handle
    SmartArt and image recommendations.