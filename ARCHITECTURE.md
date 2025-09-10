# PowerSlideGPT: Architecture & Implementation Guide

This document provides a comprehensive overview of the `PowerSlideGPT` application, detailing its architecture, data flow, and features.

## 1. System Architecture

The application is built on a clean, three-tiered, object-oriented architecture that strictly separates concerns.

*   **`app.py` (UI / Orchestration Layer)**: Manages the Streamlit UI and orchestrates the high-level workflow by calling the various processor classes.

*   **`pipe/` (Pipeline / Business Logic Layer)**: Contains the core business logic, broken down into single-responsibility classes:
    *   **`PipelineOrchestrator`**: The "brain" that arbitrates between different input scenarios (text, image, or both).
    *   **`ImageProcessor`**: Handles parallel image analysis.
    *   **`TextProcessor`**: Refines raw text into a coherent summary.
    *   **`PowerPointProcessor`**: Acts as a "content strategist," using a two-stage LLM process to generate a structured XML plan for the presentation, including slide layouts.
    *   **`PresentationBuilder`**: Acts as a "presentation builder," taking the XML plan and using `python-pptx` to construct the final `.pptx` file, including populating SmartArt.

*   **`LLMInterface/` (Data Access Layer)**: The dedicated, abstract gateway for all interactions with Ollama.

*   **`prompts/`**: A centralized package for all LLM prompts.

### Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as app.py
    participant Orch as PipelineOrchestrator
    # ... (rest of diagram is the same)
    participant PptProc as PowerPointProcessor
    participant Builder as PresentationBuilder

    UI->>+Orch: Process Inputs
    Orch-->>-UI: Returns Refined Content
    
    UI->>+PptProc: 1. process(content)
    PptProc-->>-UI: Returns Presentation XML
    
    UI->>+Builder: 2. build(xml)
    Builder-->>-UI: Returns path to .pptx file
```

## 2. Implemented Feature: SmartArt Generation

The application now fully supports the generation of slides with editable SmartArt graphics.

**Goal**: To dynamically create slides that use custom, predefined SmartArt layouts based on the AI's analysis of the content.

**How It Works**:
1.  **AI Layout Selection**: The `PowerPointProcessor` analyzes the content for each slide and selects an appropriate visual layout from a list of available options (e.g., `SimpleText`, `ProcessLayout`). This decision is embedded in the final XML it produces.
2.  **Dynamic Layout Loading**: The `PresentationBuilder` reads the layout type from the XML. It then searches the chosen theme's **Slide Master** for a layout with that specific name.
3.  **SmartArt Population**: If a matching custom layout is found, the builder creates a slide based on it and populates the shapes, including the nodes of the SmartArt graphic, with the content points from the XML.

### **How to Create and Use Custom SmartArt Layouts**

To use this feature, you must add custom layouts to your theme files (`Designs/Design-*.pptx`).

1.  **Open a Theme File**: Open a file like `Designs/Design-1.pptx` in PowerPoint.
2.  **Open Slide Master**: Go to the **View** tab and click on **Slide Master**.
3.  **Insert a New Layout**: In the left pane, right-click and select **Insert Layout**.
4.  **Rename the Layout**: Right-click the new layout and select **Rename Layout**. Give it a descriptive, single-word name that the AI can understand, for example:
    *   `ProcessLayout`
    *   `CycleLayout`
    *   `HierarchyLayout`
5.  **Insert a SmartArt Placeholder**:
    *   Click **Insert Placeholder** from the Slide Master tab.
    *   Select **SmartArt**.
    *   Draw the placeholder on the slide where you want the graphic to appear.
6.  **Format the SmartArt**: While the placeholder is selected, go to the **SmartArt Design** tab, choose the graphic you want (e.g., a Basic Process diagram), and format it as desired.
7.  **Save the File**: Close the Slide Master view and save the `.pptx` file.

Now, when the AI selects `ProcessLayout`, the application will automatically find and use your custom-designed slide.
