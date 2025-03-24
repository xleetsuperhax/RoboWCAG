#!/usr/bin/env python
"""
Setup script for RoboWCAG.
"""

from setuptools import setup, find_packages
import os

# Version as a simple variable instead of reading from a file
__version__ = '0.1.0'

# Check if README exists before trying to read it
readme_path = 'README.md'
long_description = ''
if os.path.exists(readme_path):
    with open(readme_path, 'r', encoding='utf-8') as f:
        long_description = f.read()

setup(
    name='RoboWCAG',
    version=__version__,
    description='A library for testing web content against WCAG 2.1 accessibility guidelines',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Roni Sheitanov',
    author_email='your.email@example.com',
    url='https://github.com/xleetsuperhax/RoboWCAG',
    package_dir={'': 'src'},
    packages=find_packages(where='src'),
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.6',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Topic :: Software Development :: Testing',
        'Topic :: Software Development :: Quality Assurance',
    ],
    python_requires='>=3.6',
    install_requires=[
        'beautifulsoup4>=4.9.0',
        'requests>=2.25.0',
        'robotframework>=4.0.0'
    ],
    extras_require={
        'dev': [
            'pytest>=6.0.0',
            'pylint>=2.7.0',
            'black>=21.5b2',
        ],
    },
)