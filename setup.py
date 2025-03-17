#!/usr/bin/env python
"""
Setup script for RoboWCAG.
"""

from setuptools import setup, find_packages
import os

# Get the version from the version.py file
version_file = os.path.join('src', 'RoboWCAG', 'version.py')
version_info = {}
with open(version_file, 'r') as f:
    # Execute the file to get the __version__ variable
    exec(f.read())

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

version = version_info['__version__']

setup(
    name='RoboWCAG',
    version=version,
    description='A library for testing web content against WCAG 2.1 accessibility guidelines',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Roni Georgiev',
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