# PowerSlideGPT - New Template-Aware Pipe System

**Created:** 2025-01-11 17:58:00  
**Status:** ✅ READY FOR USE

## Overview

The new template-aware pipe system is an enhanced version of PowerSlideGPT that provides:

- **Template-Aware Content Generation**: LLM generates content specifically optimized for chosen templates
- **Enhanced Prompt Building**: Context-rich prompts that include template design elements
- **Advanced Validation**: Content and layout validation with automatic repair
- **Flexible Architecture**: Modular design that can work with or without the original system

## System Architecture

```
PowerSlideGPT/
├── pipe_new/                    # New template-aware system
│   ├── llm/                     # LLM components
│   │   ├── template_aware_llm.py
│   │   └── enhanced_prompt_builder.py
│   ├── template/                # Template components
│   │   └── context_generator.py
│   ├── validation/              # Validation components
│   │   ├── content_validator.py
│   │   └── layout_validator.py
│   └── core/                    # Core components
│       └── presentation_builder.py
├── app_new.py                   # New Streamlit UI
├── test_new_pipe.py            # Test script
└── run_new_ui.py               # Launcher script
```

## Key Features

### 1. Template-Aware LLM (`TemplateAwareLLM`)
- Connects to Ollama for real LLM inference
- Falls back to mock implementation for testing
- Generates content optimized for specific templates
- Handles JSON parsing and error recovery

### 2. Enhanced Prompt Builder (`EnhancedPromptBuilder`)
- Builds context-rich prompts with template information
- Includes design elements, color schemes, and constraints
- Adapts prompts based on template requirements
- Provides fallback prompts for error cases

### 3. Template Context Generator (`TemplateContextGenerator`)
- Manages template configurations
- Provides template-specific context for prompts
- Supports custom template additions
- Includes design elements and constraints

### 4. Content Validator (`ContentValidator`)
- Validates generated content structure
- Checks required fields and data types
- Provides automatic content repair
- Generates fallback content for errors

### 5. Layout Validator (`LayoutValidator`)
- Validates layout consistency
- Suggests layout improvements
- Determines optimal layouts for content
- Ensures template compatibility

### 6. Presentation Builder (`PresentationBuilder`)
- Converts template-aware content to original format
- Integrates with original pipe system
- Provides mock presentation generation
- Handles template mapping and conversion

## Available Templates

### 1. Blue Technical (`blue_technical`)
- **Layouts**: content, two_column, title_slide
- **Design**: Blue sidebar with accent colors
- **Colors**: #2E86AB, #A23B72, #F18F01
- **Best for**: Technical presentations, professional content

### 2. Clean Blue (`clean_blue`)
- **Layouts**: content, two_column, three_column, title_slide
- **Design**: Clean, minimal design
- **Colors**: #1E3A8A, #3B82F6, #60A5FA
- **Best for**: Business presentations, clean layouts

### 3. Default (`default`)
- **Layouts**: content, two_column, title_slide
- **Design**: Standard presentation style
- **Colors**: #333333, #666666, #999999
- **Best for**: General presentations, compatibility

## Usage

### 1. Running the New UI

```bash
# Navigate to PowerSlideGPT directory
cd PowerSlideGPT

# Run the launcher script
python run_new_ui.py

# Or run directly with streamlit
streamlit run app_new.py --server.port 8502
```

### 2. Testing the System

```bash
# Run the test script
python test_new_pipe.py
```

### 3. Programmatic Usage

```python
from pipe_new import TemplateAwareLLM, EnhancedPromptBuilder, TemplateContextGenerator

# Initialize components
llm = TemplateAwareLLM('mistral:7b')
prompt_builder = EnhancedPromptBuilder()
context_generator = TemplateContextGenerator()

# Get template context
template_context = context_generator.get_template_context('blue_technical')

# Build enhanced prompt
enhanced_prompt = prompt_builder.build_prompt(
    "Your content here", 
    template_context, 
    3
)

# Generate content
content = llm.generate_content(enhanced_prompt)

# Build presentation
from pipe_new import PresentationBuilder
builder = PresentationBuilder('mistral:7b')
presentation_path = builder.build_presentation(content, 'blue_technical')
```

## JSON Structure

### Template-Aware Content Format
```json
{
  "slides": [
    {
      "title": "Slide Title",
      "content": "• Bullet point 1\n• Bullet point 2",
      "layout": "content",
      "notes": "Speaker notes"
    }
  ],
  "template_aware": true,
  "generated_by": "template_aware_llm"
}
```

### Converted Original Format
```json
{
  "presentation_title": "Generated Presentation",
  "slides": [
    {
      "id": 1,
      "title": "Slide Title",
      "layout": "single_column",
      "columns": [
        {
          "content": ["• Bullet point 1\n• Bullet point 2"]
        }
      ],
      "speaker_notes": "Speaker notes"
    }
  ]
}
```

## Configuration

### Adding Custom Templates

```python
from pipe_new import TemplateContextGenerator

context_generator = TemplateContextGenerator()

custom_config = {
    'template_name': 'my_custom_template',
    'available_layouts': ['content', 'two_column'],
    'design_elements': {
        'blue_sidebar': False,
        'accent_colors': ['#FF0000', '#00FF00']
    },
    'positioning_rules': [
        'Use custom positioning rules',
        'Follow specific guidelines'
    ],
    'color_scheme': {
        'primary': '#FF0000',
        'secondary': '#00FF00'
    },
    'constraints': [
        'Custom constraints',
        'Specific limitations'
    ],
    'total_slides': 5
}

context_generator.add_custom_template('my_custom', custom_config)
```

## Integration with Original System

The new system is designed to work alongside the original PowerSlideGPT system:

1. **Independent Operation**: Can run completely independently
2. **Format Conversion**: Converts its format to work with original system
3. **Fallback Support**: Falls back to mock implementation when original system unavailable
4. **Template Mapping**: Maps new template names to original template names

## Error Handling

The system includes comprehensive error handling:

- **LLM Connection Errors**: Falls back to mock implementation
- **Content Validation Errors**: Automatically repairs invalid content
- **Layout Validation Errors**: Suggests improvements and repairs
- **Template Errors**: Falls back to default template
- **File System Errors**: Creates necessary directories and handles permissions

## Performance

- **Mock Mode**: Instant response for testing
- **LLM Mode**: Depends on Ollama model performance
- **Validation**: Fast validation with minimal overhead
- **Conversion**: Efficient format conversion

## Troubleshooting

### Common Issues

1. **OllamaConnector not found**
   - Solution: System will use mock implementation
   - To fix: Ensure LLMInterface is properly configured

2. **Template context errors**
   - Solution: System falls back to default template
   - To fix: Check template configuration

3. **Content validation failures**
   - Solution: System automatically repairs content
   - To fix: Check content structure and required fields

4. **Presentation generation failures**
   - Solution: System creates mock presentation
   - To fix: Check original pipe system integration

## Future Enhancements

- [ ] Real-time template preview
- [ ] Advanced layout optimization
- [ ] Custom template creation UI
- [ ] Enhanced validation rules
- [ ] Performance optimization
- [ ] Multi-language support

## Support

For issues or questions:
1. Check the test script output
2. Review error logs
3. Verify template configurations
4. Test with mock implementation first

---

**System Status:** ✅ Ready for PPT generation  
**Last Updated:** 2025-01-11 17:58:00
