from abc import ABC, abstractmethod
from PIL import Image
from typing import Any, Dict

class BaseTask(ABC):
    """Abstract base class for all image processing tasks (Strategy Pattern)."""
    
    @abstractmethod
    def execute(self, image: Image.Image, config: Any = None) -> Image.Image:
        """
        Execute the task on the given image.
        
        Args:
            image (Image.Image): The input image.
            config (Any): Optional task-specific configuration.
            
        Returns:
            Image.Image: The processed image.
        """
        pass

    @property
    def label(self) -> str:
        """A string label for this task's output."""
        return self.__class__.__name__
