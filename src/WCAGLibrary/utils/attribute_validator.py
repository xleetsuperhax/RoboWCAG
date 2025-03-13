#!/usr/bin/env python3
"""
attribute_validator.py - Utility module for validating HTML attributes against WCAG requirements

This module provides functions that validate various HTML attributes to ensure
they meet WCAG accessibility requirements. It's designed to be used by all WCAG
checker modules to ensure consistent attribute validation across the library.
"""

import re
import logging
import urllib.parse
from typing import List, Dict, Any, Optional, Union, Callable, Tuple, Set
from bs4 import BeautifulSoup, Tag

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def validate_alt_text(alt_text: str) -> Dict[str, Any]:
    """
    Validate an image alt text attribute value for quality and WCAG compliance.
    
    Args:
        alt_text: The alt text to validate
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_empty': False,
        'is_filename': False,
        'is_placeholder': False,
        'is_redundant': False,
        'is_too_long': False,
        'has_redundant_phrases': False,
        'has_image_word': False,
        'score': 0,  # 0-10 scale, higher is better
        'issues': [],
        'recommendations': []
    }
    
    # Empty alt check
    if not alt_text or not alt_text.strip():
        result['is_empty'] = True
        result['issues'].append('Alt text is empty')
        result['recommendations'].append('Add descriptive alt text or use empty alt (alt="") for decorative images')
        return result

def validate_iframe_title(title: str) -> Dict[str, Any]:
    """
    Validate if an iframe title is appropriate.
    
    Args:
        title: iframe title attribute
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_present': bool(title),
        'is_descriptive': False,
        'issues': [],
        'recommendations': []
    }
    
    if not title or not title.strip():
        result['issues'].append('Missing or empty title attribute on iframe')
        result['recommendations'].append('Add a descriptive title attribute to the iframe')
        return result
    
    title = title.strip()
    
    # Check for descriptive title
    if len(title) < 4:
        result['issues'].append('Iframe title is too short to be descriptive')
        result['recommendations'].append('Provide a more descriptive title that explains the iframe\'s purpose or content')
    elif title.lower() in ['iframe', 'frame', 'document', 'embedded content', 'embedded document']:
        result['issues'].append(f'Iframe has generic title: "{title}"')
        result['recommendations'].append('Provide a more specific title that describes the iframe\'s purpose or content')
    else:
        result['is_descriptive'] = True
    
    return result

def validate_id_attribute(id_value: str, soup: BeautifulSoup = None) -> Dict[str, Any]:
    """
    Validate an ID attribute for uniqueness and proper format.
    
    Args:
        id_value: ID attribute value
        soup: BeautifulSoup object to check for uniqueness (optional)
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'is_unique': True,  # Assume unique unless soup is provided and we check
        'issues': [],
        'recommendations': []
    }
    
    if not id_value or not id_value.strip():
        result['issues'].append('Empty ID attribute')
        result['recommendations'].append('Provide a non-empty, valid ID value')
        return result
    
    id_value = id_value.strip()
    
    # Check ID format (must start with letter, can contain letters, digits, hyphens, underscores, etc.)
    id_pattern = re.compile(r'^[a-zA-Z][a-zA-Z0-9_\-:\.]*
    
    alt_text = alt_text.strip()
    
    # Check alt text length
    if len(alt_text) > 100:
        result['is_too_long'] = True
        result['issues'].append('Alt text is too long (exceeds 100 characters)')
        result['recommendations'].append('Make alt text more concise, focusing on key information')
    
    # Check if alt text is just a filename
    if re.match(r'^[\w\-]+\.(jpg|jpeg|png|gif|webp|svg)$', alt_text, re.IGNORECASE):
        result['is_filename'] = True
        result['issues'].append('Alt text appears to be a filename')
        result['recommendations'].append('Replace with descriptive alt text that conveys the image\'s purpose')
    
    # Check for placeholder alt text
    placeholder_patterns = [
        r'image\s*\d*',
        r'picture\s*\d*',
        r'photo\s*\d*',
        r'placeholder',
        r'img\d*',
        r'untitled',
        r'dsc\d+',
        r'screenshot',
        r'^#+$',
        r'^_+$',
        r'^\.+$'
    ]
    
    for pattern in placeholder_patterns:
        if re.match(pattern, alt_text, re.IGNORECASE):
            result['is_placeholder'] = True
            result['issues'].append('Alt text appears to be a placeholder or generic description')
            result['recommendations'].append('Replace with descriptive alt text that conveys the image\'s purpose')
            break
    
    # Check for redundant phrases
    redundant_phrases = [
        'image of', 'picture of', 'photo of', 'photograph of',
        'graphic of', 'screenshot of', 'logo of', 'icon of'
    ]
    
    for phrase in redundant_phrases:
        if phrase in alt_text.lower():
            result['has_redundant_phrases'] = True
            result['has_image_word'] = True
            result['issues'].append(f'Alt text contains redundant phrase: "{phrase}"')
            result['recommendations'].append('Remove redundant phrases like "image of" or "picture of"')
            break
    
    # Detect redundant alt text (exactly matches adjacent or parent text)
    result['is_redundant'] = False  # This is usually checked separately with surrounding context
    
    # Calculate score
    score = 10  # Start with max score
    
    if result['is_empty']:
        score = 0  # Empty alt is the worst case (except for decorative)
    elif result['is_filename']:
        score -= 8
    elif result['is_placeholder']:
        score -= 7
    
    if result['is_too_long']:
        score -= 2
    
    if result['has_redundant_phrases']:
        score -= 1
    
    if result['is_redundant']:
        score -= 3
    
    # Ensure score is in range 0-10
    result['score'] = max(0, min(10, score))
    
    return result

def validate_form_labels(element: Tag, soup: BeautifulSoup) -> Dict[str, Any]:
    """
    Validate if a form element has proper accessible labels.
    
    Args:
        element: The form element to validate
        soup: BeautifulSoup object for the document
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_label_element': False,
        'has_aria_label': False,
        'has_aria_labelledby': False,
        'has_title': False,
        'has_placeholder': False,
        'is_properly_labeled': False,
        'accessible_name': None,
        'issues': [],
        'recommendations': []
    }
    
    # Skip submit/reset/button/hidden/image types as they have implicit labels
    if element.name == 'input' and element.get('type', '').lower() in ['submit', 'reset', 'button', 'hidden', 'image']:
        result['is_properly_labeled'] = True
        return result
    
    # Method 1: Associated label element via 'for' attribute
    if element.get('id'):
        label = soup.find('label', attrs={'for': element['id']})
        if label and label.get_text().strip():
            result['has_label_element'] = True
            result['accessible_name'] = label.get_text().strip()
    
    # Method 2: Control within label element
    if not result['has_label_element']:
        parent_label = element.find_parent('label')
        if parent_label and parent_label.get_text().strip():
            result['has_label_element'] = True
            result['accessible_name'] = parent_label.get_text().strip()
    
    # Method 3: aria-labelledby
    if element.get('aria-labelledby'):
        result['has_aria_labelledby'] = True
        label_ids = element['aria-labelledby'].split()
        
        label_texts = []
        for label_id in label_ids:
            labeling_element = soup.find(id=label_id)
            if labeling_element and labeling_element.get_text().strip():
                label_texts.append(labeling_element.get_text().strip())
        
        if label_texts:
            result['accessible_name'] = ' '.join(label_texts)
    
    # Method 4: aria-label attribute
    if element.get('aria-label') and element['aria-label'].strip():
        result['has_aria_label'] = True
        if not result['accessible_name']:
            result['accessible_name'] = element['aria-label'].strip()
    
    # Method 5: title attribute (fallback)
    if element.get('title') and element['title'].strip():
        result['has_title'] = True
        if not result['accessible_name']:
            result['accessible_name'] = element['title'].strip()
    
    # Method 6: placeholder (not sufficient for WCAG AA but helps in some cases)
    if element.get('placeholder') and element['placeholder'].strip():
        result['has_placeholder'] = True
    
    # Determine if properly labeled
    result['is_properly_labeled'] = (
        result['has_label_element'] or 
        result['has_aria_label'] or 
        result['has_aria_labelledby']
    )
    
    # Generate issues and recommendations
    if not result['is_properly_labeled']:
        if result['has_title'] and not (result['has_label_element'] or result['has_aria_label'] or result['has_aria_labelledby']):
            result['issues'].append('Form control only has title attribute and no proper label')
            result['recommendations'].append('Add a label element with a "for" attribute matching the control\'s id')
        elif result['has_placeholder'] and not (result['has_label_element'] or result['has_aria_label'] or result['has_aria_labelledby']):
            result['issues'].append('Form control only has placeholder attribute and no proper label')
            result['recommendations'].append('Add a label in addition to the placeholder text')
        else:
            result['issues'].append('Form control has no accessible name')
            result['recommendations'].append('Add an associated label element or aria-label/aria-labelledby attributes')
    
    return result

