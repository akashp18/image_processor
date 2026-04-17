from PIL import Image
from .base import BaseTask
from ..models import ResizingConfig, ImageDimensions
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class ResizeTask(BaseTask):
    def execute(self, image: Image.Image, config: ResizingConfig = None) -> Image.Image:
        """
        Note: This specific implementation resizes to the FIRST target size in the config.
        For multi-size output, the ImageService handles multiple calls or the task returns the last one.
        """
        if not config or not config.target_sizes:
            return image
            
        target = config.target_sizes[0]
        logger.info(f"Resizing to {target.width}x{target.height}")
        
        filter_name = config.resample_filter or "LANCZOS"
        resample = getattr(Image, filter_name, Image.LANCZOS)
        
        if config.maintain_aspect_ratio:
            image.thumbnail((target.width, target.height), resample)
            return image
        else:
            return image.resize((target.width, target.height), resample)

    @property
    def label(self) -> str:
        return "resized"
