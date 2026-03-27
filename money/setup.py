from setuptools import setup, find_packages

setup(
    name="crypto-grid-bot",
    version="1.0.0",
    description="Educational Crypto Grid Trading Bot for Binance",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "python-dotenv>=1.0.0",
        "binance-connector>=1.0.0",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "pyyaml>=6.0",
        "flask>=3.0.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "grid-bot=main:main",
            "grid-dashboard=dashboard:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