def validate_link_text(link: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate if a link has proper accessible text.
    
    Args:
        link: Link data dictionary (from element_finder.find_links())
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_labeled': False,
        'has_descriptive_text': False,
        'is_empty': False,
        'is_url': False,
        'is_generic': False,
        'has_contextual_info': False,
        'opens_new_window': False,
        'new_window_warning': False,
        'issues': [],
        'recommendations': []
    }
    
    # Check if the link opens in a new window
    result['opens_new_window'] = link.get('opens_new_window', False)
    result['new_window_warning'] = link.get('has_new_window_warning', False)
    
    # Check for empty link text
    if not link.get('text', '').strip() and not link.get('aria_label', '').strip() and not link.get('img_alt', ''):
        result['is_empty'] = True
        result['issues'].append('Link has no accessible text')
        result['recommendations'].append('Add descriptive text to the link or use aria-label')
        return result
    
    # Get effective link text from text, aria-label, or img alt text
    effective_text = ''
    if link.get('text', '').strip():
        effective_text = link['text'].strip()
    elif link.get('aria_label', ''):
        effective_text = link['aria_label']
    elif link.get('has_img', False) and link.get('img_alt', ''):
        effective_text = link['img_alt']
    
    # Check if link text is URL
    if effective_text.startswith(('http://', 'https://', 'www.')):
        result['is_url'] = True
        result['issues'].append('Link text is a URL')
        result['recommendations'].append('Replace URL with descriptive text that indicates the link\'s purpose')
    
    # Check for generic link text
    generic_texts = [
        'click here', 'click', 'here', 'this link', 'link', 'this page', 
        'more', 'read more', 'details', 'this', 'go', 'go to', 'view',
        'learn more', 'continue', 'continue reading', 'download', 'link'
    ]
    
    if effective_text.lower() in generic_texts:
        result['is_generic'] = True
        result['issues'].append(f'Link text "{effective_text}" is generic and not descriptive')
        result['recommendations'].append('Replace with descriptive text that indicates the link\'s purpose')
    
    # Check for descriptive text
    result['has_descriptive_text'] = not (result['is_empty'] or result['is_url'] or result['is_generic'])
    
    # Check for contextual information (aria-label, title, etc.)
    result['has_contextual_info'] = (
        bool(link.get('aria_label')) or 
        bool(link.get('aria_labelledby')) or 
        bool(link.get('title'))
    )
    
    # Check if properly labeled overall
    result['is_properly_labeled'] = result['has_descriptive_text'] or result['has_contextual_info']
    
    # Add warning for links opening in new windows without warning
    if result['opens_new_window'] and not result['new_window_warning']:
        result['issues'].append('Link opens in a new window without warning the user')
        result['recommendations'].append('Add indication that link opens in a new window (e.g., "opens in new window" or appropriate icon with alt text)')
    
    return result

