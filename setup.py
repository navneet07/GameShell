#!/usr/bin/env python3
"""
Setup script for Play Matrix CLI
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text() if readme_path.exists() else ""

setup(
    name="play-matrix",
    version="1.0.0",
    description="Terminal Games Launcher - Manage and play terminal-based games",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Play Matrix",
    author_email="playmatrix@example.com",
    url="https://github.com/username/play-matrix",
    py_modules=["play_matrix"],
    python_requires=">=3.6",
    entry_points={
        "console_scripts": [
            "play-matrix=play_matrix:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Games/Entertainment",
        "Topic :: System :: Shells",
    ],
    keywords="games terminal cli launcher matrix",
    install_requires=[
        # No external dependencies - uses only standard library
    ],
)
