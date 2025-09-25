# C#-Driven PowerSlideGPT Pipeline Design

*[2025-09-25 21:18] Design document for native C# PowerPoint automation pipeline*

## Overview

Native C# automation replaces python-pptx to guarantee SmartArt support, master layout fidelity, and reliable placeholder mapping.

## Goals & Scope

### Primary Goals
- Replace python-pptx rendering with Microsoft-native automation
- Provide a layout catalog, prompt conditioning, and a rendering runtime
- Ensure SmartArt compatibility and placeholder fidelity

### Non-Goals (v1)
- Cross-platform rendering
- Authoring UI beyond basic edits

## Environment & Toolchain

### System Requirements
- **OS**: Windows 10/11 with PowerPoint installed
- **Framework**: .NET 8.0+
- **Dependencies**: Office PIA, NuGet packages (Interop, System.Text.Json, Serilog)
- **Configuration**: DCOM/registry tuned for unattended automation

## Architecture

```mermaid
graph LR
    A[Layout Catalog Builder<br/>C#] --> B[layout_catalog.json]
    C[Prompt Orchestrator<br/>Python] --> D[Enhanced LLM Prompt]
    B --> C
    D --> E[LLM Response<br/>JSON]
    E --> F[Slide Renderer<br/>C#]
    F --> G[PPTX/PDF Output]
    H[Streamlit UI] --> F
```

### Components
- **Design Catalog Builder (C#)** → emits `design_catalog.json` with template metadata, color schemes, and design characteristics
- **Layout Catalog Builder (C#)** → emits `layout_catalog.json` with individual slide layout details
- **Prompt Orchestrator (Python)** → injects both catalogs into prompts, validates schema
- **Slide Renderer (C#)** → consumes LLM JSON, builds PPTX/PDF
- **Integration** → Streamlit calls C# via CLI/REST; outputs to `generated/`

## Catalog Extraction Toolkit

### Design Catalog Extractor
- **Template Analysis**: Extract design metadata, color schemes, and characteristics
- **SmartArt Compatibility**: Determine which layouts support SmartArt
- **Design Classification**: Categorize templates by style, formality, and use case
- **Color Scheme Extraction**: Extract theme colors and generate color palettes

### Layout Catalog Extractor  
- **Layout Analysis**: Iterate slide masters/custom layouts
- **Placeholder Mapping**: Capture placeholder names, types, ShapeIDs, bounds, bullet support
- **Layout Classification**: Generate semantic annotations for layout types

### JSON Schema
```json
{
  "design_file": "ProcessLayout.pptx",
  "layouts": [
    {
      "layout_name": "Process Flow",
      "placeholders": [
        {
          "id": "Title 1",
          "slot": "title",
          "type": "title",
          "position": {"x": 0, "y": 0},
          "size": {"width": 720, "height": 100}
        }
      ]
    }
  ]
}
```

### CLI Interfaces
```bash
# Extract design catalog (templates, colors, characteristics)
DesignCatalogExtractor --templates-path ./Designs --output design_catalog.json

# Extract layout catalog (individual slide layouts)
LayoutCatalogExtractor --templates-path ./Designs --output layout_catalog.json --annot
```

## Prompt & Schema Integration

### Prompt Enhancement
- **Design Context**: Inject template metadata, color schemes, and design characteristics
- **Layout Context**: Inject selected layout's placeholder map and constraints
- **SmartArt Guidance**: Provide SmartArt compatibility and recommendations
- **Validation**: Forbid invented placeholder IDs and enforce schema compliance

### LLM Output Requirements
- Must return `layout_binding` with `design_file`, `layout_name`, and `placeholders` content
- Keep `content` for UI display
- Validators enforce placeholder alignment

## Rendering Runtime (C#)

### Process Flow
1. **Initialize**: Hidden Interop instance
2. **Template**: Open selected template file
3. **Slides**: `Slides.AddSlide` with resolved `CustomLayout`
4. **Content**: Populate placeholders with LLM content
5. **Styling**: Apply bullets/icons/colors
6. **SmartArt**: Optional SmartArt insertion
7. **Export**: Save PPTX; optional PDF export

## Office-JS Editing Tool

### Features
- Task Pane add-in (React/TypeScript)
- Load `layout_binding` from generated JSON
- Edit placeholders with validation against catalog
- Apply changes to active slide
- Maintain JSON diff for version control

## Implementation Timeline

| Week | Focus | Deliverables |
|------|-------|--------------|
| 1 | Extractor + catalog | Layout extractor, initial catalog |
| 2 | Prompt/schema/validators | Enhanced prompts, validation logic |
| 3 | C# renderer | Slide renderer CLI, Streamlit integration |
| 4 | QA/ops | Testing suite, deployment scripts |
| 5 | Office-JS editor | Task pane add-in prototype |

## Risk Assessment & Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| Office dialogs block automation | High | Configure `DisplayAlerts = PpAlertLevel.ppAlertsNone` |
| LLM output drifts outside schema | Medium | Schema validation + repair, assertive prompt instructions |
| Large catalog overwhelms context | Medium | Inject only selected layout snippet, compress details |
| Office updates break Interop | High | Pin Office version, run smoke tests after updates |

## Deliverables

### Core Components
- [ ] Design catalog extractor (`DesignCatalogExtractor`)
- [ ] Layout catalog extractor (`LayoutCatalogExtractor`)
- [ ] `design_catalog.json` with template metadata and color schemes
- [ ] `layout_catalog.json` with layout details and placeholders
- [ ] Updated prompts/validators with dual catalog integration
- [ ] C# renderer (`SlideRenderer.Cli`)
- [ ] QA scripts and regression suite
- [ ] Office-JS add-in prototype

### Documentation
- [ ] Deployment runbook
- [ ] API documentation
- [ ] Integration guide
- [ ] Troubleshooting guide
## Future Enhancements

### Phase 2 Features
- Office-JS implementation for cross-platform editing
- Dynamic image/icon insertion with Stock Photos API
- Real-time co-authoring via SharePoint/OneDrive integration

### Advanced Capabilities
- Multi-language template support
- Custom theme generation
- Advanced SmartArt manipulation
- Batch processing capabilities

