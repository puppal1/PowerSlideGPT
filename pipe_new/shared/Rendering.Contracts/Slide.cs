using System.Text.Json.Serialization;

namespace Rendering.Contracts;

/// <summary>
/// [2025-09-25 21:18] Represents a slide with layout binding information for C# rendering
/// </summary>
public class Slide
{
    [JsonPropertyName("title")]
    public string Title { get; set; } = string.Empty;

    [JsonPropertyName("layout")]
    public string Layout { get; set; } = string.Empty;

    [JsonPropertyName("smart_art_type")]
    public string SmartArtType { get; set; } = string.Empty;

    [JsonPropertyName("smart_art_layout")]
    public string SmartArtLayout { get; set; } = string.Empty;

    [JsonPropertyName("title_color")]
    public string TitleColor { get; set; } = "#2E86AB";

    [JsonPropertyName("content_color")]
    public string ContentColor { get; set; } = "#333333";

    [JsonPropertyName("background_color")]
    public string BackgroundColor { get; set; } = "#FFFFFF";

    [JsonPropertyName("accent_color")]
    public string AccentColor { get; set; } = "#A23B72";

    [JsonPropertyName("slide_number")]
    public int SlideNumber { get; set; }

    [JsonPropertyName("template_aware")]
    public bool TemplateAware { get; set; } = true;

    [JsonPropertyName("content")]
    public string Content { get; set; } = string.Empty;

    [JsonPropertyName("layout_info")]
    public LayoutInfo LayoutInfo { get; set; } = new();

    [JsonPropertyName("column_info")]
    public ColumnInfo ColumnInfo { get; set; } = new();
}

public class LayoutInfo
{
    [JsonPropertyName("total_columns")]
    public int TotalColumns { get; set; }

    [JsonPropertyName("columns")]
    public List<Column> Columns { get; set; } = new();

    [JsonPropertyName("visual_guidance")]
    public string VisualGuidance { get; set; } = string.Empty;
}

public class Column
{
    [JsonPropertyName("id")]
    public int Id { get; set; }

    [JsonPropertyName("label")]
    public string Label { get; set; } = string.Empty;

    [JsonPropertyName("bullets")]
    public List<string> Bullets { get; set; } = new();

    [JsonPropertyName("visuals")]
    public Visuals? Visuals { get; set; }
}

public class Visuals
{
    [JsonPropertyName("icon")]
    public string Icon { get; set; } = string.Empty;

    [JsonPropertyName("accent_color")]
    public string AccentColor { get; set; } = string.Empty;
}

public class ColumnInfo
{
    [JsonPropertyName("total_bullets")]
    public int TotalBullets { get; set; }

    [JsonPropertyName("estimated_columns")]
    public int EstimatedColumns { get; set; }

    [JsonPropertyName("content_length")]
    public int ContentLength { get; set; }

    [JsonPropertyName("has_balanced_content")]
    public bool HasBalancedContent { get; set; }
}
