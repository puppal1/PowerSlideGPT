using System.Text.Json;
using DocumentFormat.OpenXml.Packaging;
using DocumentFormat.OpenXml.Presentation;
using LayoutCatalog.Models;

namespace LayoutCatalogExtractor;

/// <summary>
/// [2025-09-25 21:18] CLI tool to extract layout information from PowerPoint templates
/// </summary>
class Program
{
    static async Task<int> Main(string[] args)
    {
        try
        {
            var designsPath = args.Length > 0 ? args[0] : "../../Designs";
            var outputPath = args.Length > 1 ? args[1] : "layout_catalog.json";

            Console.WriteLine($"[2025-09-25 21:18] Extracting layouts from: {designsPath}");
            Console.WriteLine($"[2025-09-25 21:18] Output file: {outputPath}");

            var designs = new List<Design>();

            if (Directory.Exists(designsPath))
            {
                var pptxFiles = Directory.GetFiles(designsPath, "*.pptx");
                Console.WriteLine($"[2025-09-25 21:18] Found {pptxFiles.Length} PowerPoint files");

                foreach (var file in pptxFiles)
                {
                    var design = await ExtractDesignFromFile(file);
                    if (design != null)
                    {
                        designs.Add(design);
                        Console.WriteLine($"[2025-09-25 21:18] Extracted {design.Layouts.Count} layouts from {design.Name}");
                    }
                }
            }
            else
            {
                Console.WriteLine($"[2025-09-25 21:18] Directory not found: {designsPath}");
                return 1;
            }

            var catalog = new
            {
                extracted_at = DateTime.UtcNow,
                total_designs = designs.Count,
                designs = designs
            };

            var json = JsonSerializer.Serialize(catalog, new JsonSerializerOptions
            {
                WriteIndented = true
            });

            await File.WriteAllTextAsync(outputPath, json);
            Console.WriteLine($"[2025-09-25 21:18] Layout catalog saved to: {outputPath}");

            return 0;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error: {ex.Message}");
            return 1;
        }
    }

    static async Task<Design?> ExtractDesignFromFile(string filePath)
    {
        try
        {
            var fileName = Path.GetFileNameWithoutExtension(filePath);
            var design = new Design
            {
                Name = fileName,
                FilePath = filePath,
                ExtractedAt = DateTime.UtcNow
            };

            using var document = PresentationDocument.Open(filePath, false);
            var presentationPart = document.PresentationPart;
            var slideMasterParts = presentationPart?.SlideMasterParts;

            if (slideMasterParts != null)
            {
                foreach (var slideMasterPart in slideMasterParts)
                {
                    var slideLayoutParts = slideMasterPart.SlideLayoutParts;
                    foreach (var slideLayoutPart in slideLayoutParts)
                    {
                        var layout = ExtractLayoutFromSlideLayoutPart(slideLayoutPart);
                        if (layout != null)
                        {
                            design.Layouts.Add(layout);
                        }
                    }
                }
            }

            return design;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error extracting from {filePath}: {ex.Message}");
            return null;
        }
    }

    static Layout? ExtractLayoutFromSlideLayoutPart(SlideLayoutPart slideLayoutPart)
    {
        try
        {
            var slideLayout = slideLayoutPart.SlideLayout;
            var layout = new Layout
            {
                Name = slideLayout?.Name?.Value ?? "Unknown",
                Type = DetermineLayoutType(slideLayout),
                SmartArtCompatible = IsSmartArtCompatible(slideLayout),
                ColumnCount = CountColumns(slideLayout)
            };

            // Extract placeholders
            var placeholders = slideLayout?.Descendants<DocumentFormat.OpenXml.Presentation.PlaceholderShape>();
            if (placeholders != null)
            {
                foreach (var placeholder in placeholders)
                {
                    var placeholderInfo = new Placeholder
                    {
                        Id = placeholder.Index?.Value ?? 0,
                        Type = placeholder.Type?.Value?.ToString() ?? "Unknown",
                        Name = placeholder.Name?.Value ?? "Unknown",
                        ContentType = DetermineContentType(placeholder)
                    };

                    layout.Placeholders.Add(placeholderInfo);
                }
            }

            return layout;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error extracting layout: {ex.Message}");
            return null;
        }
    }

    static string DetermineLayoutType(SlideLayout? slideLayout)
    {
        // [2025-09-25 21:18] Basic layout type determination logic
        var name = slideLayout?.Name?.Value?.ToLower() ?? "";
        
        if (name.Contains("title")) return "title_slide";
        if (name.Contains("content")) return "content";
        if (name.Contains("two") || name.Contains("2")) return "two_column";
        if (name.Contains("three") || name.Contains("3")) return "three_column";
        
        return "content";
    }

    static bool IsSmartArtCompatible(SlideLayout? slideLayout)
    {
        // [2025-09-25 21:18] Determine if layout supports SmartArt
        var name = slideLayout?.Name?.Value?.ToLower() ?? "";
        return name.Contains("content") || name.Contains("column");
    }

    static int CountColumns(SlideLayout? slideLayout)
    {
        // [2025-09-25 21:18] Count content placeholders to estimate columns
        var contentPlaceholders = slideLayout?.Descendants<DocumentFormat.OpenXml.Presentation.PlaceholderShape>()
            .Where(p => p.Type?.Value?.ToString()?.Contains("body") == true)
            .Count() ?? 1;
        
        return Math.Min(contentPlaceholders, 3);
    }

    static string DetermineContentType(DocumentFormat.OpenXml.Presentation.PlaceholderShape placeholder)
    {
        var type = placeholder.Type?.Value?.ToString()?.ToLower() ?? "";
        
        if (type.Contains("title")) return "title";
        if (type.Contains("body") || type.Contains("content")) return "content";
        if (type.Contains("object")) return "object";
        
        return "text";
    }
}
