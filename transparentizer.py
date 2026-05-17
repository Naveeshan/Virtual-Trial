import os
from PIL import Image, ImageFilter

def make_background_transparent(src_path, dest_path, bg_color=(255, 255, 255), tolerance=35, feather_radius=1):
    """
    Isolates products from a solid background color (e.g. pure white) and generates
    a transparent PNG/WebP with smooth antialiased edges.
    """
    print(f"Isolating background for: {os.path.basename(src_path)}")
    if not os.path.exists(src_path):
        print(f"Error: Source image {src_path} does not exist!")
        return False
        
    img = Image.open(src_path).convert("RGBA")
    datas = img.getdata()
    
    new_data = []
    r_bg, g_bg, b_bg = bg_color
    
    # Square tolerance to avoid square root computations on each pixel
    tolerance_sq = tolerance ** 2
    feather_range = 20  # Range of feather distance to smooth the alpha boundary
    
    for item in datas:
        r, g, b, a = item
        # Compute Euclidean distance squared from target background color
        dist_sq = (r - r_bg)**2 + (g - g_bg)**2 + (b - b_bg)**2
        
        if dist_sq < tolerance_sq:
            # Fully transparent
            new_data.append((r, g, b, 0))
        elif dist_sq < (tolerance + feather_range) ** 2:
            # Feather alpha smoothly between threshold boundaries
            dist = dist_sq ** 0.5
            ratio = (dist - tolerance) / feather_range
            alpha = int(255 * ratio)
            new_data.append((r, g, b, max(0, min(255, alpha))))
        else:
            # Fully opaque
            new_data.append((r, g, b, 255))
            
    img.putdata(new_data)
    
    # Smooth edges slightly using box filter to prevent remaining pixelation
    if feather_radius > 0:
        # Separate alpha channel, blur it slightly, and merge it back
        r, g, b, a = img.split()
        a = a.filter(ImageFilter.BoxBlur(feather_radius))
        img = Image.merge("RGBA", (r, g, b, a))
        
    # Ensure destination directories exist
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    img.save(dest_path, "PNG", optimize=True)
    print(f"  -> Isolated transparent copy saved successfully at: {dest_path}")
    return True

if __name__ == '__main__':
    # Quick standalone testing block
    test_src = "test_isolated.png"
    test_dest = "test_isolated_transparent.png"
    if os.path.exists(test_src):
        make_background_transparent(test_src, test_dest)
