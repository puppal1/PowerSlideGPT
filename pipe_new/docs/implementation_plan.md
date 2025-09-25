# PowerSlideGPT C# Integration – Implementation Plan

*[2025-09-25 21:18] Detailed implementation roadmap for C# PowerPoint automation pipeline*

## Milestone Overview

| Phase | Sprint Window | Key Outcomes | Status |
|-------|---------------|--------------|--------|
| **Phase 1** – Catalog Foundations | Week 1 | Layout extractor CLI, initial catalog, extractor tests | 🟡 In Progress |
| **Phase 2** – Prompt Integration | Week 2 | Prompt/schema updates, validators upgraded | ⏳ Pending |
| **Phase 3** – Renderer Delivery | Week 3 | C# slide generator CLI, Streamlit integration | ⏳ Pending |
| **Phase 4** – QA & Deploy | Week 4 | Regression suite, deployment runbook, monitoring | ⏳ Pending |
| **Phase 5** – Office-JS Editor | Week 5 | Task pane add-in, placeholder editing | ⏳ Pending |

## Detailed Task Breakdown

### Phase 1 – Catalog Foundations (Week 1)

#### Core Development
- [ ] **Scaffold `DesignCatalogExtractor` C# project**
  - Create .NET 8.0 console application
  - Add DocumentFormat.OpenXml, System.Text.Json, and Serilog dependencies
  - Set up project structure and build configuration

- [ ] **Scaffold `LayoutCatalogExtractor` C# project**
  - Create .NET 8.0 console application
  - Add DocumentFormat.OpenXml and System.Text.Json dependencies
  - Set up project structure and build configuration

- [ ] **Implement design catalog extraction**
  - Parse PowerPoint files using OpenXML SDK
  - Extract template metadata, color schemes, and design characteristics
  - Determine SmartArt compatibility and recommendations
  - Generate design classification and categorization

- [ ] **Implement layout catalog extraction**
  - Extract slide master and custom layout information
  - Capture placeholder names, types, positions, and dimensions
  - Identify SmartArt-compatible layouts
  - Generate layout type classifications

- [ ] **Support command-line options and JSON serialization**
  - Implement CLI argument parsing (`--templates-path`, `--output`, `--annot`)
  - Add Serilog logging for debugging and monitoring
  - Generate structured JSON output with version metadata

- [ ] **Produce baseline catalogs**
  - Scan existing `Designs/` folder
  - Generate `design_catalog.json` with template metadata and color schemes
  - Generate `layout_catalog.json` with all available layouts
  - Commit both catalogs to repository for version control

#### Testing & Validation
- [ ] **Unit tests for both extractors (xUnit)**
  - Test with sample PowerPoint files
  - Validate JSON schema compliance for both catalogs
  - Verify design metadata extraction accuracy
  - Verify placeholder extraction accuracy

### Phase 2 – Prompt Integration (Week 2)

#### Python-C# Integration Layer
- [ ] **Create C# Integration Module (`csharp_integration.py`)**
  - Implement subprocess calls to C# catalog extractors
  - Add error handling and logging for C# tool execution
  - Create wrapper functions for design and layout catalog generation
  - Add caching mechanism to avoid repeated catalog extraction

- [ ] **Implement C# Tool Execution Functions**
  - `execute_csharp_tool(tool_path, args, timeout=30)` - Generic subprocess wrapper
  - `extract_design_catalog(designs_path)` - Call DesignCatalogExtractor.exe
  - `extract_layout_catalog(designs_path)` - Call LayoutCatalogExtractor.exe
  - `render_presentation(json_input, output_path, template_path=None)` - Call SlideRenderer.Cli.exe

- [ ] **Add Integration Error Handling**
  - Handle C# tool not found errors
  - Implement timeout and retry logic
  - Add fallback to cached catalogs when extraction fails
  - Provide user-friendly error messages for common issues

- [ ] **Extend `TemplateContextGenerator`**
  - Load both design and layout catalogs from JSON files
  - Call C# extractors if catalogs are missing or outdated
  - Expose per-design metadata, color schemes, and layout snippets
  - Integrate with existing template selection logic

- [ ] **Update `EnhancedPromptBuilder`**
  - Add design context injection (colors, characteristics, SmartArt compatibility)
  - Add layout_binding instructions to prompts
  - Include placeholder mapping examples
  - Update JSON schema examples with new fields