def validate_button_text(button: Tag) -> Dict[str, Any]:
    """
    Validate if a button has proper accessible text.
    
    Args:
        button: Button element
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_labeled': False,
        'has_text_content': False,
        'has_aria_label': False,
        'has_value': False,
        'has_title': False,
        'accessible_name': None,
        'issues': [],
        'recommendations': []
    }
    
    # Check for text content
    button_text = button.get_text().strip()
    if button_text:
        result['has_text_content'] = True
        result['accessible_name'] = button_text
    
    # Check for aria-label
    if button.get('aria-label', '').strip():
        result['has_aria_label'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['aria-label'].strip()
    
    # Check for value attribute (for input type="button")
    if button.name == 'input' and button.get('type', '') in ['button', 'submit', 'reset'] and button.get('value', '').strip():
        result['has_value'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['value'].strip()
    
    # Check for title (fallback)
    if button.get('title', '').strip():
        result['has_title'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['title'].strip()
    
    # Determine if properly labeled
    result['is_properly_labeled'] = bool(result['accessible_name'])
    
    # Generate issues and recommendations
    if not result['is_properly_labeled']:
        result['issues'].append('Button has no accessible name')
        result['recommendations'].append('Add text content to the button or use aria-label')
    
    return result

def validate_heading_structure(headings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate document heading structure for proper hierarchy.
    
    Args:
        headings: List of headings from element_finder.find_headings()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_h1': False,
        'has_proper_hierarchy': True,
        'has_empty_headings': False,
        'heading_count': len(headings),
        'skipped_levels': [],
        'empty_headings': [],
        'issues': [],
        'recommendations': []
    }
    
    if not headings:
        result['issues'].append('Document has no headings')
        result['recommendations'].append('Add headings to structure the content')
        return result
    
    # Check for h1
    result['has_h1'] = any(h['level'] == 1 for h in headings)
    if not result['has_h1']:
        result['issues'].append('Document does not start with an h1')
        result['recommendations'].append('Add an h1 heading at the beginning of the main content')
    
    # Check for proper hierarchy
    sorted_headings = sorted(headings, key=lambda h: str(h['element']))
    
    prev_level = None
    for i, heading in enumerate(sorted_headings):
        # Check for empty headings
        if heading['is_empty']:
            result['has_empty_headings'] = True
            result['empty_headings'].append(heading)
            result['issues'].append(f'Empty heading: {heading["element_type"]}')
            result['recommendations'].append(f'Add descriptive text to the {heading["element_type"]} element')
        
        # Check for skipped levels
        current_level = heading['level']
        if prev_level is not None and current_level > prev_level + 1:
            result['has_proper_hierarchy'] = False
            skipped = {
                'from': prev_level,
                'to': current_level,
                'position': i,
                'elements': (sorted_headings[i-1]['element'], heading['element'])
            }
            result['skipped_levels'].append(skipped)
            result['issues'].append(f'Heading level skipped from h{prev_level} to h{current_level}')
            result['recommendations'].append(f'Use sequential heading levels; do not skip from h{prev_level} to h{current_level}')
        
        prev_level = current_level
    
    return result

def validate_landmark_roles(landmarks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate landmark roles for proper usage.
    
    Args:
        landmarks: List of landmarks from element_finder.find_landmarks()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_main': False,
        'has_nav': False,
        'has_header': False,
        'has_footer': False,
        'multiple_main': False,
        'unlabeled_complementary': False,
        'unlabeled_navigation': False,
        'issues': [],
        'recommendations': []
    }
    
    # Count landmark occurrences
    landmark_counts = {}
    for landmark in landmarks:
        role = landmark['role']
        landmark_counts[role] = landmark_counts.get(role, 0) + 1
    
    # Check for main landmark
    result['has_main'] = 'main' in landmark_counts
    if not result['has_main']:
        result['issues'].append('No main landmark found')
        result['recommendations'].append('Add a <main> element or role="main" to identify the main content area')
    
    # Check for navigation landmark
    result['has_nav'] = 'navigation' in landmark_counts
    if not result['has_nav']:
        result['issues'].append('No navigation landmark found')
        result['recommendations'].append('Add a <nav> element or role="navigation" to identify navigation sections')
    
    # Check for banner/header landmark
    result['has_header'] = 'banner' in landmark_counts
    if not result['has_header']:
        result['issues'].append('No banner/header landmark found')
        result['recommendations'].append('Add a <header> element or role="banner" to identify the site header')
    
    # Check for contentinfo/footer landmark
    result['has_footer'] = 'contentinfo' in landmark_counts
    if not result['has_footer']:
        result['issues'].append('No contentinfo/footer landmark found')
        result['recommendations'].append('Add a <footer> element or role="contentinfo" to identify the site footer')
    
    # Check for multiple main landmarks
    if landmark_counts.get('main', 0) > 1:
        result['multiple_main'] = True
        result['issues'].append(f'Multiple main landmarks found: {landmark_counts["main"]}')
        result['recommendations'].append('Use only one main landmark per page')
    
    # Check for unlabeled landmarks when multiple of same type exist
    for landmark in landmarks:
        role = landmark['role']
        
        # Skip if only one of this role
        if landmark_counts.get(role, 0) <= 1:
            continue
        
        # Check if it has a label
        has_label = (
            landmark.get('aria_label') or 
            landmark.get('aria_labelledby') or 
            landmark.get('has_heading')
        )
        
        if not has_label:
            if role == 'complementary':
                result['unlabeled_complementary'] = True
                result['issues'].append('Multiple aside/complementary landmarks without labels')
                result['recommendations'].append('Add aria-label or aria-labelledby to distinguish multiple aside/complementary landmarks')
            elif role == 'navigation':
                result['unlabeled_navigation'] = True
                result['issues'].append('Multiple navigation landmarks without labels')
                result['recommendations'].append('Add aria-label or aria-labelledby to distinguish multiple navigation landmarks')
    
    return result

def validate_table_structure(table: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate table structure for accessibility.
    
    Args:
        table: Table data from element_finder.find_tables()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_structured': False,
        'has_caption_or_label': False,
        'has_headers': False,
        'has_proper_header_markup': False,
        'is_layout_table': False,
        'issues': [],
        'recommendations': []
    }
    
    # Check if this is a layout table
    result['is_layout_table'] = table.get('used_for_layout', False)
    
    # Skip detailed validation for layout tables
    if result['is_layout_table']:
        result['is_properly_structured'] = True
        return result
    
    # Check for caption or accessible label
    result['has_caption_or_label'] = (
        table.get('has_caption', False) or 
        bool(table.get('aria_label')) or 
        bool(table.get('aria_labelledby')) or 
        bool(table.get('summary_text'))
    )
    
    if not result['has_caption_or_label']:
        result['issues'].append('Table lacks a caption or accessible label')
        result['recommendations'].append('Add a <caption> element or aria-label/aria-labelledby attribute')
    
    # Check for headers
    result['has_headers'] = table.get('has_headers', False)
    if not result['has_headers']:
        result['issues'].append('Table lacks header cells (th elements)')
        result['recommendations'].append('Add th elements for column and/or row headers')
    
    # Check for proper header markup
    if result['has_headers']:
        has_scope = table.get('has_scope_attr', False)
        has_ids = table.get('has_header_ids', False)
        has_headers_attr = table.get('has_cells_with_headers_attr', False)
        
        result['has_proper_header_markup'] = (
            has_scope or 
            (has_ids and has_headers_attr)
        )
        
        if not result['has_proper_header_markup']:
            result['issues'].append('Table headers lack proper association with data cells')
            result['recommendations'].append('Add scope attributes to th elements or use headers/id association')
    
    # Overall structure check
    result['is_properly_structured'] = (
        result['has_caption_or_label'] and 
        (result['is_layout_table'] or (result['has_headers'] and result['has_proper_header_markup']))
    )
    
    return result

def validate_aria_attributes(element: Tag) -> Dict[str, Any]:
    """
    Validate ARIA attributes on an element.
    
    Args:
        element: HTML element
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'invalid_attributes': [],
        'empty_attributes': [],
        'issues': [],
        'recommendations': []
    }
    
    # List of common ARIA attributes
    aria_attributes = [
        'aria-label', 'aria-labelledby', 'aria-describedby', 'aria-hidden',
        'aria-expanded', 'aria-controls', 'aria-live', 'aria-atomic',
        'aria-relevant', 'aria-busy', 'aria-disabled', 'aria-invalid',
        'aria-required', 'aria-checked', 'aria-selected', 'aria-pressed',
        'aria-current', 'aria-owns', 'aria-level', 'aria-posinset',
        'aria-setsize', 'aria-valuemin', 'aria-valuemax', 'aria-valuenow',
        'aria-valuetext'
    ]
    
    # ARIA attributes that should be boolean (true/false)
    boolean_attributes = [
        'aria-hidden', 'aria-expanded', 'aria-atomic', 'aria-busy',
        'aria-disabled', 'aria-invalid', 'aria-required', 'aria-selected',
        'aria-pressed', 'aria-checked'
    ]
    
    # Check each ARIA attribute
    for attr in element.attrs:
        if attr.startswith('aria-'):
            # Check for empty values
            if not element[attr].strip():
                result['empty_attributes'].append(attr)
                result['issues'].append(f'Empty {attr} attribute')
                result['recommendations'].append(f'Provide a non-empty value for {attr}')
            
            # Check for boolean attributes with invalid values
            if attr in boolean_attributes and element[attr].lower() not in ['true', 'false']:
                result['invalid_attributes'].append(attr)
                result['issues'].append(f'Invalid value for {attr}: "{element[attr]}". Should be "true" or "false"')
                result['recommendations'].append(f'Use "true" or "false" as values for {attr}')
    
    # Check for reference attributes pointing to non-existent IDs
    # Note: This requires the full document, which we don't have here
    # Would normally check aria-labelledby, aria-describedby, aria-owns, aria-controls
    
    return result

def validate_color_contrast(foreground: str, background: str) -> Dict[str, Any]:
    """
    Validate color contrast ratio between foreground and background colors.
    
    Args:
        foreground: Foreground color in any CSS format
        background: Background color in any CSS format
        
    Returns:
        Dictionary with validation results
    """
    # Note: This is a placeholder function for a full color contrast checker
    # Actual implementation would need to parse colors and compute contrast ratio
    # which requires more complex color math
    
    result = {
        'contrast_ratio': 0,
        'passes_aa_normal': False,
        'passes_aa_large': False,
        'passes_aaa_normal': False,
        'passes_aaa_large': False,
        'issues': [],
        'recommendations': []
    }
    
    # For a fully functional implementation, you would:
    # 1. Parse both colors to RGB values
    # 2. Calculate relative luminance using the W3C formula
    # 3. Calculate contrast ratio
    # 4. Check against WCAG thresholds:
    #    - AA: 4.5:1 for normal text, 3:1 for large text
    #    - AAA: 7:1 for normal text, 4.5:1 for large text
    
    return result

