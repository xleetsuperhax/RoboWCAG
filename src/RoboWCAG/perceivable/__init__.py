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
    from .text_alternatives import (
        check_non_text_content,
        check_text_alternatives_level_a,
        check_text_alternatives_level_aa,
        check_text_alternatives_level_aaa
    )
    # Note: time_based_media is not implemented yet
    # from .time_based_media import time_based_media
    from .adaptable import (
        check_info_and_relationships,
        check_meaningful_sequence,
        check_sensory_characteristics,
        check_orientation,
        check_identify_input_purpose,
        check_identify_purpose,
        check_adaptable_accessibility_level_a,
        check_adaptable_accessibility_level_aa,
        check_adaptable_accessibility_level_aaa
    )
    from .distinguishable import (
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

    # Define available modules for documentation
    __all__ = [
        'check_non_text_content',
        'check_text_alternatives_level_a',
        'check_text_alternatives_level_aa',
        'check_text_alternatives_level_aaa',
        'check_info_and_relationships',
        'check_meaningful_sequence',
        'check_sensory_characteristics',
        'check_orientation',
        'check_identify_input_purpose',
        'check_identify_purpose',
        'check_adaptable_accessibility_level_a',
        'check_adaptable_accessibility_level_aa',
        'check_adaptable_accessibility_level_aaa',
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
        'check_distinguishable_level_aaa'
    ]
except ImportError as e:
    # Handle case where not all modules are implemented yet
    import warnings
    warnings.warn(f"Some Perceivable modules could not be imported: {e}")
    __all__ = []