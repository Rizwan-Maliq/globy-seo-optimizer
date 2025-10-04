# optimize_js.py ( Slim heavy JS + protect DOMPurify)

import os
import re
from bs4 import BeautifulSoup

# Big JS targets to slim down
TARGET_JS = [
    "init.js",
    "jquery.fancybox.js",
    "jquery.min.js",
]

# Scripts that must always stay critical (never slimmed or idled)
CRITICAL_SCRIPTS = [
    "jquery.js",
    "jquery.min.js",
    "init.js",
    "main.js",
    "theme.js",
    "bootstrap.js",
    "wp-",
    "dompurify",   # 🚨 protect DOMPurify always
]

# Regex patterns for slimming JS safely
REMOVE_PATTERNS = [
    r"console\.log\(.*?\);?",         # remove console logs
    r"\/\*[\s\S]*?\*\/",             # remove block comments
    r"//.*",                         # remove inline comments
    r"if\s*\(false\)\s*\{[\s\S]*?\}",  # remove dead branches
]

def slim_js_file(file_path: str):
    """Slim JS file by removing comments, logs, dead code."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        original_size = len(content)

        for pattern in REMOVE_PATTERNS:
            content = re.sub(pattern, "", content, flags=re.MULTILINE)

        # Collapse blank lines
        content = re.sub(r"\n\s*\n", "\n", content)

        new_size = len(content)

        if new_size < original_size:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"🔥 Slimmed {file_path}: {original_size//1024}KB → {new_size//1024}KB")
        else:
            print(f"⏭️ No slimming needed: {file_path}")

    except Exception as e:
        print(f"❌ Failed slimming {file_path}: {e}")

def optimize_js_in_file(file_path: str):
    """Optimize <script> tags inside HTML files."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            html = f.read()

        soup = BeautifulSoup(html, "html.parser")
        changed = False

        for script in soup.find_all("script", src=True):
            src = script["src"].lower()

            # Skip critical scripts (jquery, init, dompurify)
            if any(c in src for c in CRITICAL_SCRIPTS):
                print(f"⏭️ Skipping critical script: {src}")
                continue

            # Force defer on heavy known files
            if any(t in src for t in TARGET_JS):
                script["defer"] = "defer"
                changed = True
                print(f"✅ Forced defer on heavy script: {src}")
                continue

            # Default: move to requestIdleCallback
            new_script = soup.new_tag("script")
            new_script.string = (
                f"requestIdleCallback(function() {{ "
                f"var s=document.createElement('script');"
                f"s.src='{script['src']}';"
                f"document.body.appendChild(s);"
                f"}});"
            )
            script.replace_with(new_script)
            changed = True
            print(f"⏳ Moved to idle load: {src}")

        if changed:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(str(soup))
            print(f"✨ Optimized JS in {file_path}")
        else:
            print(f"⏭️ No changes made in {file_path}")

    except Exception as e:
        print(f"❌ Failed optimizing {file_path}: {e}")

def process_folder(folder: str):
    """Process all HTML + slim down specific JS files."""
    for root, _, files in os.walk(folder):
        for fname in files:
            path = os.path.join(root, fname)

            # Slim targeted heavy JS files
            if any(t in fname for t in TARGET_JS):
                slim_js_file(path)

            # Optimize HTML <script> tags
            if fname.endswith(".html"):
                optimize_js_in_file(path)

def run(folder: str):
    print("🚀 Running JS optimizer (slim heavy JS + protect DOMPurify)...")
    process_folder(folder)
    print("✅ JS optimization completed")
