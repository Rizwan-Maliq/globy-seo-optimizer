# purge_css.py
import os
import re
from bs4 import BeautifulSoup

# Expanded safelist to preserve header/logo/menu + theme critical parts
SAFE_CLASSES = [
    # Header / Logo
    "starting-logo", "dark-version", "skip-lazy", "logo", "site-logo", "navbar", "nav", "menu",
    # Layout
    "header", "footer", "content", "container", "row", "col", "section", "wrapper",
    # Buttons
    "btn", "button", "primary", "secondary", "active", "open", "show", "hidden",
    # States & text
    "title", "subtitle", "text", "highlight", "current", "selected", "hover", "focus",
    # Animations/plugins
    "fancybox", "flickity", "carousel", "slider", "slick", "js_composer",
]

SAFE_IDS = ["header", "footer", "navbar", "logo", "main", "page"]

SAFE_TAGS = [
    "html", "body", "head", "meta", "link", "script", "style",
    "div", "span", "p", "a", "ul", "li", "img", "h1", "h2", "h3"
]

# Critical theme CSS that we never purge
KEEP_FILES = [
    "style.css",
    "globy-dynamic-styles", "globy-dynamic-styles-multi-id",
    "grid-system.css", "responsive.css", "skin-material.css",
    "header-layout", "core.css"
]

def purge_css_in_folder(folder: str):
    used_classes, used_ids, used_tags = set(), set(), set()

    # Collect selectors from HTML
    for root, _, files in os.walk(folder):
        for fn in files:
            if fn.endswith(".html"):
                try:
                    with open(os.path.join(root, fn), "r", encoding="utf-8") as f:
                        soup = BeautifulSoup(f.read(), "html.parser")
                        for tag in soup.find_all(True):
                            used_tags.add(tag.name)
                            if tag.get("class"):
                                used_classes.update(tag["class"])
                            if tag.get("id"):
                                used_ids.add(tag["id"])
                except Exception as e:
                    print(f"❌ Failed parsing {fn}: {e}")

    # Merge safelists
    used_classes.update(SAFE_CLASSES)
    used_ids.update(SAFE_IDS)
    used_tags.update(SAFE_TAGS)

    print(f"🎯 Keeping {len(used_classes)} classes, {len(used_ids)} IDs, {len(used_tags)} tags (Stage 18).")

    class_pattern = re.compile(r"\.([a-zA-Z0-9_-]+)")
    id_pattern = re.compile(r"#([a-zA-Z0-9_-]+)")
    tag_pattern = re.compile(r"^([a-zA-Z0-9_-]+)")

    # Process CSS files
    for root, _, files in os.walk(folder):
        for fn in files:
            if fn.endswith(".css"):
                if any(skip in fn for skip in KEEP_FILES):
                    print(f"⏭️ Skipping purge for critical file: {fn}")
                    continue

                path = os.path.join(root, fn)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        css = f.read()

                    kept_rules = []
                    for rule in css.split("}"):
                        selector = rule.strip().split("{")[0]
                        if not selector:
                            continue
                        keep = False
                        for sel in selector.split(","):
                            sel = sel.strip()
                            for m in class_pattern.findall(sel):
                                if m in used_classes:
                                    keep = True
                            for m in id_pattern.findall(sel):
                                if m in used_ids:
                                    keep = True
                            m = tag_pattern.match(sel)
                            if m and m.group(1) in used_tags:
                                keep = True
                        if keep:
                            kept_rules.append(rule + "}")

                    with open(path, "w", encoding="utf-8") as f:
                        f.write("\n".join(kept_rules))

                    print(f"✅ Purged {fn}: kept {len(kept_rules)} rules")
                except Exception as e:
                    print(f"❌ Failed purging {fn}: {e}")

def process_folder(folder: str):
    purge_css_in_folder(folder)

def run(folder: str):
    process_folder(folder)
    print("✅ PurgeCSS completed safely")
