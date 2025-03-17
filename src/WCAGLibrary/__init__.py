"""
WCAG Test Library for Web Accessibility Testing

This library provides tools for testing web content against the Web Content Accessibility
Guidelines (WCAG) 2.1 standard. It is organized according to the four main principles:

1. Perceivable: Information and user interface components must be presentable to users
   in ways they can perceive.
2. Operable: User interface components and navigation must be operable.
3. Understandable: Information and the operation of the user interface must be understandable.
4. Robust: Content must be robust enough that it can be interpreted by a wide variety
   of user agents, including assistive technologies.

Each module provides functions to test specific success criteria within these principles.
"""

import sys
import os
from importlib import import_module

# Library version
from .version import __version__

# Add the parent directory to sys.path for relative imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import principle modules to make them available from the library root
# These will allow users to import from WCAGLibrary.perceivable, etc.
from . import perceivable
from . import operable
from . import understandable
from . import robust
from . import utils

# Define a list of all available modules for documentation purposes
__all__ = [
    'perceivable',
    'operable',
    'understandable',
    'robust',
    'utils',
    '__version__'
]

def get_guidelines():
    """Return a list of all available WCAG 2.1 guidelines in the library."""
    guidelines = []
    
    # For each principle, collect its guidelines
    for principle in ['perceivable', 'operable', 'understandable', 'robust']:
        principle_module = import_module(f'.{principle}', package='WCAGLibrary')
        
        # Get all modules (guidelines) in the principle
        principle_dir = os.path.dirname(principle_module.__file__)
        for filename in os.listdir(principle_dir):
            if (filename.endswith('.py') and 
                not filename.startswith('__') and 
                filename != '__init__.py'):
                guideline_name = filename[:-3]  # Remove .py extension
                guidelines.append(f"{principle}.{guideline_name}")
    
    return sorted(guidelines)

def get_principle_name(principle_code):
    """Get the full name of a principle based on its code (1-4)."""
    names = {
        '1': 'Perceivable',
        '2': 'Operable',
        '3': 'Understandable',
        '4': 'Robust'
    }
    return names.get(principle_code, 'Unknown')

def get_guideline_name(guideline_code):
    """Get the full name of a guideline based on its code (e.g., "1.1")."""
    names = {
        '1.1': 'Text Alternatives',
        '1.2': 'Time-based Media',
        '1.3': 'Adaptable',
        '1.4': 'Distinguishable',
        '2.1': 'Keyboard Accessible',
        '2.2': 'Enough Time',
        '2.3': 'Seizures and Physical Reactions',
        '2.4': 'Navigable',
        '2.5': 'Input Modalities',
        '3.1': 'Readable',
        '3.2': 'Predictable',
        '3.3': 'Input Assistance',
        '4.1': 'Compatible'
    }
    return names.get(guideline_code, 'Unknown')