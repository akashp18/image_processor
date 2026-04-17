from pydantic_settings import BaseSettings
from typing import Tuple, List
from .models import ImageDimensions

class ProcessorSettings(BaseSettings):
    # Performance
    BATCH_SIZE: int = 10
    MAX_IMAGE_PIXELS: int = 178956970  # Pillow default max
    
    # Background Removal
    # u2net is fast, isnet-general-use is professional
    DEFAULT_BG_REMOVAL_MODEL: str = "isnet-general-use" 
    USE_GPU: bool = False
    
    # Alpha Matting Professional Defaults
    DEFAULT_ALPHA_MATTING: bool = True
    DEFAULT_ALPHA_MATTING_FOREGROUND_THRESHOLD: int = 230
    DEFAULT_ALPHA_MATTING_BACKGROUND_THRESHOLD: int = 10
    DEFAULT_ALPHA_MATTING_ERODE_SIZE: int = 5
    
    # Compositing
    DEFAULT_BG_COLOR: Tuple[int, int, int, int] = (255, 255, 255, 255)
    
    # Multi-size Resizing Presets
    PRESET_SIZES: List[ImageDimensions] = [
        ImageDimensions(width=200, height=200),  # Thumbnail
        ImageDimensions(width=800, height=800),  # Web Standard
        ImageDimensions(width=1920, height=1080) # High Res
    ]
    
    # Output
    DEFAULT_QUALITY: int = 100 # Maximum fidelity
    DEFAULT_FORMAT: str = "PNG"

    class Config:
        env_prefix = "CORE_IMAGE_"
        case_sensitive = True

settings = ProcessorSettings()
