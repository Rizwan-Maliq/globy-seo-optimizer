# globy_seo_optimizer/processors/font_display.py
import os
from bs4 import BeautifulSoup

def process_folder(folder: str):
    """
    Add font-display=swap to Google Fonts.
    """
    for root, _, files in os.walk(folder):
        for fname in files:
            if fname.endswith(".html"):
                path = os.path.join(root, fname)
                with open(path, "r", encoding="utf-8") as f:
                    soup = BeautifulSoup(f.read(), "html.parser")

                for link in soup.find_all("link", href=True):
                    if "fonts.googleapis.com" in link["href"]:
                        if "display=swap" not in link["href"]:
                            link["href"] += "&display=swap"

                with open(path, "w", encoding="utf-8") as f:
                    f.write(str(soup))

                print(f"✅ Font display fixed in {fname}")

def run(folder: str):
    process_folder(folder)
