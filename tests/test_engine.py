import io
import pytest
from PIL import Image
from core_image_processor.engine import ImageEngine
from core_image_processor.tasks.bg_removal import BackgroundRemovalTask
from core_image_processor.tasks.resizing import ResizeTask
from core_image_processor.models import ImageDimensions, ResizingConfig

def test_engine_pipeline_flow(sample_image):
    """Verify that the engine executes tasks in sequence."""
    tasks = [BackgroundRemovalTask(), ResizeTask()]
    engine = ImageEngine(tasks)
    
    # Configure resizing for the test
    task_configs = {
        "resized": ResizingConfig(target_sizes=[ImageDimensions(width=50, height=50)])
    }
    
    result = engine.process_single(sample_image, task_configs=task_configs)
    
    assert result.success is True
    assert len(result.processed_images) == 2
    assert result.processed_images[0][0] == "transparent"
    assert result.processed_images[1][0] == "resized"
    
    # Verify final image size
    final_img = Image.open(io.BytesIO(result.processed_images[1][1]))
    assert final_img.size == (50, 50)

def test_engine_error_handling():
    """Verify that the engine captures exceptions gracefully."""
    engine = ImageEngine([BackgroundRemovalTask()])
    # Pass invalid data
    result = engine.process_single("not_an_image")
    
    assert result.success is False
    assert result.error_message is not None

import io # Needed for Image.open(io.BytesIO)
