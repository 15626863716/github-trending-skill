from setuptools import setup, find_packages

with open("README.md", encoding="utf-8") as f:
    long_desc = f.read()

setup(
    name="github-trending-skill",
    version="3.0.0",
    description="GitHub Trending Query Engine ? Codex Skill with 30+ features",
    long_description=long_desc,
    long_description_content_type="text/markdown",
    author="lenovo",
    url="https://github.com/lenovo/github-trending",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "github-trending=github_trending.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    license="MIT",
)
