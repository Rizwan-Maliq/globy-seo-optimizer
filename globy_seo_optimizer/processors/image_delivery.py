# image_delivery.py  (Aggressive + Safe Responsive Optimizer)
import os
from PIL import Image
from bs4 import BeautifulSoup

# 🚫 Logo and brand images to skip (never touch these)
LOGO_KEYWORDS = [
    "starting-logo",
    "site-logo",
    "logo",
    "brand",
    "globy-imaginary-20250714-073732-762.webp"
]

# Target responsive breakpoints
TARGET_WIDTHS = [1920, 1280, 1024, 768, 480, 320]

def is_logo(img_tag):
    """Detect if an image should be skipped (logo/header-related)."""
    src = img_tag.get("src", "").lower()
    cls = " ".join(img_tag.get("class", [])).lower()
    return any(keyword in src or keyword in cls for keyword in LOGO_KEYWORDS)

def compress_and_resize_image(img_path, target_folder):
    """Create multiple responsive compressed variants."""
    try:
        img = Image.open(img_path).convert("RGB")
        basename, ext = os.path.splitext(os.path.basename(img_path))
        if ext.lower() not in [".webp", ".jpg", ".jpeg", ".png"]:
            return None

        original_width, original_height = img.size
        variants = []

        for tw in TARGET_WIDTHS:
            if tw >= original_width:
                continue  # Skip upscaling
            new_height = int(original_height * tw / original_width)
            resized = img.resize((tw, new_height), Image.LANCZOS)
            new_name = f"{basename}-{tw}w.webp"
            new_path = os.path.join(target_folder, new_name)
            resized.save(new_path, "WEBP", quality=70, method=6, optimize=True)
            variants.append((tw, new_name))
        return variants

    except Exception as e:
        print(f"❌ Failed processing {img_path}: {e}")
        return []

def process_html(file_path, base_folder):
    """Inject responsive <picture> tags into HTML (excluding logos)."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "html.parser")

        imgs = soup.find_all("img")
        for img in imgs:
            if is_logo(img):
                print(f"⏭️ Skipping logo: {img.get('src')}")
                continue

            src = img.get("src")
            if not src or not src.lower().endswith((".webp", ".jpg", ".jpeg", ".png")):
                continue

            abs_path = os.path.join(base_folder, src.replace("/", os.sep))
            if not os.path.exists(abs_path):
                continue

            variants = compress_and_resize_image(abs_path, os.path.dirname(abs_path))
            if not variants:
                continue

            # Build <picture> tag with <source> elements
            picture = soup.new_tag("picture")
            for tw, name in sorted(variants, reverse=True):
                source = soup.new_tag("source")
                source["srcset"] = os.path.join(os.path.dirname(src), name).replace("\\", "/")
                source["media"] = f"(max-width: {tw}px)"
                picture.append(source)

            # Add original <img> as fallback
            picture.append(img)
            img.replace_with(picture)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(str(soup))

        print(f"✅ Optimized responsive images in {file_path}")

    except Exception as e:
        print(f"❌ Failed optimizing HTML {file_path}: {e}")

def process_folder(folder):
    """Process all HTML files inside the given folder."""
    for root, _, files in os.walk(folder):
        for file in files:
            if file.endswith(".html"):
                process_html(os.path.join(root, file), folder)

def run(folder):
    print("🚀 Running Image Delivery Optimizer (responsive, logo-protected)...")
    process_folder(folder)
    print("✅ Image optimization completed successfully.")