def validate_lang_attribute(lang_code: str) -> Dict[str, Any]:
    """
    Validate the lang attribute against valid language codes.
    
    Args:
        lang_code: Language code to validate
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'is_well_formed': False,
        'issues': [],
        'recommendations': []
    }
    
    if not lang_code:
        result['issues'].append('Missing language code')
        result['recommendations'].append('Add a valid language code (e.g., "en" for English)')
        return result
    
    # Check if lang follows BCP 47 format
    # This is a simplified check - full BCP 47 validation is more complex
    bcp47_pattern = re.compile(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?(-[a-zA-Z0-9]{1,8})*$')
    result['is_well_formed'] = bool(bcp47_pattern.match(lang_code))
    
    if not result['is_well_formed']:
        result['issues'].append(f'Language code "{lang_code}" is not well-formed')
        result['recommendations'].append('Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")')
    
    # Common language codes
    # This is not a complete list, just the most common ones
    common_langs = [
        'ar', 'cs', 'da', 'de', 'el', 'en', 'en-US', 'en-GB', 'es', 'fi',
        'fr', 'he', 'hi', 'hu', 'it', 'ja', 'ko', 'nl', 'no', 'pl',
        'pt', 'pt-BR', 'ro', 'ru', 'sv', 'th', 'tr', 'zh', 'zh-CN', 'zh-TW'
    ]
    
    # Check if the language code is common
    # Note: A complete check would require a full database of valid language codes
    if lang_code in common_langs:
        result['is_valid'] = True
    else:
        # If it's well-formed, we'll consider it potentially valid
        # since we're not checking against a complete database
        result['is_valid'] = result['is_well_formed']
    
    return result

def validate_title_attribute(title: str, element_type: str) -> Dict[str, Any]:
    """
    Validate a title attribute for different element types.
    
    Args:
        title: Title attribute content
        element_type: Type of element the title is on
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_empty': False,
        'is_redundant': False,
        'is_too_long': False,
        'is_meaningful': True,
        'issues': [],
        'recommendations': []
    }
    
    if not title or not title.strip():
        result['is_empty'] = True
        result['is_meaningful'] = False
        result['issues'].append('Empty title attribute')
        result['recommendations'].append('Add descriptive content to the title attribute or remove it')
        return result
    
    title = title.strip()
    
    # Check title length
    if len(title) < 3:
        result['is_meaningful'] = False
        result['issues'].append('Title text is too short to be meaningful')
        result['recommendations'].append('Make title text descriptive and meaningful')
    elif len(title) > 150:
        result['is_too_long'] = True
        result['issues'].append('Title text is very long (exceeds 150 characters)')
        result['recommendations'].append('Make title text more concise')
    
    # Common meaningless titles
    generic_titles = ['link', 'click here', 'button', 'image', 'click', 'more', 'details']
    if title.lower() in generic_titles:
        result['is_meaningful'] = False
        result['issues'].append(f'Generic title text: "{title}"')
        result['recommendations'].append('Replace with specific, descriptive title text')
    
    return result

def validate_tabindex(tabindex_value: str) -> Dict[str, Any]:
    """
    Validate a tabindex attribute value.
    
    Args:
        tabindex_value: tabindex attribute value
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'value': None,
        'is_negative': False,
        'is_zero': False,
        'is_positive': False,
        'issues': [],
        'recommendations': []
    }
    
    try:
        # Convert to integer
        tabindex = int(tabindex_value)
        result['is_valid'] = True
        result['value'] = tabindex
        
        # Check value range
        if tabindex < 0:
            result['is_negative'] = True
            result['issues'].append('Negative tabindex removes element from sequential navigation')
            result['recommendations'].append('Use tabindex="0" instead unless element should be programmatically focused')
        elif tabindex == 0:
            result['is_zero'] = True
        else:  # tabindex > 0
            result['is_positive'] = True
            result['issues'].append('Positive tabindex values create a custom tab order that overrides the natural document order')
            result['recommendations'].append('Use tabindex="0" to make elements focusable in natural document order')
    except (ValueError, TypeError):
        result['is_valid'] = False
        result['issues'].append(f'Invalid tabindex value: "{tabindex_value}"')
        result['recommendations'].append('Use only integer values for tabindex (e.g., -1, 0, 1)')
    
    return result)
    result['is_valid'] = bool(id_pattern.match(id_value))
    
    if not result['is_valid']:
        result['issues'].append(f'Invalid ID format: "{id_value}"')
        result['recommendations'].append('ID must start with a letter and contain only letters, digits, hyphens, underscores, colons, and periods')
    
    # Check uniqueness if soup is provided
    if soup and result['is_valid']:
        elements_with_id = soup.find_all(id=id_value)
        if len(elements_with_id) > 1:
            result['is_unique'] = False
            result['issues'].append(f'Duplicate ID: "{id_value}" appears {len(elements_with_id)} times')
            result['recommendations'].append('Ensure each ID is unique within the document')
    
    return result

def validate_role_attribute(role: str, element: Tag) -> Dict[str, Any]:
    """
    Validate if a role attribute is used correctly on an element.
    
    Args:
        role: Role attribute value
        element: HTML element the role is applied to
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'is_appropriate': True,  # Assume appropriate unless we find otherwise
        'is_redundant': False,
        'issues': [],
        'recommendations': []
    }
    
    if not role or not role.strip():
        result['issues'].append('Empty role attribute')
        result['recommendations'].append('Provide a valid ARIA role value or remove the attribute')
        return result
    
    role = role.strip().lower()
    
    # List of valid ARIA roles
    valid_roles = [
        # Landmark roles
        'banner', 'complementary', 'contentinfo', 'form', 'main',
        'navigation', 'region', 'search', 'application',
        
        # Widget roles
        'alert', 'alertdialog', 'button', 'checkbox', 'dialog',
        'gridcell', 'link', 'log', 'marquee', 'menubar', 'menuitem',
        'menuitemcheckbox', 'menuitemradio', 'option', 'progressbar',
        'radio', 'radiogroup', 'scrollbar', 'slider', 'spinbutton',
        'status', 'tab', 'tablist', 'tabpanel', 'textbox', 'timer',
        'tooltip', 'tree', 'treegrid', 'treeitem',
        
        # Document structure roles
        'article', 'columnheader', 'definition', 'directory', 'document',
        'group', 'heading', 'img', 'list', 'listitem', 'math', 'note',
        'presentation', 'none', 'row', 'rowgroup', 'rowheader', 'separator', 'toolbar',
        
        # Live region roles
        'marquee', 'status', 'timer', 'alert', 'log', 'progressbar'
    ]
    
    result['is_valid'] = role in valid_roles
    
    if not result['is_valid']:
        result['issues'].append(f'Invalid role value: "{role}"')
        result['recommendations'].append(f'Use a valid ARIA role or remove the attribute')
        return result
    
    # Check if role is redundant with the element's native semantics
    redundant_roles = {
        'button': ['button'],
        'link': ['a'],
        'heading': ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'],
        'img': ['img'],
        'list': ['ul', 'ol'],
        'listitem': ['li'],
        'checkbox': ['input[type="checkbox"]'],
        'radio': ['input[type="radio"]'],
        'textbox': ['input[type="text"]', 'textarea']
    }
    
    if role in redundant_roles:
        element_name = element.name
        element_type = None
        
        if element_name == 'input' and element.has_attr('type'):
            element_type = f'input[type="{element["type"]}"]'
        
        for native_element in redundant_roles[role]:
            if element_name == native_element or element_type == native_element:
                result['is_redundant'] = True
                result['issues'].append(f'Redundant role="{role}" on <{element_name}> element')
                result['recommendations'].append(f'Remove redundant role as <{element_name}> already has this semantic meaning')
    
    # Check for inappropriate role usage
    inappropriate_combos = {
        'heading': ['p', 'span', 'div'],  # Better to use actual headings
        'button': ['span', 'div', 'p'],  # Should use actual button element
        'link': ['span', 'div', 'p']  # Should use actual anchor element
    }
    
    if role in inappropriate_combos and element.name in inappropriate_combos[role]:
        result['is_appropriate'] = False
        result['issues'].append(f'Potentially inappropriate role="{role}" on <{element.name}> element')
        result['recommendations'].append(f'Consider using the native <{redundant_roles.get(role, ["unknown"])[0]}> element instead')
    
    return result

