"""
Operable - WCAG 2.1 Principle 2

User interface components and navigation must be operable.

Guidelines:
- 2.1 Keyboard Accessible: Make all functionality available from a keyboard
- 2.2 Enough Time: Provide users enough time to read and use content
- 2.3 Seizures and Physical Reactions: Do not design content in a way that is known to cause seizures
- 2.4 Navigable: Provide ways to help users navigate, find content, and determine where they are
- 2.5 Input Modalities: Make it easier for users to operate functionality through various inputs beyond keyboard
"""

# Import all guideline modules for easy access
try:
    from .keyboard_accessible import (
    check_keyboard_operable,
    check_no_keyboard_trap,
    check_keyboard_accessibility_level_a,
    check_keyboard_accessibility_level_aa,
    check_keyboard_accessibility_level_aaa
)

    __all__ = [
    'check_keyboard_operable',
    'check_no_keyboard_trap',
    'check_keyboard_accessibility_level_a',
    'check_keyboard_accessibility_level_aa',
    'check_keyboard_accessibility_level_aaa'
]
    
    # Check if newer WCAG 2.1 specific guideline is available
    try:
        from . import input_modalities
        __all__.append('input_modalities')
    except ImportError:
        pass
        
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Operable modules could not be imported: {e}")
    __all__ = []