# seo_optimizer.py (Stage 17 order)
import os
from .processors import (
    font_display,
    purge_css,
    fix_render_blocking,
    optimize_js,
    image_delivery,
    lcp_request_delivery,
)

class SeoOptimizer:
    def __init__(self, folder: str = None, html_site: str = None):
        self.folder = folder
        self.html_site = html_site

    def font_display(self):
        if self.folder:
            font_display.run(self.folder)

    def purge_css(self):
        if self.folder:
            purge_css.run(self.folder)

    def fix_render_blocking(self):
        if self.folder:
            fix_render_blocking.run(self.folder)

    def optimize_js(self):
        if self.folder:
            optimize_js.run(self.folder)

    def image_delivery(self):
        if self.folder:
            image_delivery.run(self.folder)

    def lcp_request_delivery(self):
        if self.folder:
            lcp_request_delivery.run(self.folder)

    def all(self):
        print("🚀 Running SEO optimization ...")
        self.font_display()
        self.purge_css()
        self.fix_render_blocking()
        self.optimize_js()
        self.image_delivery()
        self.lcp_request_delivery()
        print("✅ SEO optimization complete!")
