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
    from . import readable
    from . import predictable
    from . import input_assistance
    
    # Define available modules for documentation
    __all__ = [
        'readable',
        'predictable',
        'input_assistance'
    ]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Understandable modules could not be imported: {e}")
    __all__ = []