from PIL import Image, ImageFilter, ImageEnhance
from .base import BaseTask
from ..models import ClarityConfig
from ..config import settings
import logging

logger = logging.getLogger(__name__)

class ClarityTask(BaseTask):
    """
    Professional HD Clarity enhancement.
    Uses Unsharp Mask with Thresholding to sharpen edges without adding noise to surfaces.
    """
    
    def execute(self, image: Image.Image, config: ClarityConfig = None) -> Image.Image:
        intensity = config.intensity if config else 1.0
        
        # Scale parameters based on intensity
        # Adobe Standard: Radius 1-3, Percent 50-150, Threshold 5-10
        percent = int(100 * intensity)
        radius = 2.0 * intensity
        threshold = 5 
        
        logger.info(f"Applying HD Clarity | Intensity: {intensity:.2f} | Radius: {radius:.1f} | Percent: {percent}%")
        
        # 1. Edge Sharpness (Thresholded USM)
        # Note: USM works best on RGB. If RGBA, we preserve alpha.
        if image.mode == "RGBA":
            # Extract alpha channel to avoid sharpening the mask boundary too aggressively
            r, g, b, a = image.split()
            rgb_img = Image.merge("RGB", (r, g, b))
            sharpened_rgb = rgb_img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))
            image = Image.merge("RGBA", (*sharpened_rgb.split(), a))
        else:
            image = image.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=threshold))
            
        # 2. Adaptive Contrast (S-Curve Approximation)
        # Using ImageEnhance for stability, intensity drives the factor
        if intensity > 0.1:
            # Shift 1.0 base to include intensity influence
            contrast_factor = 1.0 + (0.2 * intensity) 
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(contrast_factor)
            
            # Subtle Color Vibrancy (to prevent Gray-out from contrast)
            color_enhancer = ImageEnhance.Color(image)
            image = color_enhancer.enhance(1.0 + (0.1 * intensity))
            
        return image

    @property
    def label(self) -> str:
        return "hd_clarity"
