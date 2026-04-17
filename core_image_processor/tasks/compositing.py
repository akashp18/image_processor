from PIL import Image
from .base import BaseTask
from ..models import CompositingConfig
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class CompositingTask(BaseTask):
    def execute(self, image: Image.Image, config: CompositingConfig = None) -> Image.Image:
        bg_color = config.background_color if config else settings.DEFAULT_BG_COLOR
        logger.info(f"Applying background color: {bg_color}")
        
        # Ensure image is RGBA to maintain transparency before compositing
        if image.mode != "RGBA":
            image = image.convert("RGBA")
            
        # Create a new background image
        background = Image.new("RGBA", image.size, bg_color)
        
        # Composite the image onto the background
        # Alpha composite handles transparency correctly
        result = Image.alpha_composite(background, image)
        
        return result.convert("RGB") # Convert to RGB for common formats like JPEG

    @property
    def label(self) -> str:
        return "composited"
