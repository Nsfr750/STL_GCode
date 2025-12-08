"""
Test script to verify that the PIL to Wand import hook is working correctly.
This script should be run with the Python interpreter that will be used for the build.
"""

import sys
import os

# Add the install-scripts directory to the path
install_scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'install-scripts')
if install_scripts_dir not in sys.path:
    sys.path.insert(0, install_scripts_dir)

# Import our custom importer
try:
    print("🔍 Testing PIL to Wand import hook...")
    
    # Import the hook to install it
    from pil_to_wand_importer import install
    install()
    
    # Now try to import PIL/Pillow modules
    print("\n🔹 Testing PIL import...")
    from PIL import Image
    print(f"✅ Successfully imported PIL.Image: {Image.__file__ if hasattr(Image, '__file__') else 'built-in module'}")
    
    print("\n🔹 Testing PIL.ImageDraw import...")
    from PIL import ImageDraw
    print(f"✅ Successfully imported PIL.ImageDraw")
    
    print("\n🔹 Testing PIL.ImageEnhance import...")
    from PIL import ImageEnhance
    print(f"✅ Successfully imported PIL.ImageEnhance")
    
    print("\n🔹 Testing basic image operations...")
    # Create a simple image
    img = Image.new('RGB', (100, 100), color='red')
    print(f"✅ Created image: {img.size} {img.mode}")
    
    # Test drawing
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, 90, 90], outline='white')
    print("✅ Drew a rectangle on the image")
    
    # Test enhancement
    enhancer = ImageEnhance.Contrast(img)
    enhanced_img = enhancer.enhance(1.5)
    print("✅ Enhanced image contrast")
    
    # Save the image
    test_output = os.path.join(os.path.dirname(__file__), 'test_output.jpg')
    enhanced_img.save(test_output)
    print(f"✅ Saved test image to: {test_output}")
    
    print("\n🎉 All tests passed! The PIL to Wand import hook is working correctly.")
    
except Exception as e:
    print(f"\n❌ Test failed with error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
