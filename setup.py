#!/usr/bin/env python3

from setuptools import setup, find_packages

setup(
    name="sqlcheck-cli",
    version="0.1.0",
    description="SQL query validator, formatter, and analyzer CLI",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    author="Marcus Builds AI",
    author_email="marcus.builds.things@gmail.com",
    url="https://github.com/marcusbuildsthings-droid/sqlcheck",
    packages=find_packages(),
    py_modules=["sqlcheck_cli"],
    install_requires=[
        "click>=8.0.0",
        "sqlparse>=0.4.0",
    ],
    entry_points={
        "console_scripts": [
            "sqlcheck=sqlcheck_cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Software Development :: Quality Assurance",
    ],
    python_requires=">=3.8",
    keywords="sql, validation, formatting, cli, database, query",
)