- [ ] **Upgrade validators**
  - Extend `content_validator` for placeholder usage validation
  - Update `layout_validator` for bullet alignment checks
  - Add schema compliance validation

#### UI Updates
- [ ] **Update Streamlit interface**
  - Display layout_binding information for developer review
  - Show placeholder mapping in debug sections
  - Add validation status indicators

### Phase 3 – Renderer Delivery (Week 3)

#### Python-C# Integration
- [ ] **Create C# Tool Execution Module**
  - Implement `execute_csharp_tool()` function for subprocess management
  - Add timeout handling and error recovery
  - Create tool-specific wrappers (extract_catalogs, render_presentation)
  - Add logging and debugging information for C# tool calls

#### C# Renderer Development
- [ ] **Implement `SlideRenderer` C# CLI**
  - Load LLM JSON input
  - Open PowerPoint template files
  - Add slides with resolved custom layouts
  - Populate placeholders with content

- [ ] **Add advanced features**
  - Comprehensive logging and error handling
  - Optional PDF export capability
  - SmartArt insertion support
  - Color and styling application

#### Streamlit Integration
- [ ] **Integrate with Python UI**
  - Implement subprocess calls to C# SlideRenderer.Cli
  - Add REST API option for remote rendering via SlideRenderer.Service
  - Expose download links for generated PPTX files
  - Handle rendering errors gracefully
  - Add progress indicators for C# tool execution

- [ ] **Create C# Tool Execution Module**
  - Implement `execute_csharp_tool()` function for subprocess management
  - Add timeout handling and error recovery
  - Create tool-specific wrappers (extract_catalogs, render_presentation)
  - Add logging and debugging information for C# tool calls

- [ ] **Integrate C# Tools with Streamlit UI**
  - Add "Generate Catalogs" button to extract design and layout catalogs
  - Add "Render PPTX" button to generate PowerPoint from LLM JSON
  - Display progress indicators during C# tool execution
  - Show C# tool output and error messages in UI
  - Add download links for generated catalogs and PPTX files

#### Documentation
- [ ] **Create comprehensive documentation**
  - CLI usage guide with examples
  - Sample invocation scripts
  - Troubleshooting guide

### Phase 4 – QA & Deployment (Week 4)

#### Testing & Quality Assurance
- [ ] **Build regression suite**
  - Generate sample decks across all layout categories
  - Compare expected vs. actual placeholder coverage
  - Validate SmartArt rendering accuracy
  - Test edge cases and error conditions

- [ ] **Performance testing**
  - Load-test C# renderer with concurrent requests
  - Measure rendering time and memory usage
  - Optimize for production workloads

#### Deployment & Operations
- [ ] **Prepare deployment runbook**
  - Service account setup procedures
  - DCOM configuration for unattended automation
  - Monitoring and alerting setup
  - Backup and recovery procedures

- [ ] **Create CI/CD workflows**
  - Automated catalog regeneration on template updates
  - Build and deployment pipelines
  - Integration testing automation

### Phase 5 – Office-JS Editing Tool (Week 5)

#### Add-in Development
- [ ] **Scaffold Office-JS Task Pane add-in**
  - Use Yeoman generator for Office add-ins
  - Set up TypeScript + React development environment
  - Configure build and packaging tools

- [ ] **Implement placeholder editor**
  - Load `layout_binding` from generated JSON
  - Create UI for editing placeholder content
  - Add validation against layout catalog
  - Implement real-time preview

- [ ] **Add advanced features**
  - Apply changes to active slide
  - JSON diffing for version control
  - Export modified content back to pipeline
  - Undo/redo functionality

#### Publishing & Distribution
- [ ] **Package and publish add-in**
  - Create deployment package
  - Publish to tenant catalog
  - Document installation procedures
  - Provide user training materials

## Resource & Ownership Matrix

| Area | Owner | Skills Required | Notes |
|------|-------|-----------------|-------|
| **Design Catalog Extractor** | C# Engineer | Office automation, OpenXML SDK, color theory | Requires PowerPoint and design knowledge |
| **Layout Catalog Extractor** | C# Engineer | Office automation, OpenXML SDK | Requires deep PowerPoint knowledge |
| **Python-C# Integration** | Python Engineer | Subprocess management, error handling | Bridge between Python UI and C# tools |
| **Prompt Updates** | Python Engineer | LLM prompt engineering, JSON schema | Sync with LLM prompt design |
| **Validators & UI** | Python Engineer | Streamlit, validation logic | Update tests and UI views |
| **Renderer** | C# Engineer | PowerPoint Interop, COM automation | Focus on edge cases and reliability |
| **QA/Automation** | QA Lead | Testing frameworks, CI/CD | Regression scripts and monitoring |

