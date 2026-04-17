import pytest
from PIL import Image
from core_image_processor.tasks.bg_removal import BackgroundRemovalTask
from core_image_processor.tasks.clarity import ClarityTask
from core_image_processor.tasks.resizing import ResizeTask
from core_image_processor.models import ClarityConfig, ResizingConfig, ImageDimensions

def test_bg_removal_task(sample_image):
    task = BackgroundRemovalTask()
    processed = task.execute(sample_image)
    assert processed.mode == "RGBA"

def test_clarity_task(sample_image):
    task = ClarityTask()
    # Test with default config
    processed = task.execute(sample_image)
    assert processed.size == sample_image.size
    
    # Test with aggressive config
    config = ClarityConfig(intensity=2.0)
    processed_agg = task.execute(sample_image, config=config)
    assert processed_agg.size == sample_image.size

def test_resize_task(sample_image):
    task = ResizeTask()
    config = ResizingConfig(target_sizes=[ImageDimensions(width=10, height=10)])
    processed = task.execute(sample_image, config=config)
    assert processed.size == (10, 10)
