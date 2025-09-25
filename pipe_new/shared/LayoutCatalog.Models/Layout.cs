using System.Text.Json.Serialization;

namespace LayoutCatalog.Models;

/// <summary>
/// [2025-09-25 21:18] Represents a PowerPoint slide layout with placeholders
/// </summary>
public class Layout
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("type")]
    public string Type { get; set; } = string.Empty;

    [JsonPropertyName("placeholders")]
    public List<Placeholder> Placeholders { get; set; } = new();

    [JsonPropertyName("smart_art_compatible")]
    public bool SmartArtCompatible { get; set; } = false;

    [JsonPropertyName("column_count")]
    public int ColumnCount { get; set; } = 1;
}
