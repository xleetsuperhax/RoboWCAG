"""
RoboWCAG for Web Accessibility Testing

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
# These will allow users to import from RoboWCAG.perceivable, etc.
from . import perceivable
from . import operable
from . import understandable
from . import robust
from . import utils

# Re-export all keyword functions from submodules for direct access
# This allows users to simply use "Library    RoboWCAG" in Robot Framework

# Import from perceivable
from .perceivable import (
    # Text alternatives
    check_non_text_content,
    check_text_alternatives_level_a,
    check_text_alternatives_level_aa,
    check_text_alternatives_level_aaa,
    # Adaptable
    check_info_and_relationships,
    check_meaningful_sequence,
    check_sensory_characteristics,
    check_orientation,
    check_identify_input_purpose,
    check_identify_purpose,
    check_adaptable_accessibility_level_a,
    check_adaptable_accessibility_level_aa,
    check_adaptable_accessibility_level_aaa,
    # Distinguishable
    check_use_of_color,
    check_audio_control,
    check_contrast_minimum,
    check_resize_text,
    check_images_of_text,
    check_contrast_enhanced,
    check_visual_presentation,
    check_images_of_text_no_exception,
    check_reflow,
    check_non_text_contrast,
    check_text_spacing,
    check_content_on_hover_or_focus,
    check_distinguishable_level_a,
    check_distinguishable_level_aa,
    check_distinguishable_level_aaa
)

# Import from operable
from .operable import (
    # Keyboard accessible
    check_keyboard_operable,
    check_no_keyboard_trap,
    check_keyboard_no_exception,
    check_character_key_shortcuts,
    check_keyboard_accessibility_level_a,
    check_keyboard_accessibility_level_aa,
    check_keyboard_accessibility_level_aaa,
    # Navigable
    check_bypass_blocks,
    check_page_titled,
    check_link_purpose_in_context,
    check_multiple_ways,
    check_headings_and_labels,
    check_focus_visible,
    check_location,
    check_link_purpose_link_only,
    check_section_headings,
    check_navigable_accessibility_level_a,
    check_navigable_accessibility_level_aa,
    check_navigable_accessibility_level_aaa
)

# Import from understandable
from .understandable import (
    # Readable
    check_language_of_page,
    check_language_of_parts,
    check_unusual_words,
    check_abbreviations,
    check_reading_level,
    check_pronunciation,
    check_readable_accessibility_level_a,
    check_readable_accessibility_level_aa,
    check_readable_accessibility_level_aaa,
    # Input assistance
    check_error_identification,
    check_labels_or_instructions,
    check_error_suggestion,
    check_error_prevention_legal,
    check_help,
    check_error_prevention_all,
    check_input_assistance_level_a,
    check_input_assistance_level_aa,
    check_input_assistance_level_aaa
)

# Import from robust
from .robust import (
    check_parsing,
    check_name_role_value,
    check_status_messages,
    check_compatibility_level_a,
    check_compatibility_level_aa
)

# Define a list of all available modules and functions for documentation purposes
__all__ = [
    # Modules
    'perceivable',
    'operable',
    'understandable',
    'robust',
    'utils',
    '__version__',
    # Perceivable - Text alternatives
    'check_non_text_content',
    'check_text_alternatives_level_a',
    'check_text_alternatives_level_aa',
    'check_text_alternatives_level_aaa',
    # Perceivable - Adaptable
    'check_info_and_relationships',
    'check_meaningful_sequence',
    'check_sensory_characteristics',
    'check_orientation',
    'check_identify_input_purpose',
    'check_identify_purpose',
    'check_adaptable_accessibility_level_a',
    'check_adaptable_accessibility_level_aa',
    'check_adaptable_accessibility_level_aaa',
    # Perceivable - Distinguishable
    'check_use_of_color',
    'check_audio_control',
    'check_contrast_minimum',
    'check_resize_text',
    'check_images_of_text',
    'check_contrast_enhanced',
    'check_visual_presentation',
    'check_images_of_text_no_exception',
    'check_reflow',
    'check_non_text_contrast',
    'check_text_spacing',
    'check_content_on_hover_or_focus',
    'check_distinguishable_level_a',
    'check_distinguishable_level_aa',
    'check_distinguishable_level_aaa',
    # Operable - Keyboard accessible
    'check_keyboard_operable',
    'check_no_keyboard_trap',
    'check_keyboard_no_exception',
    'check_character_key_shortcuts',
    'check_keyboard_accessibility_level_a',
    'check_keyboard_accessibility_level_aa',
    'check_keyboard_accessibility_level_aaa',
    # Operable - Navigable
    'check_bypass_blocks',
    'check_page_titled',
    'check_link_purpose_in_context',
    'check_multiple_ways',
    'check_headings_and_labels',
    'check_focus_visible',
    'check_location',
    'check_link_purpose_link_only',
    'check_section_headings',
    'check_navigable_accessibility_level_a',
    'check_navigable_accessibility_level_aa',
    'check_navigable_accessibility_level_aaa',
    # Understandable - Readable
    'check_language_of_page',
    'check_language_of_parts',
    'check_unusual_words',
    'check_abbreviations',
    'check_reading_level',
    'check_pronunciation',
    'check_readable_accessibility_level_a',
    'check_readable_accessibility_level_aa',
    'check_readable_accessibility_level_aaa',
    # Understandable - Input assistance
    'check_error_identification',
    'check_labels_or_instructions',
    'check_error_suggestion',
    'check_error_prevention_legal',
    'check_help',
    'check_error_prevention_all',
    'check_input_assistance_level_a',
    'check_input_assistance_level_aa',
    'check_input_assistance_level_aaa',
    # Robust - Compatible
    'check_parsing',
    'check_name_role_value',
    'check_status_messages',
    'check_compatibility_level_a',
    'check_compatibility_level_aa'
]

def get_guidelines():
    """Return a list of all available WCAG 2.1 guidelines in the library."""
    guidelines = []
    
    # For each principle, collect its guidelines
    for principle in ['perceivable', 'operable', 'understandable', 'robust']:
        principle_module = import_module(f'.{principle}', package='RoboWCAG')
        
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