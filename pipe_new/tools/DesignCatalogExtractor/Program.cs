using System.Text.Json;
using DocumentFormat.OpenXml.Packaging;
using DocumentFormat.OpenXml.Presentation;
using DocumentFormat.OpenXml.Drawing;
using LayoutCatalog.Models;
using Serilog;

namespace DesignCatalogExtractor;

/// <summary>
/// [2025-09-25 21:25] CLI tool to extract design information from PowerPoint templates
/// </summary>
class Program
{
    static async Task<int> Main(string[] args)
    {
        // Configure logging
        Log.Logger = new LoggerConfiguration()
            .WriteTo.Console()
            .CreateLogger();

        try
        {
            var designsPath = args.Length > 0 ? args[0] : "../../Designs";
            var outputPath = args.Length > 1 ? args[1] : "design_catalog.json";

            Log.Information("[2025-09-25 21:25] Extracting design catalog from: {DesignsPath}", designsPath);
            Log.Information("[2025-09-25 21:25] Output file: {OutputPath}", outputPath);

            var catalog = new DesignCatalog
            {
                ExtractedAt = DateTime.UtcNow,
                Version = "1.0"
            };

            if (Directory.Exists(designsPath))
            {
                var pptxFiles = Directory.GetFiles(designsPath, "*.pptx");
                Log.Information("[2025-09-25 21:25] Found {Count} PowerPoint files", pptxFiles.Length);

                foreach (var file in pptxFiles)
                {
                    var design = await ExtractDesignFromFile(file);
                    if (design != null)
                    {
                        catalog.Designs.Add(design);
                        Log.Information("[2025-09-25 21:25] Extracted design: {Name} with {LayoutCount} layouts", 
                            design.Name, design.Layouts.Count);
                    }
                }

                catalog.TotalDesigns = catalog.Designs.Count;

                // Extract color schemes
                catalog.ColorSchemes = ExtractColorSchemes(catalog.Designs);

                // Extract layout categories
                catalog.LayoutCategories = ExtractLayoutCategories(catalog.Designs);

                Log.Information("[2025-09-25 21:25] Extracted {DesignCount} designs, {ColorCount} color schemes, {CategoryCount} layout categories",
                    catalog.TotalDesigns, catalog.ColorSchemes.Count, catalog.LayoutCategories.Count);
            }
            else
            {
                Log.Error("[2025-09-25 21:25] Directory not found: {DesignsPath}", designsPath);
                return 1;
            }

            // Serialize and save
            var options = new JsonSerializerOptions
            {
                WriteIndented = true,
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            };

            var json = JsonSerializer.Serialize(catalog, options);
            await File.WriteAllTextAsync(outputPath, json);

            Log.Information("[2025-09-25 21:25] Design catalog saved to: {OutputPath}", outputPath);
            return 0;
        }
        catch (Exception ex)
        {
            Log.Error(ex, "[2025-09-25 21:25] Error extracting design catalog");
            return 1;
        }
        finally
        {
            Log.CloseAndFlush();
        }
    }

    static async Task<DesignTemplate?> ExtractDesignFromFile(string filePath)
    {
        try
        {
            var fileName = Path.GetFileNameWithoutExtension(filePath);
            var design = new DesignTemplate
            {
                Name = fileName,
                FilePath = filePath,
                DisplayName = FormatDisplayName(fileName),
                Description = GenerateDescription(fileName),
                Category = DetermineCategory(fileName),
                ExtractedAt = DateTime.UtcNow
            };

            using var document = PresentationDocument.Open(filePath, false);
            var presentationPart = document.PresentationPart;

            if (presentationPart != null)
            {
                // Extract color scheme
                design.ColorScheme = ExtractColorSchemeFromPresentation(presentationPart);

                // Extract layouts
                design.Layouts = await ExtractLayoutsFromPresentation(presentationPart);

                // Determine SmartArt compatibility
                design.SmartArtCompatibility = DetermineSmartArtCompatibility(design.Layouts);

                // Extract design characteristics
                design.DesignCharacteristics = ExtractDesignCharacteristics(design);
            }

            return design;
        }
        catch (Exception ex)
        {
            Log.Error(ex, "[2025-09-25 21:25] Error extracting design from {FilePath}", filePath);
            return null;
        }
    }

