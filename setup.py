"""Setup module for the ecommerce_institution_service package.

This module provides packaging configuration for the ecommerce_institution_service
library, which implements institution-related business logic including
file uploads, email notifications, slug generation and SQLAlchemy-backed
persistence.

The docstrings and metadata follow Google style conventions.
"""

import os
from setuptools import setup, find_packages


def read_long_description():
    """Read long description from README.md if present.

    Returns:
        str: README contents or an empty string if README.md is missing.
    """
    readme_path = os.path.join(os.path.dirname(__file__), "README.md")
    if os.path.exists(readme_path):
        with open(readme_path, "r", encoding="utf-8") as fh:
            return fh.read()
    return ""


setup(
    name="ecommerce_institution_service",
    version="0.1.0",
    description="Institution service: business logic for creating, updating and managing institutions.",
    long_description=read_long_description(),
    long_description_content_type="text/markdown",
    url="https://github.com/muratcezan/ecommerce_institution_service",
    author="Murat CEZAN",
    author_email="muratcezan@gmail.com",
    license="MIT",
    packages=find_packages(include=["services", "services.*"]),
    install_requires=[
        "Flask>=2.0",
        "SQLAlchemy>=1.4",
        "python-slugify>=8.0.0",
        "Werkzeug>=2.0",
        "ecommerce_email @ git+https://github.com/muratcezan/ecommerce_email.git@main",
        "image_upload_service @ git+https://github.com/muratcezan/ecommerce_image_upload_service.git@main",
        "shared_db @ git+https://github.com/muratcezan/ecommerce_shared_db.git@main",
    ],
    python_requires=">=3.9",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Framework :: Flask",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    include_package_data=True,
)
