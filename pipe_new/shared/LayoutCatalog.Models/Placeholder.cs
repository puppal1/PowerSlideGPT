using System.Text.Json.Serialization;

namespace LayoutCatalog.Models;

/// <summary>
/// [2025-09-25 21:18] Represents a placeholder within a PowerPoint layout
/// </summary>
public class Placeholder
{
    [JsonPropertyName("id")]
    public int Id { get; set; }

    [JsonPropertyName("type")]
    public string Type { get; set; } = string.Empty;

    [JsonPropertyName("name")]
    public string Name { get; set; } = string.Empty;

    [JsonPropertyName("position")]
    public Position Position { get; set; } = new();

    [JsonPropertyName("size")]
    public Size Size { get; set; } = new();

    [JsonPropertyName("content_type")]
    public string ContentType { get; set; } = string.Empty;
}

public class Position
{
    [JsonPropertyName("x")]
    public double X { get; set; }

    [JsonPropertyName("y")]
    public double Y { get; set; }
}

public class Size
{
    [JsonPropertyName("width")]
    public double Width { get; set; }

    [JsonPropertyName("height")]
    public double Height { get; set; }
}
