using System.Text.Json.Serialization;

namespace LayoutCatalog.Models;

/// <summary>
/// [2025-09-25 21:25] Represents a complete design catalog with template metadata and characteristics
/// </summary>
public class DesignCatalog
{
    [JsonPropertyName("extracted_at")]
    public DateTime ExtractedAt { get; set; } = DateTime.UtcNow;

    [JsonPropertyName("version")]
    public string Version { get; set; } = "1.0";

    [JsonPropertyName("total_designs")]
    public int TotalDesigns { get; set; }

    [JsonPropertyName("designs")]
    public List<DesignTemplate> Designs { get; set; } = new();

    [JsonPropertyName("color_schemes")]
    public List<ColorScheme> ColorSchemes { get; set; } = new();

    [JsonPropertyName("layout_categories")]
    public List<LayoutCategory> LayoutCategories { get; set; } = new();
}

/// <summary>
/// [2025-09-25 21:25] Represents a complete design template with metadata and characteristics
/// </summary>
public class DesignTemplate
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("file_path")]
    public string FilePath { get; set; } = string.Empty;

    [JsonPropertyName("display_name")]
    public string DisplayName { get; set; } = string.Empty;

    [JsonPropertyName("description")]
    public string Description { get; set; } = string.Empty;

    [JsonPropertyName("category")]
    public string Category { get; set; } = string.Empty;

    [JsonPropertyName("color_scheme")]
    public ColorScheme ColorScheme { get; set; } = new();

    [JsonPropertyName("layouts")]
    public List<Layout> Layouts { get; set; } = new();

    [JsonPropertyName("smart_art_compatibility")]
    public SmartArtCompatibility SmartArtCompatibility { get; set; } = new();

    [JsonPropertyName("design_characteristics")]
    public DesignCharacteristics DesignCharacteristics { get; set; } = new();

    [JsonPropertyName("extracted_at")]
    public DateTime ExtractedAt { get; set; } = DateTime.UtcNow;
}

/// <summary>
/// [2025-09-25 21:25] Represents color scheme information for a design template
/// </summary>
public class ColorScheme
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("primary_color")]
    public string PrimaryColor { get; set; } = string.Empty;

    [JsonPropertyName("secondary_color")]
    public string SecondaryColor { get; set; } = string.Empty;

    [JsonPropertyName("accent_color")]
    public string AccentColor { get; set; } = string.Empty;

    [JsonPropertyName("background_color")]
    public string BackgroundColor { get; set; } = string.Empty;

    [JsonPropertyName("text_color")]
    public string TextColor { get; set; } = string.Empty;

    [JsonPropertyName("color_palette")]
    public List<string> ColorPalette { get; set; } = new();
}

/// <summary>
/// [2025-09-25 21:25] Represents SmartArt compatibility information
/// </summary>
public class SmartArtCompatibility
{
    [JsonPropertyName("supports_smart_art")]
    public bool SupportsSmartArt { get; set; } = false;

    [JsonPropertyName("recommended_smart_art_types")]
    public List<string> RecommendedSmartArtTypes { get; set; } = new();

    [JsonPropertyName("layout_compatibility")]
    public Dictionary<string, List<string>> LayoutCompatibility { get; set; } = new();
}

/// <summary>
/// [2025-09-25 21:25] Represents design characteristics and metadata
/// </summary>
public class DesignCharacteristics
{
    [JsonPropertyName("style")]
    public string Style { get; set; } = string.Empty;

    [JsonPropertyName("formality")]
    public string Formality { get; set; } = string.Empty;

    [JsonPropertyName("target_audience")]
    public List<string> TargetAudience { get; set; } = new();

    [JsonPropertyName("use_cases")]
    public List<string> UseCases { get; set; } = new();

    [JsonPropertyName("complexity")]
    public string Complexity { get; set; } = string.Empty;

    [JsonPropertyName("visual_elements")]
    public List<string> VisualElements { get; set; } = new();
}

/// <summary>
/// [2025-09-25 21:25] Represents layout categories for organization
/// </summary>
public class LayoutCategory
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("description")]
    public string Description { get; set; } = string.Empty;

    [JsonPropertyName("layout_types")]
    public List<string> LayoutTypes { get; set; } = new();

    [JsonPropertyName("use_cases")]
    public List<string> UseCases { get; set; } = new();
}