def validate_href_attribute(href: str) -> Dict[str, Any]:
    """
    Validate an href attribute.
    
    Args:
        href: href attribute value
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': True,
        'is_empty': False,
        'is_fragment': False,
        'is_javascript': False,
        'issues': [],
        'recommendations': []
    }
    
    if not href or href.strip() == '':
        result['is_empty'] = True
        result['is_valid'] = False
        result['issues'].append('Empty href attribute')
        result['recommendations'].append('Provide a valid URL or fragment identifier')
        return result
    
    href = href.strip()
    
    # Check if it's just a fragment
    if href.startswith('#'):
        result['is_fragment'] = True
        
        # Empty fragment
        if len(href) == 1:
            result['issues'].append('Href contains only a hash character (#)')
            result['recommendations'].append('Specify a fragment identifier or remove the link')
    
    # Check if it's a javascript: URL (generally discouraged)
    elif href.lower().startswith('javascript:'):
        result['is_javascript'] = True
        result['issues'].append('Link uses javascript: URL scheme')
        result['recommendations'].append('Replace with proper link and handle functionality with unobtrusive JavaScript')
    
    # Check if it's meant to be a URL but is malformed
    elif not (href.startswith(('http://', 'https://', 'mailto:', 'tel:', 'ftp://', '/', './', '../', '#'))):
        if '.' in href and '/' in href:
            result['issues'].append(f'Potentially malformed URL: "{href}"')
            result['recommendations'].append('Add appropriate protocol (e.g., http:// or https://)')
    
    return result

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate HTML attributes for WCAG compliance.')
    parser.add_argument('input', help='HTML file to analyze or URL (if --fetch is specified)')
    parser.add_argument('--fetch', action='store_true', help='Fetch HTML from URL instead of reading local file')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--validate', choices=['alt', 'lang', 'tabindex', 'aria'], 
                        help='Validate specific attribute types')
    
    args = parser.parse_args()
    
    try:
        if args.fetch:
            import requests
            url = args.input
            response = requests.get(url)
            response.raise_for_status()
            html_content = response.text
        else:
            with open(args.input, 'r', encoding='utf-8') as f:
                html_content = f.read()
                url = args.input
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        output = ""
        
        if args.validate == 'alt':
            # Validate alt text on all images
            images = soup.find_all('img')
            output = f"Alt Text Validation Report ({len(images)} images)\n"
            output += "==================================\n\n"
            
            for i, img in enumerate(images, 1):
                alt_text = img.get('alt', None)
                result = validate_alt_text(alt_text)
                
                output += f"Image {i}: "
                if img.get('src'):
                    output += f"src=\"{img['src'][:50]}{'...' if len(img['src']) > 50 else ''}\"\n"
                else:
                    output += "[No src attribute]\n"
                    
                output += f"Alt text: \"{alt_text}\"\n"
                output += f"Score: {result['score']}/10\n"
                
                if result['issues']:
                    output += "Issues:\n"
                    for issue in result['issues']:
                        output += f"- {issue}\n"
                    
                if result['recommendations']:
                    output += "Recommendations:\n"
                    for rec in result['recommendations']:
                        output += f"- {rec}\n"
                        
                output += "\n"
                
        elif args.validate == 'lang':
            # Validate lang attribute on html element
            html_elem = soup.find('html')
            lang_attr = html_elem.get('lang') if html_elem else None
            
            output = "Language Attribute Validation\n"
            output += "===========================\n\n"
            
            result = validate_lang_attribute(lang_attr)
            
            output += f"Document language: {lang_attr or 'Not specified'}\n"
            output += f"Valid: {'Yes' if result['is_valid'] else 'No'}\n"
            output += f"Well-formed: {'Yes' if result['is_well_formed'] else 'No'}\n\n"
            
            if result['issues']:
                output += "Issues:\n"
                for issue in result['issues']:
                    output += f"- {issue}\n"
                
            if result['recommendations']:
                output += "Recommendations:\n"
                for rec in result['recommendations']:
                    output += f"- {rec}\n"
            
        elif args.validate == 'tabindex':
            # Validate tabindex attributes
            elements_with_tabindex = soup.find_all(attrs={'tabindex': True})
            
            output = f"Tabindex Validation Report ({len(elements_with_tabindex)} elements)\n"
            output += "==================================================\n\n"
            
            for i, element in enumerate(elements_with_tabindex, 1):
                tabindex_value = element.get('tabindex')
                result = validate_tabindex(tabindex_value)
                
                output += f"Element {i}: <{element.name}>"
                if element.get('id'):
                    output += f" id=\"{element['id']}\""
                if element.get('class'):
                    output += f" class=\"{' '.join(element.get('class', []))}\""
                output += f" tabindex=\"{tabindex_value}\"\n"
                
                if result['is_valid']:
                    output += f"Value: {result['value']}"
                    if result['is_negative']:
                        output += " (negative - removed from tab order)\n"
                    elif result['is_zero']:
                        output += " (zero - follows natural document order)\n"
                    elif result['is_positive']:
                        output += " (positive - custom tab order)\n"
                else:
                    output += "Invalid tabindex value\n"
                
                if result['issues']:
                    output += "Issues:\n"
                    for issue in result['issues']:
                        output += f"- {issue}\n"
                    
                if result['recommendations']:
                    output += "Recommendations:\n"
                    for rec in result['recommendations']:
                        output += f"- {rec}\n"
                        
                output += "\n"
                
        elif args.validate == 'aria':
            # Validate ARIA attributes
            elements_with_aria = soup.find_all(lambda tag: any(attr.startswith('aria-') for attr in tag.attrs))
            
            output = f"ARIA Attributes Validation Report ({len(elements_with_aria)} elements)\n"
            output += "==========================================================\n\n"
            
            for i, element in enumerate(elements_with_aria, 1):
                result = validate_aria_attributes(element)
                
                output += f"Element {i}: <{element.name}>"
                if element.get('id'):
                    output += f" id=\"{element['id']}\""
                if element.get('class'):
                    output += f" class=\"{' '.join(element.get('class', []))}\""
                output += "\n"
                
                # List all ARIA attributes on this element
                aria_attrs = [attr for attr in element.attrs if attr.startswith('aria-')]
                output += "ARIA attributes:\n"
                for attr in aria_attrs:
                    output += f"- {attr}=\"{element.get(attr)}\"\n"
                
                if result['issues']:
                    output += "Issues:\n"
                    for issue in result['issues']:
                        output += f"- {issue}\n"
                    
                if result['recommendations']:
                    output += "Recommendations:\n"
                    for rec in result['recommendations']:
                        output += f"- {rec}\n"
                        
                output += "\n"
        else:
            # Default output
            output = "HTML Attribute Validator\n"
            output += "=======================\n\n"
            output += "Use --validate option with one of: alt, lang, tabindex, aria\n"
            output += "Run with --help for more information.\n"
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
        else:
            print(output)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)
    
    alt_text = alt_text.strip()
    
    # Check alt text length
    if len(alt_text) > 100:
        result['is_too_long'] = True
        result['issues'].append('Alt text is too long (exceeds 100 characters)')
        result['recommendations'].append('Make alt text more concise, focusing on key information')
    
    # Check if alt text is just a filename
    if re.match(r'^[\w\-]+\.(jpg|jpeg|png|gif|webp|svg)$', alt_text, re.IGNORECASE):
        result['is_filename'] = True
        result['issues'].append('Alt text appears to be a filename')
        result['recommendations'].append('Replace with descriptive alt text that conveys the image\'s purpose')
    
    # Check for placeholder alt text
    placeholder_patterns = [
        r'image\s*\d*',
        r'picture\s*\d*',
        r'photo\s*\d*',
        r'placeholder',
        r'img\d*',
        r'untitled',
        r'dsc\d+',
        r'screenshot',
        r'^#+$',
        r'^_+$',
        r'^\.+$'
    ]
    
    for pattern in placeholder_patterns:
        if re.match(pattern, alt_text, re.IGNORECASE):
            result['is_placeholder'] = True
            result['issues'].append('Alt text appears to be a placeholder or generic description')
            result['recommendations'].append('Replace with descriptive alt text that conveys the image\'s purpose')
            break
    
    # Check for redundant phrases
    redundant_phrases = [
        'image of', 'picture of', 'photo of', 'photograph of',
        'graphic of', 'screenshot of', 'logo of', 'icon of'
    ]
    
    for phrase in redundant_phrases:
        if phrase in alt_text.lower():
            result['has_redundant_phrases'] = True
            result['has_image_word'] = True
            result['issues'].append(f'Alt text contains redundant phrase: "{phrase}"')
            result['recommendations'].append('Remove redundant phrases like "image of" or "picture of"')
            break
    
    # Detect redundant alt text (exactly matches adjacent or parent text)
    result['is_redundant'] = False  # This is usually checked separately with surrounding context
    
    # Calculate score
    score = 10  # Start with max score
    
    if result['is_empty']:
        score = 0  # Empty alt is the worst case (except for decorative)
    elif result['is_filename']:
        score -= 8
    elif result['is_placeholder']:
        score -= 7
    
    if result['is_too_long']:
        score -= 2
    
    if result['has_redundant_phrases']:
        score -= 1
    
    if result['is_redundant']:
        score -= 3
    
    # Ensure score is in range 0-10
    result['score'] = max(0, min(10, score))
    
    return result

def validate_form_labels(element: Tag, soup: BeautifulSoup) -> Dict[str, Any]:
    """
    Validate if a form element has proper accessible labels.
    
    Args:
        element: The form element to validate
        soup: BeautifulSoup object for the document
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_label_element': False,
        'has_aria_label': False,
        'has_aria_labelledby': False,
        'has_title': False,
        'has_placeholder': False,
        'is_properly_labeled': False,
        'accessible_name': None,
        'issues': [],
        'recommendations': []
    }
    
    # Skip submit/reset/button/hidden/image types as they have implicit labels
    if element.name == 'input' and element.get('type', '').lower() in ['submit', 'reset', 'button', 'hidden', 'image']:
        result['is_properly_labeled'] = True
        return result
    
    # Method 1: Associated label element via 'for' attribute
    if element.get('id'):
        label = soup.find('label', attrs={'for': element['id']})
        if label and label.get_text().strip():
            result['has_label_element'] = True
            result['accessible_name'] = label.get_text().strip()
    
    # Method 2: Control within label element
    if not result['has_label_element']:
        parent_label = element.find_parent('label')
        if parent_label and parent_label.get_text().strip():
            result['has_label_element'] = True
            result['accessible_name'] = parent_label.get_text().strip()
    
    # Method 3: aria-labelledby
    if element.get('aria-labelledby'):
        result['has_aria_labelledby'] = True
        label_ids = element['aria-labelledby'].split()
        
        label_texts = []
        for label_id in label_ids:
            labeling_element = soup.find(id=label_id)
            if labeling_element and labeling_element.get_text().strip():
                label_texts.append(labeling_element.get_text().strip())
        
        if label_texts:
            result['accessible_name'] = ' '.join(label_texts)
    
    # Method 4: aria-label attribute
    if element.get('aria-label') and element['aria-label'].strip():
        result['has_aria_label'] = True
        if not result['accessible_name']:
            result['accessible_name'] = element['aria-label'].strip()
    
    # Method 5: title attribute (fallback)
    if element.get('title') and element['title'].strip():
        result['has_title'] = True
        if not result['accessible_name']:
            result['accessible_name'] = element['title'].strip()
    
    # Method 6: placeholder (not sufficient for WCAG AA but helps in some cases)
    if element.get('placeholder') and element['placeholder'].strip():
        result['has_placeholder'] = True
    
    # Determine if properly labeled
    result['is_properly_labeled'] = (
        result['has_label_element'] or 
        result['has_aria_label'] or 
        result['has_aria_labelledby']
    )
    
    # Generate issues and recommendations
    if not result['is_properly_labeled']:
        if result['has_title'] and not (result['has_label_element'] or result['has_aria_label'] or result['has_aria_labelledby']):
            result['issues'].append('Form control only has title attribute and no proper label')
            result['recommendations'].append('Add a label element with a "for" attribute matching the control\'s id')
        elif result['has_placeholder'] and not (result['has_label_element'] or result['has_aria_label'] or result['has_aria_labelledby']):
            result['issues'].append('Form control only has placeholder attribute and no proper label')
            result['recommendations'].append('Add a label in addition to the placeholder text')
        else:
            result['issues'].append('Form control has no accessible name')
            result['recommendations'].append('Add an associated label element or aria-label/aria-labelledby attributes')
    
    return result

