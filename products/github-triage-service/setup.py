#!/usr/bin/env python3
"""GitHub Triage Service - Automated PR review and issue triage."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="github-triage-service",
    version="1.0.0",
    author="Saori",
    author_email="saori-san@zohomail.com",
    description="AI-powered GitHub PR review and issue triage automation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/saori-san/github-triage-service",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "openclaw>=0.9.0",
        "requests>=2.28.0",
        "pyyaml>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "github-triage=github_triage.cli:main",
        ],
    },
)
