# lcp_request_delivery.py 
import os
from bs4 import BeautifulSoup

# Classes/IDs that often indicate LCP elements (hero sections, banners)
LCP_HINT_CLASSES = [
    "hero", "hero-image", "banner", "main-banner",
    "lcp", "featured", "highlight", "headline"
]
LCP_HINT_TAGS = ["h1", "h2", "picture"]

# Safelist (never touch these)
SAFE_EXCLUDE = [
    "starting-logo", "logo", "site-logo", "dark-version", "skip-lazy"
]

def process_html(file_path: str):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()
        soup = BeautifulSoup(html, "html.parser")

        head = soup.head
        if not head:
            return

        preloaded = set()

        # 1. Find likely hero/LCP images
        for img in soup.find_all("img"):
            classes = img.get("class", [])
            src = img.get("src")
            if not src:
                continue

            # Skip excluded images (logo, etc.)
            if any(c in SAFE_EXCLUDE for c in classes):
                continue

            # Only target big hero/banner/LCP images
            if any(c in LCP_HINT_CLASSES for c in classes) or "hero" in src or "banner" in src:
                # Apply fetchpriority=high to speed up discovery
                if not img.has_attr("fetchpriority"):
                    img["fetchpriority"] = "high"
                    print(f"🚀 Added fetchpriority=high to {src}")

                # Add preload tag in <head>
                if src not in preloaded:
                    preload_tag = soup.new_tag("link", rel="preload", as_="image", href=src, fetchpriority="high")
                    head.append(preload_tag)
                    preloaded.add(src)
                    print(f"✨ Preloading hero/LCP image: {src}")

                break  # Only mark the first big hero image (likely LCP)

        # 2. Find first H1 (text LCP candidate)
        h1 = soup.find("h1")
        if h1 and h1.string and len(h1.string) > 10:
            # Ensure fonts load early if used
            for link in soup.find_all("link", rel="stylesheet"):
                href = link.get("href", "")
                if "font" in href or "googleapis" in href:
                    if href not in preloaded:
                        preload_tag = soup.new_tag("link", rel="preload", as_="style", href=href)
                        preload_tag["onload"] = "this.onload=null;this.rel='stylesheet'"
                        head.append(preload_tag)
                        preloaded.add(href)
                        print(f"✨ Preloading font/CSS for H1: {href}")

        # 3. Save updated HTML
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(str(soup))

    except Exception as e:
        print(f"❌ Failed to process {file_path}: {e}")


def process_folder(folder: str):
    for root, _, files in os.walk(folder):
        for fn in files:
            if fn.endswith(".html"):
                process_html(os.path.join(root, fn))


def run(folder: str):
    print("🚀 Running LCP Request Discovery optimizer (with fetchpriority)...")
    process_folder(folder)
    print("✅ LCP optimization complete")