def validate_link_text(link: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate if a link has proper accessible text.
    
    Args:
        link: Link data dictionary (from element_finder.find_links())
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_labeled': False,
        'has_descriptive_text': False,
        'is_empty': False,
        'is_url': False,
        'is_generic': False,
        'has_contextual_info': False,
        'opens_new_window': False,
        'new_window_warning': False,
        'issues': [],
        'recommendations': []
    }
    
    # Check if the link opens in a new window
    result['opens_new_window'] = link.get('opens_new_window', False)
    result['new_window_warning'] = link.get('has_new_window_warning', False)
    
    # Check for empty link text
    if not link.get('text', '').strip() and not link.get('aria_label', '').strip() and not link.get('img_alt', ''):
        result['is_empty'] = True
        result['issues'].append('Link has no accessible text')
        result['recommendations'].append('Add descriptive text to the link or use aria-label')
        return result
    
    # Get effective link text from text, aria-label, or img alt text
    effective_text = ''
    if link.get('text', '').strip():
        effective_text = link['text'].strip()
    elif link.get('aria_label', ''):
        effective_text = link['aria_label']
    elif link.get('has_img', False) and link.get('img_alt', ''):
        effective_text = link['img_alt']
    
    # Check if link text is URL
    if effective_text.startswith(('http://', 'https://', 'www.')):
        result['is_url'] = True
        result['issues'].append('Link text is a URL')
        result['recommendations'].append('Replace URL with descriptive text that indicates the link\'s purpose')
    
    # Check for generic link text
    generic_texts = [
        'click here', 'click', 'here', 'this link', 'link', 'this page', 
        'more', 'read more', 'details', 'this', 'go', 'go to', 'view',
        'learn more', 'continue', 'continue reading', 'download', 'link'
    ]
    
    if effective_text.lower() in generic_texts:
        result['is_generic'] = True
        result['issues'].append(f'Link text "{effective_text}" is generic and not descriptive')
        result['recommendations'].append('Replace with descriptive text that indicates the link\'s purpose')
    
    # Check for descriptive text
    result['has_descriptive_text'] = not (result['is_empty'] or result['is_url'] or result['is_generic'])
    
    # Check for contextual information (aria-label, title, etc.)
    result['has_contextual_info'] = (
        bool(link.get('aria_label')) or 
        bool(link.get('aria_labelledby')) or 
        bool(link.get('title'))
    )
    
    # Check if properly labeled overall
    result['is_properly_labeled'] = result['has_descriptive_text'] or result['has_contextual_info']
    
    # Add warning for links opening in new windows without warning
    if result['opens_new_window'] and not result['new_window_warning']:
        result['issues'].append('Link opens in a new window without warning the user')
        result['recommendations'].append('Add indication that link opens in a new window (e.g., "opens in new window" or appropriate icon with alt text)')
    
    return result

