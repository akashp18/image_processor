import streamlit as st
from PIL import Image
import io
import zipfile
from pathlib import Path

from core_image_processor.engine import ImageService
from core_image_processor.tasks.bg_removal import BackgroundRemovalTask
from core_image_processor.tasks.compositing import CompositingTask
from core_image_processor.tasks.resizing import ResizeTask
from core_image_processor.tasks.clarity import ClarityTask
from core_image_processor.models import ImageDimensions, ResizingConfig, CompositingConfig, BackgroundRemovalConfig, ClarityConfig

st.set_page_config(page_title="CoreImageProcessor Studio", layout="wide")

st.title("🎨 CoreImageProcessor Studio Pro")
st.markdown("""
Professional-grade image processing pipeline with **Adobe/Canva standard** refinement.
""")

# Sidebar settings
st.sidebar.header("🎛️ Pipeline Configuration")

# Model Selection
st.sidebar.subheader("AI Engine")
model_choice = st.sidebar.selectbox(
    "Segmentation Model", 
    ["isnet-general-use", "u2net", "u2netp"],
    index=0,
    help="isnet-general-use is best for product photography."
)

# Task Selection
st.sidebar.subheader("Workflow Steps")
enable_bg_removal = st.sidebar.toggle("1. Background Removal", value=True)
enable_hd_clarity = st.sidebar.toggle("2. HD Clarity Layer", value=True)
enable_compositing = st.sidebar.toggle("3. Color Injection", value=True)
enable_resizing = st.sidebar.toggle("4. Multi-size Export", value=True)

# Precision Refinement
st.sidebar.subheader("💎 Precision Refinement")
with st.sidebar.expander("Edge Tuning (Alpha Matting)", expanded=True):
    alpha_matting = st.checkbox("Enable Alpha Matting", value=True)
    fg_threshold = st.slider("Foreground Threshold", 100, 255, 230, help="Lower includes more 'near-white' pixels.")
    bg_threshold = st.slider("Background Threshold", 0, 100, 10, help="Higher removes more background noise.")
    erode_size = st.slider("Erosion Size", 0, 20, 5, help="Smaller preserves more edge detail.")

if enable_hd_clarity:
    st.sidebar.subheader("🌟 HD Clarity Studio")
    hd_intensity = st.sidebar.slider("HD Intensity (Crystal Clear)", 0.0, 2.0, 1.0, help="Master control for USM Sharpening and Contrast.")
else:
    hd_intensity = 0.0

# Compositing Options
if enable_compositing:
    st.sidebar.subheader("🎨 Compositing Settings")
    bg_color = st.sidebar.color_picker("Brand Color", "#FFFFFF")
    h = bg_color.lstrip('#')
    rgba_color = tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (255,)
else:
    rgba_color = (255, 255, 255, 255)

# Resizing Options
target_sizes = []
if enable_resizing:
    st.sidebar.subheader("📐 Export Targets")
    num_sizes = st.sidebar.number_input("Number of sizes", min_value=1, max_value=5, value=1)
    for i in range(int(num_sizes)):
        col1, col2 = st.sidebar.columns(2)
        with col1:
            w = st.number_input(f"W {i+1}", value=800, key=f"w_{i}")
        with col2:
            h = st.number_input(f"H {i+1}", value=800, key=f"h_{i}")
        target_sizes.append(ImageDimensions(width=w, height=h))

# File Upload
uploaded_files = st.file_uploader("Upload Product Images", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)

if uploaded_files:
    if st.button("🚀 Run Studio Pipeline"):
        # Setup configs
        bg_config = BackgroundRemovalConfig(
            alpha_matting=alpha_matting,
            alpha_matting_foreground_threshold=fg_threshold,
            alpha_matting_background_threshold=bg_threshold,
            alpha_matting_erode_size=erode_size
        )
        comp_config = CompositingConfig(background_color=rgba_color)
        
        task_configs = {
            "transparent": bg_config,
            "composited": comp_config,
            "hd_clarity": ClarityConfig(intensity=hd_intensity)
        }

        # Build Task List (Strategy Pattern)
        tasks = []
        if enable_bg_removal:
            tasks.append(BackgroundRemovalTask(model_name=model_choice))
        if enable_hd_clarity:
            tasks.append(ClarityTask())
        if enable_compositing:
            tasks.append(CompositingTask())
            
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Prepare for download
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "a", zipfile.ZIP_DEFLATED, False) as zip_file:
            # Execute Pipeline
            # Pass the uploaded_files directly (as they are file-like objects with a .name attribute)
            results = ImageService.run_pipeline(uploaded_files, tasks, task_configs=task_configs)
            
            for i, result in enumerate(results):
                progress = (i + 1) / len(uploaded_files)
                progress_bar.progress(progress)
                status_text.text(f"Processing {result.name}...")
                
                if not result.success:
                    st.error(f"Error processing {result.name}: {result.error_message}")
                    continue
                
                # A/B Comparison View for the first result
                if i == 0:
                    st.subheader(f"Studio Analysis: {result.name}")
                    col_orig, col_proc = st.columns(2)
                    with col_orig:
                        st.image(uploaded_files[0], caption="Original Asset")
                    with col_proc:
                        # Show the last processed image in the main pipeline
                        last_label, last_bytes = result.processed_images[-1]
                        st.image(last_bytes, caption=f"Refined Asset ({last_label})")

                # Handle Exports
                final_image_to_resize = Image.open(io.BytesIO(result.processed_images[-1][1]))
                
                if enable_resizing:
                    for size in target_sizes:
                        resizer = ResizeTask()
                        # Use LANCZOS explicitly for professional scaling
                        resized_img = resizer.execute(final_image_to_resize.copy(), ResizingConfig(target_sizes=[size]))
                        
                        buf = io.BytesIO()
                        resized_img.save(buf, format="PNG", optimize=True)
                        file_name = f"{Path(result.name).stem}_{size.width}x{size.height}.png"
                        zip_file.writestr(file_name, buf.getvalue())
                else:
                    label, img_bytes = result.processed_images[-1]
                    file_name = f"{Path(result.name).stem}_{label}.png"
                    zip_file.writestr(file_name, img_bytes)

        st.success("✨ All assets refined and bundled.")
        st.download_button(
            label="📦 Download Studio Production ZIP",
            data=zip_buffer.getvalue(),
            file_name="processed_assets_pro.zip",
            mime="application/zip"
        )
        
        # Preview first image
        st.subheader("Results Preview")
        cols = st.columns(3)
        # Re-run first for preview (or store in memory)
        # For simplicity in this demo, we'll just show the last processed one if small
        st.info("Download the ZIP to see all processed images and sizes.")
else:
    st.info("Upload images and click 'Process Batch' to start.")
