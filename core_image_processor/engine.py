import io
import logging
from typing import Generator, Iterable, List, Tuple, Union, Optional, Dict
from PIL import Image
from pathlib import Path

from .models import ProcessingResult, ProcessingTaskConfig, ResizingConfig, ImageDimensions
from .tasks.base import BaseTask
from .config import settings

logger = logging.getLogger(__name__)

class ImageEngine:
    """
    Orchestrates image processing tasks.
    Follows the Strategy Pattern to execute a series of tasks.
    """
    
    def __init__(self, tasks: List[BaseTask]):
        self.tasks = tasks

    def process_single(self, source: Union[Path, bytes, Image.Image], task_configs: Optional[Dict[str, ProcessingTaskConfig]] = None, name: str = "image") -> ProcessingResult:
        """Process a single image through the task pipeline with optional configurations."""
        try:
            # 1. Load Image
            if isinstance(source, Path):
                img = Image.open(source)
                name = source.name
            elif isinstance(source, bytes):
                img = Image.open(io.BytesIO(source))
            elif hasattr(source, "read"): # Handle file-like objects (Streamlit, open handles)
                img = Image.open(source)
            else:
                img = source
                
            # Internal optimization: Ensure we are in a high-fidelity mode
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA")

            original_size = img.size
            result = ProcessingResult(name=name, original_size=original_size)
            
            # 2. Execute Pipeline
            current_img = img
            for task in self.tasks:
                config = task_configs.get(task.label) if task_configs else None
                
                # Execute strategy with optional task-specific config
                current_img = task.execute(current_img, config=config)
                
                # Save intermediate or final results
                buf = io.BytesIO()
                # For professional results, we force PNG for transparency or high-quality JPEG
                save_format = settings.DEFAULT_FORMAT
                save_kwargs = {"quality": settings.DEFAULT_QUALITY}
                
                if save_format == "PNG":
                    save_kwargs = {"optimize": True} # Lossless optimization
                
                current_img.save(buf, format=save_format, **save_kwargs)
                result.processed_images.append((task.label, buf.getvalue()))
            
            return result

        except Exception as e:
            logger.exception(f"Failed to process image {name}")
            return ProcessingResult(
                name=name, 
                original_size=(0, 0), 
                success=False, 
                error_message=str(e)
            )

    def process_batch(self, sources: Iterable[Tuple[Union[Path, bytes, Image.Image], str]], task_configs: Optional[Dict[str, ProcessingTaskConfig]] = None) -> Generator[ProcessingResult, None, None]:
        """
        Memory-efficient batch processor using generators.
        """
        for source, name in sources:
            yield self.process_single(source, task_configs=task_configs, name=name)

class ImageService:
    """High-level API for callers (Streamlit, Django, Celery)."""
    
    @staticmethod
    def run_pipeline(sources: List[Union[Path, bytes]], tasks: List[BaseTask], task_configs: Optional[Dict[str, ProcessingTaskConfig]] = None) -> Generator[ProcessingResult, None, None]:
        engine = ImageEngine(tasks)
        # Wrap in a generator for batch processing
        named_sources = []
        for i, s in enumerate(sources):
            # Check if source has a name attribute (e.g. from Streamlit or Path)
            name = getattr(s, "name", f"image_{i}.png")
            named_sources.append((s, name))
            
        return engine.process_batch(named_sources, task_configs=task_configs)