def validate_button_text(button: Tag) -> Dict[str, Any]:
    """
    Validate if a button has proper accessible text.
    
    Args:
        button: Button element
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_labeled': False,
        'has_text_content': False,
        'has_aria_label': False,
        'has_value': False,
        'has_title': False,
        'accessible_name': None,
        'issues': [],
        'recommendations': []
    }
    
    # Check for text content
    button_text = button.get_text().strip()
    if button_text:
        result['has_text_content'] = True
        result['accessible_name'] = button_text
    
    # Check for aria-label
    if button.get('aria-label', '').strip():
        result['has_aria_label'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['aria-label'].strip()
    
    # Check for value attribute (for input type="button")
    if button.name == 'input' and button.get('type', '') in ['button', 'submit', 'reset'] and button.get('value', '').strip():
        result['has_value'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['value'].strip()
    
    # Check for title (fallback)
    if button.get('title', '').strip():
        result['has_title'] = True
        if not result['accessible_name']:
            result['accessible_name'] = button['title'].strip()
    
    # Determine if properly labeled
    result['is_properly_labeled'] = bool(result['accessible_name'])
    
    # Generate issues and recommendations
    if not result['is_properly_labeled']:
        result['issues'].append('Button has no accessible name')
        result['recommendations'].append('Add text content to the button or use aria-label')
    
    return result

def validate_heading_structure(headings: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate document heading structure for proper hierarchy.
    
    Args:
        headings: List of headings from element_finder.find_headings()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_h1': False,
        'has_proper_hierarchy': True,
        'has_empty_headings': False,
        'heading_count': len(headings),
        'skipped_levels': [],
        'empty_headings': [],
        'issues': [],
        'recommendations': []
    }
    
    if not headings:
        result['issues'].append('Document has no headings')
        result['recommendations'].append('Add headings to structure the content')
        return result
    
    # Check for h1
    result['has_h1'] = any(h['level'] == 1 for h in headings)
    if not result['has_h1']:
        result['issues'].append('Document does not start with an h1')
        result['recommendations'].append('Add an h1 heading at the beginning of the main content')
    
    # Check for proper hierarchy
    sorted_headings = sorted(headings, key=lambda h: str(h['element']))
    
    prev_level = None
    for i, heading in enumerate(sorted_headings):
        # Check for empty headings
        if heading['is_empty']:
            result['has_empty_headings'] = True
            result['empty_headings'].append(heading)
            result['issues'].append(f'Empty heading: {heading["element_type"]}')
            result['recommendations'].append(f'Add descriptive text to the {heading["element_type"]} element')
        
        # Check for skipped levels
        current_level = heading['level']
        if prev_level is not None and current_level > prev_level + 1:
            result['has_proper_hierarchy'] = False
            skipped = {
                'from': prev_level,
                'to': current_level,
                'position': i,
                'elements': (sorted_headings[i-1]['element'], heading['element'])
            }
            result['skipped_levels'].append(skipped)
            result['issues'].append(f'Heading level skipped from h{prev_level} to h{current_level}')
            result['recommendations'].append(f'Use sequential heading levels; do not skip from h{prev_level} to h{current_level}')
        
        prev_level = current_level
    
    return result

def validate_landmark_roles(landmarks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Validate landmark roles for proper usage.
    
    Args:
        landmarks: List of landmarks from element_finder.find_landmarks()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'has_main': False,
        'has_nav': False,
        'has_header': False,
        'has_footer': False,
        'multiple_main': False,
        'unlabeled_complementary': False,
        'unlabeled_navigation': False,
        'issues': [],
        'recommendations': []
    }
    
    # Count landmark occurrences
    landmark_counts = {}
    for landmark in landmarks:
        role = landmark['role']
        landmark_counts[role] = landmark_counts.get(role, 0) + 1
    
    # Check for main landmark
    result['has_main'] = 'main' in landmark_counts
    if not result['has_main']:
        result['issues'].append('No main landmark found')
        result['recommendations'].append('Add a <main> element or role="main" to identify the main content area')
    
    # Check for navigation landmark
    result['has_nav'] = 'navigation' in landmark_counts
    if not result['has_nav']:
        result['issues'].append('No navigation landmark found')
        result['recommendations'].append('Add a <nav> element or role="navigation" to identify navigation sections')
    
    # Check for banner/header landmark
    result['has_header'] = 'banner' in landmark_counts
    if not result['has_header']:
        result['issues'].append('No banner/header landmark found')
        result['recommendations'].append('Add a <header> element or role="banner" to identify the site header')
    
    # Check for contentinfo/footer landmark
    result['has_footer'] = 'contentinfo' in landmark_counts
    if not result['has_footer']:
        result['issues'].append('No contentinfo/footer landmark found')
        result['recommendations'].append('Add a <footer> element or role="contentinfo" to identify the site footer')
    
    # Check for multiple main landmarks
    if landmark_counts.get('main', 0) > 1:
        result['multiple_main'] = True
        result['issues'].append(f'Multiple main landmarks found: {landmark_counts["main"]}')
        result['recommendations'].append('Use only one main landmark per page')
    
    # Check for unlabeled landmarks when multiple of same type exist
    for landmark in landmarks:
        role = landmark['role']
        
        # Skip if only one of this role
        if landmark_counts.get(role, 0) <= 1:
            continue
        
        # Check if it has a label
        has_label = (
            landmark.get('aria_label') or 
            landmark.get('aria_labelledby') or 
            landmark.get('has_heading')
        )
        
        if not has_label:
            if role == 'complementary':
                result['unlabeled_complementary'] = True
                result['issues'].append('Multiple aside/complementary landmarks without labels')
                result['recommendations'].append('Add aria-label or aria-labelledby to distinguish multiple aside/complementary landmarks')
            elif role == 'navigation':
                result['unlabeled_navigation'] = True
                result['issues'].append('Multiple navigation landmarks without labels')
                result['recommendations'].append('Add aria-label or aria-labelledby to distinguish multiple navigation landmarks')
    
    return result

def validate_table_structure(table: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate table structure for accessibility.
    
    Args:
        table: Table data from element_finder.find_tables()
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_properly_structured': False,
        'has_caption_or_label': False,
        'has_headers': False,
        'has_proper_header_markup': False,
        'is_layout_table': False,
        'issues': [],
        'recommendations': []
    }
    
    # Check if this is a layout table
    result['is_layout_table'] = table.get('used_for_layout', False)
    
    # Skip detailed validation for layout tables
    if result['is_layout_table']:
        result['is_properly_structured'] = True
        return result
    
    # Check for caption or accessible label
    result['has_caption_or_label'] = (
        table.get('has_caption', False) or 
        bool(table.get('aria_label')) or 
        bool(table.get('aria_labelledby')) or 
        bool(table.get('summary_text'))
    )
    
    if not result['has_caption_or_label']:
        result['issues'].append('Table lacks a caption or accessible label')
        result['recommendations'].append('Add a <caption> element or aria-label/aria-labelledby attribute')
    
    # Check for headers
    result['has_headers'] = table.get('has_headers', False)
    if not result['has_headers']:
        result['issues'].append('Table lacks header cells (th elements)')
        result['recommendations'].append('Add th elements for column and/or row headers')
    
    # Check for proper header markup
    if result['has_headers']:
        has_scope = table.get('has_scope_attr', False)
        has_ids = table.get('has_header_ids', False)
        has_headers_attr = table.get('has_cells_with_headers_attr', False)
        
        result['has_proper_header_markup'] = (
            has_scope or 
            (has_ids and has_headers_attr)
        )
        
        if not result['has_proper_header_markup']:
            result['issues'].append('Table headers lack proper association with data cells')
            result['recommendations'].append('Add scope attributes to th elements or use headers/id association')
    
    # Overall structure check
    result['is_properly_structured'] = (
        result['has_caption_or_label'] and 
        (result['is_layout_table'] or (result['has_headers'] and result['has_proper_header_markup']))
    )
    
    return result

def validate_aria_attributes(element: Tag) -> Dict[str, Any]:
    """
    Validate ARIA attributes on an element.
    
    Args:
        element: HTML element
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'invalid_attributes': [],
        'empty_attributes': [],
        'issues': [],
        'recommendations': []
    }
    
    # List of common ARIA attributes
    aria_attributes = [
        'aria-label', 'aria-labelledby', 'aria-describedby', 'aria-hidden',
        'aria-expanded', 'aria-controls', 'aria-live', 'aria-atomic',
        'aria-relevant', 'aria-busy', 'aria-disabled', 'aria-invalid',
        'aria-required', 'aria-checked', 'aria-selected', 'aria-pressed',
        'aria-current', 'aria-owns', 'aria-level', 'aria-posinset',
        'aria-setsize', 'aria-valuemin', 'aria-valuemax', 'aria-valuenow',
        'aria-valuetext'
    ]
    
    # ARIA attributes that should be boolean (true/false)
    boolean_attributes = [
        'aria-hidden', 'aria-expanded', 'aria-atomic', 'aria-busy',
        'aria-disabled', 'aria-invalid', 'aria-required', 'aria-selected',
        'aria-pressed', 'aria-checked'
    ]
    
    # Check each ARIA attribute
    for attr in element.attrs:
        if attr.startswith('aria-'):
            # Check for empty values
            if not element[attr].strip():
                result['empty_attributes'].append(attr)
                result['issues'].append(f'Empty {attr} attribute')
                result['recommendations'].append(f'Provide a non-empty value for {attr}')
            
            # Check for boolean attributes with invalid values
            if attr in boolean_attributes and element[attr].lower() not in ['true', 'false']:
                result['invalid_attributes'].append(attr)
                result['issues'].append(f'Invalid value for {attr}: "{element[attr]}". Should be "true" or "false"')
                result['recommendations'].append(f'Use "true" or "false" as values for {attr}')
    
    # Check for reference attributes pointing to non-existent IDs
    # Note: This requires the full document, which we don't have here
    # Would normally check aria-labelledby, aria-describedby, aria-owns, aria-controls
    
    return result

