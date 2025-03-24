"""
Utility Modules for WCAG Testing Library

This package contains utility functions and classes used across the library
for common tasks such as HTML element finding, attribute validation, and
standardized logging.
"""

try:
    from .html_extractor import extract_html, extract_and_parse, get_current_page_html
    from .element_finder import find_interactive_elements, find_form_controls, find_images
    from .attribute_validator import validate_alt_text, validate_lang_attribute
    from .wcag_logger import get_wcag_logger, WCAGCriteria

    __all__ = [
        'extract_html', 'extract_and_parse', 'get_current_page_html',
        'find_interactive_elements', 'find_form_controls', 'find_images',
        'validate_alt_text', 'validate_lang_attribute',
        'get_wcag_logger', 'WCAGCriteria'
]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Utility modules could not be imported: {e}")
    __all__ = []