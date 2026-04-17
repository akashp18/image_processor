from pydantic import BaseModel, Field
from typing import List, Optional, Tuple, Union
from PIL import Image
from pathlib import Path
import io

class ImageDimensions(BaseModel):
    width: int
    height: int

class ProcessingTaskConfig(BaseModel):
    """Base class for task-specific configuration."""
    pass

class ClarityConfig(ProcessingTaskConfig):
    intensity: float = 1.0  # 0.0 to 2.0
    sharpness_radius: float = 2.0
    contrast_factor: float = 1.2

class BackgroundRemovalConfig(ProcessingTaskConfig):
    alpha_matting: bool = False
    alpha_matting_foreground_threshold: int = 240
    alpha_matting_background_threshold: int = 10
    alpha_matting_erode_size: int = 10

class CompositingConfig(ProcessingTaskConfig):
    background_color: Tuple[int, int, int, int] = (255, 255, 255, 255)  # Default White

class ResizingConfig(ProcessingTaskConfig):
    target_sizes: List[ImageDimensions] = []
    maintain_aspect_ratio: bool = True
    resample_filter: str = "LANCZOS" # Pillow filter name

class ProcessingResult(BaseModel):
    name: str
    original_size: Tuple[int, int]
    processed_images: List[Tuple[str, bytes]] = [] # (label, bytes)
    success: bool = True
    error_message: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True
