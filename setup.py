#!/usr/bin/env python3
from setuptools import setup, find_packages

setup(
    name="tikdam",
    version="1.0.0",
    description="Minimalist hacker-style Instagram profile intelligence and OSINT analyzer",
    author="Fayiz Banday",
    packages=find_packages(),
    package_data={"tikdam": ["*.json"]},
    include_package_data=True,
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "tikdam = tikdam.cli:main",
        ],
    },
)
