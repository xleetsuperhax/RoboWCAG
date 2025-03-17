"""
Utility Modules for WCAG Testing Library

This package contains utility functions and classes used across the library
for common tasks such as HTML element finding, attribute validation, and
standardized logging.
"""

try:
    from . import element_finder
    from . import attribute_validator
    from . import wcag_logger
    
    # Define available modules for documentation
    __all__ = [
        'element_finder',
        'attribute_validator',
        'wcag_logger'
    ]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Utility modules could not be imported: {e}")
    __all__ = []