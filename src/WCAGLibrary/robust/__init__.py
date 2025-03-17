"""
Robust - WCAG 2.1 Principle 4

Content must be robust enough that it can be interpreted reliably by a wide
variety of user agents, including assistive technologies.

Guidelines:
- 4.1 Compatible: Maximize compatibility with current and future user agents, including assistive technologies
"""

# Import the guideline module
try:
    from . import compatible
    
    # Define available modules for documentation
    __all__ = ['compatible']
except ImportError as e:
    # Handle case where the module is not implemented yet
    import warnings
    warnings.warn(f"Robust module could not be imported: {e}")
    __all__ = []