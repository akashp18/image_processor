import pytest
import numpy as np
from PIL import Image
from unittest.mock import MagicMock

@pytest.fixture(autouse=True)
def mock_rembg(monkeypatch):
    """
    Globally mock rembg to prevent AI model downloads during tests.
    Returns a deterministic mask.
    """
    mock_remove = MagicMock()
    
    def side_effect(image, *args, **kwargs):
        # Return a simple 100x100 RGBA image where center is opaque
        if isinstance(image, Image.Image):
            res = Image.new("RGBA", image.size, (255, 255, 255, 0))
            # Draw a simple square in the middle to simulate a cutout
            w, h = image.size
            for x in range(w//4, 3*w//4):
                for y in range(h//4, 3*h//4):
                    res.putpixel((x, y), (255, 255, 255, 255))
            return res
        return image

    mock_remove.side_effect = side_effect
    
    monkeypatch.setattr("rembg.remove", mock_remove)
    monkeypatch.setattr("rembg.new_session", MagicMock(return_value="mock_session"))
    
    return mock_remove

@pytest.fixture
def sample_image():
    """Returns a simple 100x100 RGB image for testing."""
    return Image.new("RGB", (100, 100), color="red")
