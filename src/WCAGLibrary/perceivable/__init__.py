"""
Perceivable - WCAG 2.1 Principle 1

Information and user interface components must be presentable to users
in ways they can perceive.

Guidelines:
- 1.1 Text Alternatives: Provide text alternatives for any non-text content
- 1.2 Time-based Media: Provide alternatives for time-based media
- 1.3 Adaptable: Create content that can be presented in different ways without losing information
- 1.4 Distinguishable: Make it easier for users to see and hear content
"""

# Import all guideline modules for easy access
try:
    from . import text_alternatives
    from . import time_based_media
    from . import adaptable
    from . import distinguishable

    # Define available modules for documentation
    __all__ = [
        'text_alternatives',
        'time_based_media',
        'adaptable',
        'distinguishable'
    ]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Perceivable modules could not be imported: {e}")
    __all__ = []