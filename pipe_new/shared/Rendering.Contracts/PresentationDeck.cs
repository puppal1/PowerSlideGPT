using System.Text.Json.Serialization;

namespace Rendering.Contracts;

/// <summary>
/// [2025-09-25 21:18] Represents a complete presentation deck for C# rendering
/// </summary>
public class PresentationDeck
{
    [JsonPropertyName("slides")]
    public List<Slide> Slides { get; set; } = new();

    [JsonPropertyName("template_aware")]
    public bool TemplateAware { get; set; } = true;

    [JsonPropertyName("generated_by")]
    public string GeneratedBy { get; set; } = "template_aware_llm";

    [JsonPropertyName("template_info")]
    public TemplateInfo TemplateInfo { get; set; } = new();

    [JsonPropertyName("processing_info")]
    public ProcessingInfo ProcessingInfo { get; set; } = new();

    [JsonPropertyName("layout_binding")]
    public LayoutBinding LayoutBinding { get; set; } = new();
}

public class TemplateInfo
{
    [JsonPropertyName("template_name")]
    public string TemplateName { get; set; } = string.Empty;

    [JsonPropertyName("processed_at")]
    public DateTime ProcessedAt { get; set; } = DateTime.UtcNow;

    [JsonPropertyName("total_slides")]
    public int TotalSlides { get; set; }

    [JsonPropertyName("layouts_used")]
    public List<string> LayoutsUsed { get; set; } = new();
}

public class ProcessingInfo
{
    [JsonPropertyName("system")]
    public string System { get; set; } = "template_aware_pipe";

    [JsonPropertyName("version")]
    public string Version { get; set; } = "1.0";

    [JsonPropertyName("model_used")]
    public string ModelUsed { get; set; } = "mistral:7b";
}

public class LayoutBinding
{
    [JsonPropertyName("template_path")]
    public string TemplatePath { get; set; } = string.Empty;

    [JsonPropertyName("output_path")]
    public string OutputPath { get; set; } = string.Empty;

    [JsonPropertyName("layout_catalog_path")]
    public string LayoutCatalogPath { get; set; } = string.Empty;
}