def validate_color_contrast(foreground: str, background: str) -> Dict[str, Any]:
    """
    Validate color contrast ratio between foreground and background colors.
    
    Args:
        foreground: Foreground color in any CSS format
        background: Background color in any CSS format
        
    Returns:
        Dictionary with validation results
    """
    # Note: This is a placeholder function for a full color contrast checker
    # Actual implementation would need to parse colors and compute contrast ratio
    # which requires more complex color math
    
    result = {
        'contrast_ratio': 0,
        'passes_aa_normal': False,
        'passes_aa_large': False,
        'passes_aaa_normal': False,
        'passes_aaa_large': False,
        'issues': [],
        'recommendations': []
    }
    
    # For a fully functional implementation, you would:
    # 1. Parse both colors to RGB values
    # 2. Calculate relative luminance using the W3C formula
    # 3. Calculate contrast ratio
    # 4. Check against WCAG thresholds:
    #    - AA: 4.5:1 for normal text, 3:1 for large text
    #    - AAA: 7:1 for normal text, 4.5:1 for large text
    
    return result

def validate_lang_attribute(lang_code: str) -> Dict[str, Any]:
    """
    Validate the lang attribute against valid language codes.
    
    Args:
        lang_code: Language code to validate
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'is_well_formed': False,
        'issues': [],
        'recommendations': []
    }
    
    if not lang_code:
        result['issues'].append('Missing language code')
        result['recommendations'].append('Add a valid language code (e.g., "en" for English)')
        return result
    
    # Check if lang follows BCP 47 format
    # This is a simplified check - full BCP 47 validation is more complex
    bcp47_pattern = re.compile(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?(-[a-zA-Z0-9]{1,8})*$')
    result['is_well_formed'] = bool(bcp47_pattern.match(lang_code))
    
    if not result['is_well_formed']:
        result['issues'].append(f'Language code "{lang_code}" is not well-formed')
        result['recommendations'].append('Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")')
    
    # Common language codes
    # This is not a complete list, just the most common ones
    common_langs = [
        'ar', 'cs', 'da', 'de', 'el', 'en', 'en-US', 'en-GB', 'es', 'fi',
        'fr', 'he', 'hi', 'hu', 'it', 'ja', 'ko', 'nl', 'no', 'pl',
        'pt', 'pt-BR', 'ro', 'ru', 'sv', 'th', 'tr', 'zh', 'zh-CN', 'zh-TW'
    ]
    
    # Check if the language code is common
    # Note: A complete check would require a full database of valid language codes
    if lang_code in common_langs:
        result['is_valid'] = True
    else:
        # If it's well-formed, we'll consider it potentially valid
        # since we're not checking against a complete database
        result['is_valid'] = result['is_well_formed']
    
    return result

def validate_title_attribute(title: str, element_type: str) -> Dict[str, Any]:
    """
    Validate a title attribute for different element types.
    
    Args:
        title: Title attribute content
        element_type: Type of element the title is on
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_empty': False,
        'is_redundant': False,
        'is_too_long': False,
        'is_meaningful': True,
        'issues': [],
        'recommendations': []
    }
    
    if not title or not title.strip():
        result['is_empty'] = True
        result['is_meaningful'] = False
        result['issues'].append('Empty title attribute')
        result['recommendations'].append('Add descriptive content to the title attribute or remove it')
        return result
    
    title = title.strip()
    
    # Check title length
    if len(title) < 3:
        result['is_meaningful'] = False
        result['issues'].append('Title text is too short to be meaningful')
        result['recommendations'].append('Make title text descriptive and meaningful')
    elif len(title) > 150:
        result['is_too_long'] = True
        result['issues'].append('Title text is very long (exceeds 150 characters)')
        result['recommendations'].append('Make title text more concise')
    
    # Common meaningless titles
    generic_titles = ['link', 'click here', 'button', 'image', 'click', 'more', 'details']
    if title.lower() in generic_titles:
        result['is_meaningful'] = False
        result['issues'].append(f'Generic title text: "{title}"')
        result['recommendations'].append('Replace with specific, descriptive title text')
    
    return result

def validate_tabindex(tabindex_value: str) -> Dict[str, Any]:
    """
    Validate a tabindex attribute value.
    
    Args:
        tabindex_value: tabindex attribute value
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'is_valid': False,
        'value': None,
        'is_negative': False,
        'is_zero': False,
        'is_positive': False,
        'issues': [],
        'recommendations': []
    }
    
    try:
        # Convert to integer
        tabindex = int(tabindex_value)
        result['is_valid'] = True
        result['value'] = tabindex
        
        # Check value range
        if tabindex < 0:
            result['is_negative'] = True
            result['issues'].append('Negative tabindex removes element from sequential navigation')
            result['recommendations'].append('Use tabindex="0" instead unless element should be programmatically focused')
        elif tabindex == 0:
            result['is_zero'] = True
        else:  # tabindex > 0
            result['is_positive'] = True
            result['issues'].append('Positive tabindex values create a custom tab order that overrides the natural document order')
            result['recommendations'].append('Use tabindex="0" to make elements focusable in natural document order')
    except (ValueError, TypeError):
        result['is_valid'] = False
        result['issues'].append(f'Invalid tabindex value: "{tabindex_value}"')
        result['recommendations'].append('Use only integer values for tabindex (e.g., -1, 0, 1)')
    
    return result