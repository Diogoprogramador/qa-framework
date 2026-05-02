"""
Setup script for QA Framework
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="qa-framework",
    version="1.0.0",
    author="Diogo",
    author_email="diogo@example.com",
    description="Framework completo de Quality Assurance para testes automatizados",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/qa-framework",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
            "isort>=5.10.0",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.0.0",
        ],
        "performance": [
            "psutil>=5.9.0",
            "memory-profiler>=0.60.0",
            "pytest-benchmark>=4.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "qa-framework=qa_framework.cli:main",
            "qa-test=qa_framework.runner:main",
            "qa-report=qa_framework.reporting:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="testing qa quality-assurance automation framework unit-tests integration-tests",
    project_urls={
        "Bug Reports": "https://github.com/your-username/qa-framework/issues",
        "Source": "https://github.com/your-username/qa-framework",
        "Documentation": "https://qa-framework.readthedocs.io/",
    },
)