## Dependencies & Prerequisites

### Technical Dependencies
- [ ] **Corporate policy** permitting Office automation on server
- [ ] **Access to latest template files** (`Designs/` folder)
- [ ] **LLM context window** sufficient for layout snippet injection
- [ ] **Windows environment** with PowerPoint installed
- [ ] **.NET 8.0 runtime** and development tools
- [ ] **Python subprocess** capability for C# tool execution
- [ ] **File system permissions** for C# tool output and temporary files

### External Dependencies
- [ ] **Office PIA** (Primary Interop Assemblies) installation
- [ ] **DCOM configuration** for unattended automation
- [ ] **Service account** with appropriate permissions
- [ ] **Network access** for template file retrieval

## Success Criteria

### Functional Requirements
- [ ] **LLM output** references valid `layout_binding` placeholders from catalog
- [ ] **C# renderer** produces decks matching design intent with SmartArt/placeholder fidelity
- [ ] **Automation runs unattended** (no modal dialogs) with comprehensive retry logging
- [ ] **Performance targets** met (sub-30 second rendering for typical presentations)

### Quality Metrics
- [ ] **95%+ placeholder accuracy** in generated presentations
- [ ] **Zero manual intervention** required for standard use cases
- [ ] **Comprehensive error handling** with actionable error messages
- [ ] **Full test coverage** for critical rendering paths

## Python-C# Integration Architecture

### Integration Flow
```
Python UI (Streamlit) 
    ↓
C# Integration Module (csharp_integration.py)
    ↓
Subprocess Calls to C# Tools
    ↓
C# Catalog Extractors → JSON Catalogs
C# Slide Renderer → PPTX Files
    ↓
Python UI displays results
```

### Key Integration Components

#### 1. C# Integration Module (`csharp_integration.py`)
```python
class CSharpIntegration:
    def extract_design_catalog(self, designs_path: str) -> dict
    def extract_layout_catalog(self, designs_path: str) -> dict
    def render_presentation(self, json_input: dict, output_path: str) -> bool
    def execute_csharp_tool(self, tool_path: str, args: list) -> subprocess.Result
```

#### 2. Tool Execution Wrappers
- **Design Catalog Extraction**: `DesignCatalogExtractor.exe --templates-path ./Designs --output design_catalog.json`
- **Layout Catalog Extraction**: `LayoutCatalogExtractor.exe --templates-path ./Designs --output layout_catalog.json --annot`
- **Presentation Rendering**: `SlideRenderer.Cli.exe input.json output.pptx [template.pptx]`

#### 3. Error Handling & Fallbacks
- **C# Tool Unavailable**: Fall back to mock data or cached catalogs
- **Office Not Installed**: Provide clear error messages and alternative workflows
- **Permission Issues**: Guide user through DCOM configuration
- **Timeout Handling**: Implement retry logic with exponential backoff

#### 4. Caching Strategy
- **Catalog Caching**: Cache extracted catalogs for 24 hours or until template files change
- **File Monitoring**: Watch for changes in `Designs/` folder to invalidate cache
- **Version Tracking**: Include catalog version in cache keys

## Risk Management

### High-Risk Items
- **Office automation stability** - Mitigate with robust error handling and retry logic
- **LLM schema compliance** - Implement strict validation and repair mechanisms
- **Performance under load** - Design for horizontal scaling and caching
- **C# tool execution failures** - Implement comprehensive fallback mechanisms

### Open Questions

#### Technical Decisions
- [ ] **Headless fallback**: Do we need Open XML fallback for environments without Office?
- [ ] **Asset management**: How do we inject icon assets referenced in prompts (local vs. remote storage)?
- [ ] **Version control**: Should we version the layout catalog alongside templates (semantic versioning)?
- [ ] **C# tool execution**: Should we use subprocess calls or REST API for C# tool integration?
- [ ] **Catalog caching**: How long should we cache extracted catalogs before regeneration?
- [ ] **Error handling**: What fallback behavior when C# tools fail or are unavailable?

#### Business Decisions
- [ ] **Deployment scope**: Which environments need C# rendering capability?
- [ ] **User training**: What level of training is needed for the Office-JS add-in?
- [ ] **Support model**: How do we handle Office version updates and compatibility issues?