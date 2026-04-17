from PIL import Image
from rembg import remove, new_session
from .base import BaseTask
from ..models import BackgroundRemovalConfig
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class BackgroundRemovalTask(BaseTask):
    def __init__(self, model_name: str = None):
        self.model_name = model_name or settings.DEFAULT_BG_REMOVAL_MODEL
        self._session = None

    def _get_session(self):
        if self._session is None:
            logger.info(f"Initializing rembg session with model: {self.model_name}")
            self._session = new_session(self.model_name)
        return self._session

    def execute(self, image: Image.Image, config: BackgroundRemovalConfig = None) -> Image.Image:
        logger.info(f"Removing background | Model: {self.model_name} | Alpha Matting: {config.alpha_matting if config else settings.DEFAULT_ALPHA_MATTING}")
        
        # Performance: Pre-convert to RGBA to avoid internal conversion overhead
        if image.mode != "RGBA":
            image = image.convert("RGBA")
            
        kwargs = {
            "alpha_matting": settings.DEFAULT_ALPHA_MATTING,
            "alpha_matting_foreground_threshold": settings.DEFAULT_ALPHA_MATTING_FOREGROUND_THRESHOLD,
            "alpha_matting_background_threshold": settings.DEFAULT_ALPHA_MATTING_BACKGROUND_THRESHOLD,
            "alpha_matting_erode_size": settings.DEFAULT_ALPHA_MATTING_ERODE_SIZE,
        }
        
        if config:
            kwargs.update({
                "alpha_matting": config.alpha_matting,
                "alpha_matting_foreground_threshold": config.alpha_matting_foreground_threshold,
                "alpha_matting_background_threshold": config.alpha_matting_background_threshold,
                "alpha_matting_erode_size": config.alpha_matting_erode_size,
            })

        # The core removal call
        return remove(image, session=self._get_session(), **kwargs)

    @property
    def label(self) -> str:
        return "transparent"
