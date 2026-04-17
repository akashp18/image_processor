# CoreImageProcessor Studio Pro

A modular Python framework for batch image processing, specializing in high-fidelity background removal and clarity enhancement. 

## Technical Overview

### Core Components
*   **Engine (`engine.py`)**: Orchestrates the task pipeline using the Strategy pattern. 
*   **Tasks (`tasks/`)**: Individual image processing strategies (Sharpening, Resizing, BG Removal). 
*   **Studio (`ui.py`)**: Streamlit-based dashboard for batch configuration and live A/B preview.

### Features
*   **High-Fidelity Edge Refinement**: Uses `isnet-general-use` and alpha matting thresholds to handle complex transparency and white-on-white edges.
*   **HD Clarity Layer**: Algorithmic Unsharp Mask (USM) and mid-tone contrast adjustment for edge definition without noise amplification.
*   **Memory Efficiency**: Generator-based batch processing to maintain a stable memory footprint during high-volume operations.
*   **Dynamic Resizing**: Multi-size export support using `LANCZOS` resampling filters.

## Setup & Dependencies

1. Initialize virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Run Studio:
   ```bash
   streamlit run ui.py
   ```

## Pipeline Architecture

The system uses a decoupled strategy pattern to allow for task-specific configurations:

```python
from core_image_processor.engine import ImageService
from core_image_processor.tasks.bg_removal import BackgroundRemovalTask
from core_image_processor.tasks.clarity import ClarityTask

tasks = [
    BackgroundRemovalTask(model_name="isnet-general-use"),
    ClarityTask()
]

# Run batch
engine = ImageService()
results = engine.run_pipeline(sources, tasks)
```

## Configuration (config.py)
Centralized settings via Pydantic for:
*   `BATCH_SIZE`: Default processing chunk.
*   `DEFAULT_QUALITY`: JPEG/PNG export quality (1-100).
*   `ALPHA_MATTING_DEFAULTS`: Foreground/Background thresholds for edge feathering.

## Contributing
We welcome professional contributions! CoreImageProcessor is built on a modular Strategy Pattern to allow for easy extension. Please see [CONTRIBUTING.md](CONTRIBUTING.md) for our engineering standards and PR process.

## License
This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

## Performance Notes
*   **CPU/GPU**: Default is CPU-inference via ONNX Runtime. 
*   **Fidelity**: HD Clarity layer is strictly algorithmic (Non-AI) to ensure zero latency impact and consistent pixel fidelity.
