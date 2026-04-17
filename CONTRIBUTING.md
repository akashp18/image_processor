# Contributing to CoreImageProcessor

Thank you for your interest in contributing to CoreImageProcessor! We welcome contributions from the community to help make this professional staging tool even better.

## How to Contribute

### 1. Identify an Issue or Feature
Check the project's issue tracker or brainstorm a new feature that aligns with the "High-Fidelity/Professional" vision of the project.

### 2. Follow the Strategy Pattern
CoreImageProcessor is built on a strict **Strategy Pattern**. If you are adding a new image processing capability:
- Create a new file in `core_image_processor/tasks/`.
- Inherit from `BaseTask`.
- Implement the `execute` method.
- Update `models.py` if your task requires custom configuration.

### 3. Coding Standards
- **Type Hinting**: All new functions and methods must have comprehensive type hints.
- **Pydantic Models**: Use Pydantic models for any complex configuration data.
- **Logging**: Use the standard `logging` module for any operational telemetry (avoid `print`).
- **Pillow First**: Prefer `Pillow` for signal processing unless specialized AI (like `rembg`/`onnx`) is required.

### 4. Pull Request Process
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/amazing-new-task`).
3. Commit your changes with clear, descriptive messages.
4. Push to the branch.
5. Open a Pull Request and describe your changes, why they are needed, and how you tested them.

## Professional Conduct
We expect all contributors to maintain a professional and respectful tone during discussions and code reviews. 

## License
By contributing, you agree that your contributions will be licensed under the project's **MIT License**.
