# 2025-09-11 15:45:00 - A script for detailed analysis of shapes in a presentation.
import sys
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

def analyze_presentation(pptx_path):
    """
    Prints a detailed analysis of every shape on every slide in a presentation.
    """
    try:
        prs = Presentation(pptx_path)
        print(f"--- Detailed Analysis of {pptx_path} ---")
        print(f"Total slides: {len(prs.slides)}")

        for i, slide in enumerate(prs.slides):
            print(f"\n{'='*10} Slide {i+1} ({slide.slide_layout.name}) {'='*10}")
            
            # The shapes collection is ordered by z-order, from bottom to top.
            for j, shape in enumerate(slide.shapes):
                print(f"\n  --- Shape {j+1} (Z-Order: {j}) ---")
                print(f"    Name: {shape.name}")
                print(f"    Is Placeholder: {shape.is_placeholder}")
                if shape.is_placeholder:
                    print(f"    Placeholder Type: {shape.placeholder_format.type}")

                try:
                    print(f"    Position: (Left: {shape.left}, Top: {shape.top})")
                    print(f"    Size: (Width: {shape.width}, Height: {shape.height})")
                except AttributeError:
                    print("    Position/Size: N/A (e.g., for a group shape)")

                # Fill properties
                fill = shape.fill
                fill_type = "No Fill"
                fill_color = "N/A"
                if fill.background():
                    fill_type = "Background Fill"
                elif fill.gradient():
                    fill_type = "Gradient"
                elif fill.patterned():
                    fill_type = "Patterned"
                elif fill.solid():
                    fill_type = "Solid"
                    try:
                        fill_color = str(fill.fore_color.rgb)
                    except (AttributeError, ValueError):
                        fill_color = "Theme Color or No RGB"

                print(f"    Fill: {fill_type}, Color: {fill_color}")
        
        print(f"\n{'='*10} End of Analysis {'='*10}")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        analyze_presentation(sys.argv[1])
    else:
        print("Usage: python detailed_shape_analyzer.py <path_to_presentation.pptx>")