    static async Task<List<Layout>> ExtractLayoutsFromPresentation(PresentationPart presentationPart)
    {
        var layouts = new List<Layout>();

        try
        {
            var slideMasterParts = presentationPart.SlideMasterParts;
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
                            layouts.Add(layout);
                        }
                    }
                }
            }
        }
        catch (Exception ex)
        {
            Log.Error(ex, "[2025-09-25 21:25] Error extracting layouts");
        }

        return layouts;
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
            Log.Error(ex, "[2025-09-25 21:25] Error extracting layout");
            return null;
        }
    }

    static ColorScheme ExtractColorSchemeFromPresentation(PresentationPart presentationPart)
    {
        var colorScheme = new ColorScheme();

        try
        {
            // Extract theme colors from slide master
            var slideMasterParts = presentationPart.SlideMasterParts;
            if (slideMasterParts?.Any() == true)
            {
                var slideMasterPart = slideMasterParts.First();
                var themePart = slideMasterPart.ThemePart;
                
                if (themePart?.Theme?.ThemeElements?.ColorScheme != null)
                {
                    var themeColors = themePart.Theme.ThemeElements.ColorScheme;
                    
                    colorScheme.PrimaryColor = ExtractColorValue(themeColors.Accent1);
                    colorScheme.SecondaryColor = ExtractColorValue(themeColors.Accent2);
                    colorScheme.AccentColor = ExtractColorValue(themeColors.Accent3);
                    colorScheme.BackgroundColor = ExtractColorValue(themeColors.Background1);
                    colorScheme.TextColor = ExtractColorValue(themeColors.Text1);
                }
            }

            // Generate color palette
            colorScheme.ColorPalette = GenerateColorPalette(colorScheme);
            colorScheme.Name = GenerateColorSchemeName(colorScheme);
        }
        catch (Exception ex)
        {
            Log.Error(ex, "[2025-09-25 21:25] Error extracting color scheme");
        }

        return colorScheme;
    }

    static string ExtractColorValue(DocumentFormat.OpenXml.Drawing.Color2Type? color)
    {
        if (color?.RgbColorModelHex?.Val?.Value != null)
        {
            return "#" + color.RgbColorModelHex.Val.Value;
        }
        return "#000000"; // Default black
    }

    static List<string> GenerateColorPalette(ColorScheme colorScheme)
    {
        var palette = new List<string>();
        
        if (!string.IsNullOrEmpty(colorScheme.PrimaryColor)) palette.Add(colorScheme.PrimaryColor);
        if (!string.IsNullOrEmpty(colorScheme.SecondaryColor)) palette.Add(colorScheme.SecondaryColor);
        if (!string.IsNullOrEmpty(colorScheme.AccentColor)) palette.Add(colorScheme.AccentColor);
        if (!string.IsNullOrEmpty(colorScheme.BackgroundColor)) palette.Add(colorScheme.BackgroundColor);
        if (!string.IsNullOrEmpty(colorScheme.TextColor)) palette.Add(colorScheme.TextColor);

        return palette;
    }

    static string GenerateColorSchemeName(ColorScheme colorScheme)
    {
        // Generate a descriptive name based on primary colors
        if (colorScheme.PrimaryColor.Contains("2E86AB")) return "Blue Technical";
        if (colorScheme.PrimaryColor.Contains("A23B72")) return "Purple Professional";
        if (colorScheme.PrimaryColor.Contains("F18F01")) return "Orange Creative";
        return "Custom Scheme";
    }

    static SmartArtCompatibility DetermineSmartArtCompatibility(List<Layout> layouts)
    {
        var compatibility = new SmartArtCompatibility
        {
            SupportsSmartArt = layouts.Any(l => l.SmartArtCompatible)
        };

        // Determine recommended SmartArt types based on layouts
        var smartArtTypes = new List<string>();
        foreach (var layout in layouts)
        {
            if (layout.SmartArtCompatible)
            {
                switch (layout.Type.ToLower())
                {
                    case "two_column":
                        smartArtTypes.Add("Two Column Layout");
                        break;
                    case "three_column":
                        smartArtTypes.Add("Three Column Layout");
                        break;
                    case "process":
                        smartArtTypes.Add("Process Layout");
                        break;
                    case "cycle":
                        smartArtTypes.Add("Cycle Layout");
                        break;
                    case "timeline":
                        smartArtTypes.Add("Timeline Layout");
                        break;
                    case "hierarchy":
                        smartArtTypes.Add("Hierarchy Layout");
                        break;
                    case "relationship":
                        smartArtTypes.Add("Relationship Layout");
                        break;
                    case "grid":
                        smartArtTypes.Add("Grid Layout");
                        break;
                    default:
                        smartArtTypes.Add("Basic Bullet List");
                        break;
                }
            }
        }

        compatibility.RecommendedSmartArtTypes = smartArtTypes.Distinct().ToList();

        // Map layout compatibility
        foreach (var layout in layouts)
        {
            if (layout.SmartArtCompatible)
            {
                compatibility.LayoutCompatibility[layout.Name] = compatibility.RecommendedSmartArtTypes;
            }
        }

        return compatibility;
    }

    static DesignCharacteristics ExtractDesignCharacteristics(DesignTemplate design)
    {
        var characteristics = new DesignCharacteristics();

        // Determine style based on name and colors
        var name = design.Name.ToLower();
        if (name.Contains("technical")) characteristics.Style = "Technical";
        else if (name.Contains("creative")) characteristics.Style = "Creative";
        else if (name.Contains("business")) characteristics.Style = "Business";
        else characteristics.Style = "Professional";

        // Determine formality
        if (name.Contains("formal") || name.Contains("business")) characteristics.Formality = "Formal";
        else if (name.Contains("casual") || name.Contains("creative")) characteristics.Formality = "Casual";
        else characteristics.Formality = "Semi-Formal";

        // Determine target audience
        if (name.Contains("technical")) characteristics.TargetAudience.Add("Technical Teams");
        if (name.Contains("business")) characteristics.TargetAudience.Add("Business Executives");
        if (name.Contains("creative")) characteristics.TargetAudience.Add("Creative Teams");
        characteristics.TargetAudience.Add("General Audience");

        // Determine use cases
        characteristics.UseCases.Add("Presentations");
        if (name.Contains("technical")) characteristics.UseCases.Add("Technical Documentation");
        if (name.Contains("business")) characteristics.UseCases.Add("Business Reports");
        if (name.Contains("creative")) characteristics.UseCases.Add("Creative Pitches");

        // Determine complexity
        characteristics.Complexity = design.Layouts.Count > 5 ? "High" : design.Layouts.Count > 3 ? "Medium" : "Low";

        // Determine visual elements
        characteristics.VisualElements.Add("Text");
        if (design.SmartArtCompatibility.SupportsSmartArt) characteristics.VisualElements.Add("SmartArt");
        if (design.ColorScheme.ColorPalette.Count > 3) characteristics.VisualElements.Add("Color Gradients");

        return characteristics;
    }

    static List<ColorScheme> ExtractColorSchemes(List<DesignTemplate> designs)
    {
        var schemes = new List<ColorScheme>();
        var schemeGroups = designs.GroupBy(d => d.ColorScheme.Name);

        foreach (var group in schemeGroups)
        {
            schemes.Add(group.First().ColorScheme);
        }

        return schemes;
    }

    static List<LayoutCategory> ExtractLayoutCategories(List<DesignTemplate> designs)
    {
        var categories = new List<LayoutCategory>
        {
            new LayoutCategory
            {
                Name = "Content Layouts",
                Description = "Single-column layouts for text content",
                LayoutTypes = new List<string> { "content", "title_slide" },
                UseCases = new List<string> { "Text-heavy slides", "Title slides", "Summary slides" }
            },
            new LayoutCategory
            {
                Name = "Multi-Column Layouts",
                Description = "Two and three-column layouts for structured content",
                LayoutTypes = new List<string> { "two_column", "three_column" },
                UseCases = new List<string> { "Comparison slides", "Feature lists", "Process steps" }
            },
            new LayoutCategory
            {
                Name = "Process Layouts",
                Description = "Layouts designed for process flows and workflows",
                LayoutTypes = new List<string> { "process", "cycle", "timeline" },
                UseCases = new List<string> { "Process flows", "Timelines", "Workflows" }
            },
            new LayoutCategory
            {
                Name = "Relationship Layouts",
                Description = "Layouts for showing relationships and hierarchies",
                LayoutTypes = new List<string> { "hierarchy", "relationship", "grid" },
                UseCases = new List<string> { "Organizational charts", "Relationship diagrams", "Grid layouts" }
            }
        };

        return categories;
    }

    // Helper methods (same as in LayoutCatalogExtractor)
    static string FormatDisplayName(string fileName)
    {
        return fileName.Replace("_", " ").Replace("-", " ");
    }

    static string GenerateDescription(string fileName)
    {
        var name = fileName.ToLower();
        if (name.Contains("technical")) return "Technical presentation template with professional styling";
        if (name.Contains("business")) return "Business presentation template for corporate use";
        if (name.Contains("creative")) return "Creative presentation template with modern design";
        return "Professional presentation template";
    }

    static string DetermineCategory(string fileName)
    {
        var name = fileName.ToLower();
        if (name.Contains("technical")) return "Technical";
        if (name.Contains("business")) return "Business";
        if (name.Contains("creative")) return "Creative";
        return "General";
    }

    static string DetermineLayoutType(SlideLayout? slideLayout)
    {
        var name = slideLayout?.Name?.Value?.ToLower() ?? "";
        
        if (name.Contains("title")) return "title_slide";
        if (name.Contains("content")) return "content";
        if (name.Contains("two") || name.Contains("2")) return "two_column";
        if (name.Contains("three") || name.Contains("3")) return "three_column";
        if (name.Contains("process")) return "process";
        if (name.Contains("cycle")) return "cycle";
        if (name.Contains("timeline")) return "timeline";
        if (name.Contains("hierarchy")) return "hierarchy";
        if (name.Contains("relationship")) return "relationship";
        if (name.Contains("grid")) return "grid";
        
        return "content";
    }

    static bool IsSmartArtCompatible(SlideLayout? slideLayout)
    {
        var name = slideLayout?.Name?.Value?.ToLower() ?? "";
        return name.Contains("content") || name.Contains("column") || name.Contains("process");
    }

    static int CountColumns(SlideLayout? slideLayout)
    {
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
