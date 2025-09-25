using System.Text.Json.Serialization;

namespace LayoutCatalog.Models;

/// <summary>
/// [2025-09-25 21:18] Represents a PowerPoint design template with its layouts
/// </summary>
public class Design
{
    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("file_path")]
    public string FilePath { get; set; } = string.Empty;

    [JsonPropertyName("layouts")]
    public List<Layout> Layouts { get; set; } = new();

    [JsonPropertyName("extracted_at")]
    public DateTime ExtractedAt { get; set; } = DateTime.UtcNow;
}
