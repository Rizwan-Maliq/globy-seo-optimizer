# setup.py — Installer for Globy SEO Optimizer

from setuptools import setup, find_packages

setup(
    name="globy_seo_optimizer",
    version="0.1.0",
    author="Your Name",
    description="A reusable Python module for automating SEO optimization — HTML, CSS, JS, and images.",
    packages=find_packages(),
    install_requires=[
        "beautifulsoup4>=4.9.3",
        "pillow>=9.0.0"
    ],
    python_requires=">=3.8",
    include_package_data=True,
    license="MIT",
    keywords=["seo", "optimizer", "web-performance", "automation"],
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Libraries",
        "Intended Audience :: Developers"
    ],
)
