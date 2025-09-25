using System.Text.Json;
using Microsoft.Office.Interop.PowerPoint;
using Rendering.Contracts;

namespace SlideRenderer.Cli;

/// <summary>
/// [2025-09-25 21:18] CLI tool to render PowerPoint presentations from LLM JSON using C# Interop
/// </summary>
class Program
{
    static async Task<int> Main(string[] args)
    {
        try
        {
            if (args.Length < 2)
            {
                Console.WriteLine("[2025-09-25 21:18] Usage: SlideRenderer.Cli <input.json> <output.pptx> [template.pptx]");
                return 1;
            }

            var inputPath = args[0];
            var outputPath = args[1];
            var templatePath = args.Length > 2 ? args[2] : null;

            Console.WriteLine($"[2025-09-25 21:18] Reading presentation data from: {inputPath}");
            Console.WriteLine($"[2025-09-25 21:18] Output file: {outputPath}");
            if (templatePath != null)
            {
                Console.WriteLine($"[2025-09-25 21:18] Using template: {templatePath}");
            }

            // Read JSON input
            var jsonContent = await File.ReadAllTextAsync(inputPath);
            var presentation = JsonSerializer.Deserialize<PresentationDeck>(jsonContent, new JsonSerializerOptions
            {
                PropertyNameCaseInsensitive = true
            });

            if (presentation == null)
            {
                Console.WriteLine("[2025-09-25 21:18] Error: Failed to parse JSON input");
                return 1;
            }

            // Render presentation using PowerPoint Interop
            var success = await RenderPresentation(presentation, outputPath, templatePath);
            
            if (success)
            {
                Console.WriteLine($"[2025-09-25 21:18] Successfully created presentation: {outputPath}");
                return 0;
            }
            else
            {
                Console.WriteLine("[2025-09-25 21:18] Error: Failed to render presentation");
                return 1;
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error: {ex.Message}");
            return 1;
        }
    }

    static async Task<bool> RenderPresentation(PresentationDeck presentation, string outputPath, string? templatePath)
    {
        Application? pptApp = null;
        Presentation? pptPres = null;

        try
        {
            // Initialize PowerPoint application
            pptApp = new Application();
            pptApp.Visible = Microsoft.Office.Core.MsoTriState.msoFalse;

            // Create or open presentation
            if (templatePath != null && File.Exists(templatePath))
            {
                pptPres = pptApp.Presentations.Open(templatePath);
            }
            else
            {
                pptPres = pptApp.Presentations.Add();
            }

            // Clear existing slides if using template
            if (templatePath != null)
            {
                while (pptPres.Slides.Count > 1)
                {
                    pptPres.Slides[pptPres.Slides.Count].Delete();
                }
            }

            // Render each slide
            foreach (var slideData in presentation.Slides)
            {
                await RenderSlide(pptPres, slideData);
            }

            // Save presentation
            pptPres.SaveAs(outputPath);
            return true;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error rendering presentation: {ex.Message}");
            return false;
        }
        finally
        {
            // Cleanup
            pptPres?.Close();
            pptApp?.Quit();
            
            // Release COM objects
            if (pptPres != null) System.Runtime.InteropServices.Marshal.ReleaseComObject(pptPres);
            if (pptApp != null) System.Runtime.InteropServices.Marshal.ReleaseComObject(pptApp);
        }
    }

    static async Task RenderSlide(Presentation presentation, Slide slideData)
    {
        try
        {
            // Add new slide
            var slide = presentation.Slides.Add(presentation.Slides.Count + 1, PpSlideLayout.ppLayoutBlank);

            // Set slide title
            if (slide.Shapes.HasTitle == Microsoft.Office.Core.MsoTriState.msoTrue)
            {
                var titleShape = slide.Shapes.Title;
                titleShape.TextFrame.TextRange.Text = slideData.Title;
                
                // Apply title color if specified
                if (!string.IsNullOrEmpty(slideData.TitleColor))
                {
                    ApplyColorToTextRange(titleShape.TextFrame.TextRange, slideData.TitleColor);
                }
            }

            // Add content based on layout
            await AddContentToSlide(slide, slideData);

            // Apply background color
            if (!string.IsNullOrEmpty(slideData.BackgroundColor))
            {
                ApplyBackgroundColor(slide, slideData.BackgroundColor);
            }

            Console.WriteLine($"[2025-09-25 21:18] Rendered slide {slideData.SlideNumber}: {slideData.Title}");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error rendering slide {slideData.SlideNumber}: {ex.Message}");
        }
    }

    static async Task AddContentToSlide(Slide slide, Slide slideData)
    {
        try
        {
            // Create text box for content
            var left = 50f;
            var top = 100f;
            var width = 600f;
            var height = 400f;

            var textBox = slide.Shapes.AddTextbox(
                Microsoft.Office.Core.MsoTextOrientation.msoTextOrientationHorizontal,
                left, top, width, height);

            // Set content text
            textBox.TextFrame.TextRange.Text = slideData.Content;

            // Apply content color
            if (!string.IsNullOrEmpty(slideData.ContentColor))
            {
                ApplyColorToTextRange(textBox.TextFrame.TextRange, slideData.ContentColor);
            }

            // Format bullets
            FormatBullets(textBox.TextFrame.TextRange);

            // Handle multi-column layouts
            if (slideData.LayoutInfo.TotalColumns > 1)
            {
                await HandleMultiColumnLayout(slide, slideData);
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error adding content to slide: {ex.Message}");
        }
    }

    static async Task HandleMultiColumnLayout(Slide slide, Slide slideData)
    {
        try
        {
            // [2025-09-25 21:18] Multi-column layout handling
            var columnWidth = 250f;
            var columnSpacing = 50f;
            var startLeft = 50f;
            var top = 100f;
            var height = 400f;

            for (int i = 0; i < slideData.LayoutInfo.Columns.Count; i++)
            {
                var column = slideData.LayoutInfo.Columns[i];
                var left = startLeft + (i * (columnWidth + columnSpacing));

                var textBox = slide.Shapes.AddTextbox(
                    Microsoft.Office.Core.MsoTextOrientation.msoTextOrientationHorizontal,
                    left, top, columnWidth, height);

                // Set column content
                var columnText = string.Join("\n", column.Bullets.Select(b => "• " + b));
                textBox.TextFrame.TextRange.Text = columnText;

                // Apply content color
                if (!string.IsNullOrEmpty(slideData.ContentColor))
                {
                    ApplyColorToTextRange(textBox.TextFrame.TextRange, slideData.ContentColor);
                }

                // Format bullets
                FormatBullets(textBox.TextFrame.TextRange);
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error handling multi-column layout: {ex.Message}");
        }
    }

    static void FormatBullets(TextRange textRange)
    {
        try
        {
            // [2025-09-25 21:18] Apply bullet formatting
            textRange.ParagraphFormat.Bullet.Type = PpBulletType.ppBulletUnnumbered;
            textRange.ParagraphFormat.Bullet.Character = 8226; // Bullet character
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error formatting bullets: {ex.Message}");
        }
    }

    static void ApplyColorToTextRange(TextRange textRange, string hexColor)
    {
        try
        {
            // [2025-09-25 21:18] Convert hex color to RGB and apply
            var color = System.Drawing.ColorTranslator.FromHtml(hexColor);
            textRange.Font.Color.RGB = (color.R << 16) | (color.G << 8) | color.B;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error applying color: {ex.Message}");
        }
    }

    static void ApplyBackgroundColor(Slide slide, string hexColor)
    {
        try
        {
            // [2025-09-25 21:18] Apply background color to slide
            var color = System.Drawing.ColorTranslator.FromHtml(hexColor);
            slide.Background.Fill.ForeColor.RGB = (color.R << 16) | (color.G << 8) | color.B;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"[2025-09-25 21:18] Error applying background color: {ex.Message}");
        }
    }
}
