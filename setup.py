"""
MiniTel-Lite client setup configuration
"""

from setuptools import setup, find_packages
from minitel_quest import __version__

setup(
    name="minitel-quest",
    version=__version__,
    description="MiniTel-Lite Override Code Retrieval System",
    author="Agent LIGHTMAN",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "pytest==7.4.2",
        "pytest-cov==4.1.0",
        "black==23.9.1",
        "pylint==3.0.0",
        "python-dotenv==1.0.0",
        "urwid==2.1.2",
        "blessed==1.20.0",
        "structlog==23.1.0",
        "python-json-logger==2.0.7"
    ],
    entry_points={
        "console_scripts": [
            "minitel-client=minitel_quest.scripts.run_client:main",
            "minitel-replay=minitel_quest.scripts.run_replay:main"
        ]
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: System Administrators",
        "License :: Other/Proprietary License",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities"
    ]
)
