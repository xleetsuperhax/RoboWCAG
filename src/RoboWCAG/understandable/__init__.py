"""
Understandable - WCAG 2.1 Principle 3

Information and the operation of user interface must be understandable.

Guidelines:
- 3.1 Readable: Make text content readable and understandable
- 3.2 Predictable: Make Web pages appear and operate in predictable ways
- 3.3 Input Assistance: Help users avoid and correct mistakes
"""

# Import all guideline modules for easy access
try:
    from .readable import (
        check_language_of_page,
        check_language_of_parts,
        check_unusual_words,
        check_abbreviations,
        check_reading_level,
        check_pronunciation,
        check_readable_accessibility_level_a,
        check_readable_accessibility_level_aa,
        check_readable_accessibility_level_aaa

    )
    # Note: predictable is not implemented yet
    # from .predictable import predictable
    from .input_assistance import (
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
    
    # Define available modules for documentation
    __all__ = [
        'check_language_of_page',
        'check_language_of_parts',
        'check_unusual_words',
        'check_abbreviations',
        'check_reading_level',
        'check_pronunciation',
        'check_readable_accessibility_level_a',
        'check_readable_accessibility_level_aa',
        'check_readable_accessibility_level_aaa',
        'check_error_identification',
        'check_labels_or_instructions',
        'check_error_suggestion',
        'check_error_prevention_legal',
        'check_help',
        'check_error_prevention_all',
        'check_input_assistance_level_a',
        'check_input_assistance_level_aa',
        'check_input_assistance_level_aaa'
    ]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Understandable modules could not be imported: {e}")
    __all__ = []