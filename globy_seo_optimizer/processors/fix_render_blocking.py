import os
from bs4 import BeautifulSoup

# CSS files we must NOT convert (critical theme files)
KEEP_BLOCKING = [
    "style.css",
    "globy-dynamic-styles",
    "globy-child/style.css",
]

def optimize_css_links(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    links = soup.find_all("link", rel="stylesheet")

    for link in links:
        href = link.get("href", "")
        if not href:
            continue

        # skip critical CSS files
        if any(core in href for core in KEEP_BLOCKING):
            print(f"⏭️ Keeping blocking: {href}")
            continue

        # convert to preload with async load trick
        preload_tag = soup.new_tag("link")
        preload_tag.attrs = {
            "rel": "preload",
            "as": "style",
            "href": href,
            "onload": "this.onload=null;this.rel='stylesheet'"
        }

        # noscript fallback
        noscript_tag = soup.new_tag("noscript")
        fallback_link = soup.new_tag("link", rel="stylesheet", href=href)
        noscript_tag.append(fallback_link)

        link.replace_with(preload_tag)
        preload_tag.insert_after(noscript_tag)

        print(f"✅ Converted to preload: {href}")

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(str(soup))

def process_folder(folder):
    for root, _, files in os.walk(folder):
        for file in files:
            if file.endswith(".html"):
                file_path = os.path.join(root, file)
                print(f"Optimizing: {file_path}")
                optimize_css_links(file_path)

def run(folder: str):
    process_folder(folder)
    print("✅ Render blocking CSS links have been optimized safely!")
