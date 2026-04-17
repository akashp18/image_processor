import sys
from pathlib import Path
from PIL import Image
import io

# Add current dir to path
sys.path.append(str(Path.cwd()))

from core_image_processor.engine import ImageService
from core_image_processor.tasks.bg_removal import BackgroundRemovalTask
from core_image_processor.tasks.compositing import CompositingTask

def test_pipeline():
    print("Testing pipeline...")
    # Create a small dummy image (red square on transparent bg)
    img = Image.new("RGBA", (100, 100), (255, 0, 0, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    
    tasks = [
        BackgroundRemovalTask(), # Should do nothing to a solid square but checks if rembg loads
        CompositingTask()        # Should put on white bg
    ]
    
    try:
        results = ImageService.run_pipeline([buf.getvalue()], tasks)
        for result in results:
            print(f"Processed: {result.name}")
            print(f"Success: {result.success}")
            if not result.success:
                print(f"Error: {result.error_message}")
            else:
                print(f"Outputs: {[label for label, _ in result.processed_images]}")
    except Exception as e:
        print(f"Pipeline crashed: {e}")

if __name__ == "__main__":
    test_pipeline()
