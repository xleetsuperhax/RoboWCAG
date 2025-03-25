#!/usr/bin/env python3
"""
distinguishable.py - Module for analyzing distinguishable content requirements in WCAG 2.1

This module provides functionality to evaluate web content against the distinguishable
success criteria defined in WCAG 2.1 Guideline 1.4, including:
- 1.4.1: Use of Color (Level A)
- 1.4.2: Audio Control (Level A)
- 1.4.3: Contrast (Minimum) (Level AA)
- 1.4.4: Resize Text (Level AA)
- 1.4.5: Images of Text (Level AA)
- 1.4.6: Contrast (Enhanced) (Level AAA)
- 1.4.7: Low or No Background Audio (Level AAA)
- 1.4.8: Visual Presentation (Level AAA)
- 1.4.9: Images of Text (No Exception) (Level AAA)
- 1.4.10: Reflow (Level AA)
- 1.4.11: Non-text Contrast (Level AA)
- 1.4.12: Text Spacing (Level AA)
- 1.4.13: Content on Hover or Focus (Level AA)

It also provides Robot Framework keywords to test compliance at A, AA, and AAA levels.
"""

import re
import logging
import sys
import os
import json
import base64
import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from robot.api.deco import keyword, not_keyword
from RoboWCAG.utils.html_extractor import extract_and_parse, get_current_page_html

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Try to import utility modules
try:
    from RoboWCAG.utils.element_finder import find_images, find_color_contrast_elements
    from RoboWCAG.utils.attribute_validator import validate_color_contrast
    from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    from RoboWCAG.utils.api_validator import validate_api_key, get_api_key, check_api_key
    
    # Set up WCAG logger
    logger = get_wcag_logger("distinguishable", console_output=True)
except ImportError:
    # Fallback to basic logging if utils modules are not found
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    # Fallback implementations if API validator is not found
    def validate_api_key(api_key, api_type="vision"):
        if not api_key:
            return False
        return len(api_key) >= 8
    
    def get_api_key(api_type="vision"):
        env_var_name = f"WCAG_{api_type.upper()}_API_KEY"
        return os.environ.get(env_var_name)
    
    def check_api_key(api_key, api_type="vision"):
        if not api_key:
            logger.warning(f"No {api_type} API key provided.")
            return False
        if not validate_api_key(api_key, api_type):
            logger.warning(f"Invalid {api_type} API key format.")
            return False
        return True

@keyword("Check1_4_1_UseOfColor")
def check_use_of_color(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.1 Use of Color (Level A)
    Color is not used as the only visual means of conveying information, indicating an action,
    prompting a response, or distinguishing a visual element.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_use_of_color()

@keyword("Check1_4_2_AudioControl")
def check_audio_control(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.2 Audio Control (Level A)
    If any audio plays automatically for more than 3 seconds, either a mechanism is available to pause or stop
    the audio, or a mechanism is available to control audio volume independently from the overall system volume level.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_audio_control()

@keyword("Check1_4_3_ContrastMinimum")
def check_contrast_minimum(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> List[Dict[str, Any]]:
    """
    Check SC 1.4.3 Contrast (Minimum) (Level AA)
    The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for:
    - Large Text: At least 3:1
    - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_contrast_minimum(screenshot)

@keyword("Check1_4_4_ResizeText")
def check_resize_text(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.4 Resize Text (Level AA)
    Text can be resized without assistive technology up to 200 percent without loss of content or functionality.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_resize_text()

@keyword("Check1_4_5_ImagesOfText")
def check_images_of_text(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> List[Dict[str, Any]]:
    """
    Check SC 1.4.5 Images of Text (Level AA)
    If the technologies being used can achieve the visual presentation, text is used to convey 
    information rather than images of text except for:
    - Customizable: The image of text can be visually customized to the user's requirements
    - Essential: A particular presentation of text is essential to the information being conveyed
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_images_of_text(screenshot)

@keyword("Check1_4_6_ContrastEnhanced")
def check_contrast_enhanced(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> List[Dict[str, Any]]:
    """
    Check SC 1.4.6 Contrast (Enhanced) (Level AAA)
    The visual presentation of text and images of text has a contrast ratio of at least 7:1, except for:
    - Large Text: At least 4.5:1
    - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_contrast_enhanced(screenshot)

@keyword("Check1_4_7_LowOrNoBackgroundAudio")
def check_low_or_no_background_audio(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.7 Low or No Background Audio (Level AAA)
    For prerecorded audio-only content that contains primarily speech, background sounds are at least 20 decibels
    lower than the foreground speech, can be turned off, or are not present.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_low_or_no_background_audio()

@keyword("Check1_4_8_VisualPresentation")
def check_visual_presentation(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.8 Visual Presentation (Level AAA)
    For the visual presentation of blocks of text, a mechanism is available to achieve:
    - Foreground and background colors can be selected by the user
    - Width is no more than 80 characters (40 if CJK)
    - Text is not justified
    - Line spacing is at least space-and-a-half
    - Text can be resized without assistive technology up to 200 percent
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_visual_presentation()

@keyword("Check1_4_9_ImagesOfTextNoException")
def check_images_of_text_no_exception(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> List[Dict[str, Any]]:
    """
    Check SC 1.4.9 Images of Text (No Exception) (Level AAA)
    Images of text are only used for pure decoration or where a particular presentation of text is essential
    to the information being conveyed.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_images_of_text_no_exception(screenshot)

@keyword("Check1_4_10_Reflow")
def check_reflow(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.10 Reflow (Level AA)
    Content can be presented without loss of information or functionality, and without requiring
    scrolling in two dimensions for:
    - Vertical scrolling content at a width equivalent to 320 CSS pixels
    - Horizontal scrolling content at a height equivalent to 256 CSS pixels
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_reflow()

@keyword("Check1_4_11_NonTextContrast")
def check_non_text_contrast(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> List[Dict[str, Any]]:
    """
    Check SC 1.4.11 Non-text Contrast (Level AA)
    The visual presentation of UI components and graphical objects has a contrast ratio of at least 3:1
    against adjacent color(s).
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_non_text_contrast(screenshot)

@keyword("Check1_4_12_TextSpacing")
def check_text_spacing(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.12 Text Spacing (Level AA)
    In content implemented using markup languages that support the following text style properties, no loss
    of content or functionality occurs by setting all of the following and by changing
    no other style property:
    - Line height (line spacing) to at least 1.5 times the font size
    - Spacing following paragraphs to at least 2 times the font size
    - Letter spacing (tracking) to at least 0.12 times the font size
    - Word spacing to at least 0.16 times the font size
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_text_spacing()

@keyword("Check1_4_13_ContentOnHoverOrFocus")
def check_content_on_hover_or_focus(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.13 Content on Hover or Focus (Level AA)
    Where receiving and then removing pointer hover or keyboard focus triggers additional content
    to become visible and then hidden, the following are true:
    - Dismissible: A mechanism is available to dismiss the additional content without moving pointer hover or keyboard focus
    - Hoverable: If pointer hover can trigger the additional content, then the pointer can be moved over the additional content without the additional content disappearing
    - Persistent: The additional content remains visible until the hover or focus trigger is removed, the user dismisses it, or its information is no longer valid
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url)
    return checker.check_content_on_hover_or_focus()

@keyword("Analyze1_4_Accessibility")
def analyze_distinguishable_accessibility(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze distinguishable accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Dictionary with results for each WCAG 2.1 distinguishable accessibility criterion
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return {'error': extraction_result['message']}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.run_all_checks(screenshot)

@keyword("Generate1_4_Report")
def generate_distinguishable_accessibility_report(source=None, html_content: str = "", url: str = "", api_key: str = "", include_html: bool = False, screenshot: str = None) -> str:
    """
    Generate a human-readable distinguishable accessibility report.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        include_html: Whether to include HTML formatting in the report
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Formatted report as string
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return f"Error: {extraction_result['message']}"
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.generate_report(include_html, screenshot)

@keyword("VerifyGuideline1_4_ComplianceA")
def check_distinguishable_level_a(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_compliance_level('A', screenshot)

@keyword("VerifyGuideline1_4_ComplianceAA")
def check_distinguishable_level_aa(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_compliance_level('AA', screenshot)

@keyword("VerifyGuideline1_4_ComplianceAAA")
def check_distinguishable_level_aaa(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.check_compliance_level('AAA', screenshot)

@keyword("Generate1_4_ComplianceReport")
def generate_distinguishable_compliance_report(source=None, html_content: str = "", url: str = "", api_key: str = "", level: str = "A", screenshot: str = None) -> str:
    """
    Generate a compliance report for WCAG 2.1 distinguishable accessibility at the specified level.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        level: Compliance level to check ('A', 'AA', or 'AAA')
        screenshot: Base64-encoded screenshot of the page (optional)
        
    Returns:
        Formatted compliance report as string
    """
    # Extract HTML if source is provided or if no HTML content is provided
    if source or not html_content:
        # If source is not specified but HTML content is empty, get current page
        if not source and not html_content:
            extraction_result = get_current_page_html()
        else:
            extraction_result = extract_and_parse(source)
        
        # Check if extraction was successful
        if extraction_result['status'] == 'error':
            return f"Error: {extraction_result['message']}"
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = DistinguishableChecker(html_content, url, api_key)
    return checker.generate_compliance_report(level, screenshot)

class DistinguishableChecker:
    """Analyzes web content for compliance with WCAG 2.1 distinguishable requirements."""
    
    def __init__(self, html_content: str = "", url: str = "", api_key: str = ""):
        """
        Initialize the DistinguishableChecker.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (for reference)
            api_key: Optional API key for Claude vision analysis
        """
        self.html_content = html_content
        self.url = url
        self.api_key = api_key
        self.soup = BeautifulSoup(html_content, 'html.parser') if html_content else None
        
        # Claude API endpoint
        self.claude_api_endpoint = "https://api.anthropic.com/v1/messages"
        
        # Cache for API responses to avoid duplicate calls
        self.api_response_cache = {}

    def set_content(self, html_content: str, url: str = ""):
        """
        Set or update the HTML content to analyze.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (optional)
        """
        self.html_content = html_content
        self.url = url if url else self.url
        self.soup = BeautifulSoup(html_content, 'html.parser')
        
    def call_claude_api(self, prompt: str, criterion: str, media_type: str = "text") -> Dict[str, Any]:
        """
        Call Claude API to analyze content for accessibility issues.
        
        Args:
            prompt: The prompt to send to Claude
            criterion: The WCAG criterion being checked
            media_type: The type of media to analyze ('text' or 'vision')
            
        Returns:
            JSON response from Claude or error information
        """
        # Check for API key
        if not self.api_key:
            return {
                "error": "Missing API key",
                "status": "error",
                "message": "No API key provided for Claude API access"
            }
        
        # Check cache first to avoid duplicate calls
        cache_key = f"{criterion}:{hash(prompt)}"
        if cache_key in self.api_response_cache:
            return self.api_response_cache[cache_key]
        
        try:
            # Set up the request headers
            headers = {
                "x-api-key": self.api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            # Set up the request payload
            payload = {
                "model": "claude-3-opus-20240229",
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt if media_type == "text" else [
                            {"type": "text", "text": prompt},
                            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": prompt.split("data:image/jpeg;base64,")[1] if "data:image/jpeg;base64," in prompt else prompt}}
                        ]
                    }
                ],
                "temperature": 0.0,
                "response_format": {"type": "json_object"}
            }
            
            # Make the request
            response = requests.post(
                self.claude_api_endpoint,
                headers=headers,
                json=payload
            )
            
            # Check response status
            if response.status_code == 200:
                result = response.json()
                # Extract the content from Claude's response
                content = result.get("content", [{}])[0].get("text", "{}")
                # Parse the JSON response
                json_response = json.loads(content)
                
                # Cache the response
                self.api_response_cache[cache_key] = json_response
                return json_response
            else:
                return {
                    "error": f"API request failed with status code {response.status_code}",
                    "status": "error",
                    "message": response.text
                }
                
        except Exception as e:
            logger.error(f"Error calling Claude API: {str(e)}")
            return {
                "error": str(e),
                "status": "error",
                "message": "Failed to call Claude API"
            }
    
    def check_use_of_color(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.1 Use of Color (Level A)
        Color is not used as the only visual means of conveying information, indicating an action,
        prompting a response, or distinguishing a visual element.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Look for potential color-only indications
        
        # 1. Check for links that may rely only on color to distinguish from surrounding text
        links = self.soup.find_all('a')
        for link in links:
            # Skip links with obvious visual cues
            if link.find('img') or link.find('i', class_=lambda x: x and ('icon' in x or 'fa-' in x)):
                continue
            
            # Check if link has text and styles that suggest color-only distinction
            link_text = link.get_text().strip()
            if link_text and len(link_text) > 1:
                # Check for underline style
                has_underline = False
                has_text_decoration_none = False
                
                # Check for inline styles removing underline
                if link.has_attr('style'):
                    style = link['style'].lower()
                    if 'text-decoration:none' in style.replace(' ', '') or 'text-decoration: none' in style:
                        has_text_decoration_none = True
                
                # If link might not have underline, report as potential issue
                if has_text_decoration_none:
                    issues.append({
                        'criterion': '1.4.1',
                        'criterion_name': 'Use of Color',
                        'level': 'A',
                        'element_info': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                        'issue': 'Link may rely only on color to distinguish from surrounding text',
                        'recommendation': 'Add underline or other visual cue besides color to distinguish links'
                    })
        
        # 2. Check for form elements with color-based indication
        form_elements = self.soup.find_all(['input', 'select', 'textarea'])
        for element in form_elements:
            # Check for error indication based on color
            has_error_class = False
            if element.has_attr('class'):
                element_classes = element['class'] if isinstance(element['class'], list) else element['class'].split()
                error_class_indicators = ['error', 'invalid', 'danger', 'warning']
                has_error_class = any(indicator in class_name.lower() for class_name in element_classes for indicator in error_class_indicators)
            
            # If element has error class but no other visual indication
            if has_error_class:
                # Check if there's a text error message associated with the element
                has_error_message = False
                if element.has_attr('id'):
                    # Look for associated error message
                    error_id = element['id'] + '-error'
                    error_message = self.soup.find(id=error_id)
                    if error_message:
                        has_error_message = True
                
                # Look for error icon
                has_error_icon = bool(element.find_next('i', class_=lambda x: x and ('error' in x or 'invalid' in x or 'warning' in x)))
                
                if not (has_error_message or has_error_icon):
                    issues.append({
                        'criterion': '1.4.1',
                        'criterion_name': 'Use of Color',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Form element may use only color to indicate error state',
                        'recommendation': 'Add error icons, text, or other non-color indicators for error states'
                    })
        
        # 3. Check for color-based information in charts and graphs
        chart_elements = self.soup.select('[class*="chart"], [class*="graph"], [id*="chart"], [id*="graph"]')
        for chart in chart_elements:
            # Check if chart has a legend, labels, or patterns
            has_legend = bool(chart.select('[class*="legend"], [id*="legend"]'))
            has_labels = bool(chart.select('text, [class*="label"], [id*="label"]'))
            has_patterns = bool(chart.select('[fill*="url(#"], [stroke*="url(#"], [class*="pattern"], [id*="pattern"]'))
            
            if not (has_legend or has_labels or has_patterns):
                issues.append({
                    'criterion': '1.4.1',
                    'criterion_name': 'Use of Color',
                    'level': 'A',
                    'element_info': str(chart)[:100] + ('...' if len(str(chart)) > 100 else ''),
                    'issue': 'Chart or graph may rely only on color to convey information',
                    'recommendation': 'Add text labels, patterns, or other non-color indicators to charts and graphs'
                })
        
        # 4. Check for color-based status indicators
        status_indicators = self.soup.select('[class*="status"], [id*="status"], [class*="state"], [id*="state"]')
        for status in status_indicators:
            # Skip if there's text content
            if status.get_text().strip():
                continue
            
            # If status indicator is empty (likely color-only)
            has_aria_label = status.has_attr('aria-label') and bool(status['aria-label'].strip())
            has_title = status.has_attr('title') and bool(status['title'].strip())
            
            if not (has_aria_label or has_title):
                issues.append({
                    'criterion': '1.4.1',
                    'criterion_name': 'Use of Color',
                    'level': 'A',
                    'element_info': str(status)[:100] + ('...' if len(str(status)) > 100 else ''),
                    'issue': 'Status indicator may rely only on color to convey information',
                    'recommendation': 'Add text, icons, or patterns to status indicators in addition to color'
                })
        
        return issues
            
    def check_audio_control(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.2 Audio Control (Level A)
        If any audio on a Web page plays automatically for more than 3 seconds, either a mechanism
        is available to pause or stop the audio, or a mechanism is available to control audio
        volume independently from the overall system volume level.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Find audio elements with autoplay
        autoplay_audio = self.soup.select('audio[autoplay], video[autoplay]')
        
        for audio in autoplay_audio:
            # Check if there's a control mechanism
            has_controls = audio.has_attr('controls')
            
            # Check if there's a custom control mechanism
            audio_id = audio.get('id', '')
            custom_controls = False
            
            if audio_id:
                # Look for elements that might control this audio
                control_buttons = self.soup.select(f'[aria-controls="{audio_id}"], button[onclick*="{audio_id}"], a[onclick*="{audio_id}"]')
                custom_controls = bool(control_buttons)
            
            # Check for muted attribute
            is_muted = audio.has_attr('muted')
            
            # If autoplay without controls and not muted
            if not (has_controls or custom_controls or is_muted):
                issues.append({
                    'criterion': '1.4.2',
                    'criterion_name': 'Audio Control',
                    'level': 'A',
                    'element_info': str(audio)[:100] + ('...' if len(str(audio)) > 100 else ''),
                    'issue': 'Audio/video with autoplay attribute lacks controls or mute option',
                    'recommendation': 'Add controls to all autoplay audio/video or set the muted attribute'
                })
        
        # Check for potential background audio using object elements
        objects = self.soup.find_all('object')
        for obj in objects:
            # Check if it's likely audio/video content
            mime_type = obj.get('type', '').lower()
            is_audio_video = 'audio' in mime_type or 'video' in mime_type or 'flash' in mime_type
            
            if is_audio_video:
                # Check for control mechanism
                has_param_controls = bool(obj.find('param', {'name': 'controls', 'value': 'true'}))
                
                if not has_param_controls:
                    issues.append({
                        'criterion': '1.4.2',
                        'criterion_name': 'Audio Control',
                        'level': 'A',
                        'element_info': str(obj)[:100] + ('...' if len(str(obj)) > 100 else ''),
                        'issue': 'Object element with audio/video content may lack controls',
                        'recommendation': 'Add controls to all audio/video content or ensure autoplay is disabled'
                    })
        
        # Check for potentially problematic embed elements
        embeds = self.soup.find_all('embed')
        for embed in embeds:
            # Check if it's likely audio/video content
            src = embed.get('src', '').lower()
            type_attr = embed.get('type', '').lower()
            is_audio_video = ('audio' in src or 'video' in src or 'mp3' in src or 'mp4' in src or 
                            'audio' in type_attr or 'video' in type_attr)
            
            if is_audio_video:
                issues.append({
                    'criterion': '1.4.2',
                    'criterion_name': 'Audio Control',
                    'level': 'A',
                    'element_info': str(embed)[:100] + ('...' if len(str(embed)) > 100 else ''),
                    'issue': 'Embedded audio/video content may play automatically without controls',
                    'recommendation': 'Ensure all embedded audio/video content has controls or does not autoplay'
                })
        
        # Check for audio in iframes (common for ad content)
        iframes = self.soup.find_all('iframe')
        for iframe in iframes:
            src = iframe.get('src', '').lower()
            if 'ad' in src or 'advertisement' in src:
                issues.append({
                    'criterion': '1.4.2',
                    'criterion_name': 'Audio Control',
                    'level': 'A',
                    'element_info': str(iframe)[:100] + ('...' if len(str(iframe)) > 100 else ''),
                    'issue': 'Iframe may contain autoplay audio without controls',
                    'recommendation': 'Ensure all iframe content with audio has controls or does not autoplay'
                })
        
        return issues

    def check_contrast_minimum(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.3 Contrast (Minimum) (Level AA)
        The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for:
        - Large Text: At least 3:1
        - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
        - Logotypes: Text that is part of a logo or brand name
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check if we're using vision API with a screenshot
        if self.api_key and screenshot:
            vision_issues = self._analyze_contrast_with_vision(screenshot, "1.4.3", "4.5:1", "3:1")
            if vision_issues:
                return vision_issues
        
        # CSS-based analysis (less accurate, but can catch some issues)
        
        # 1. Check text elements with explicit colors
        text_elements = self.soup.find_all(['p', 'span', 'div', 'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'button', 'label'])
        
        for element in text_elements:
            # Skip empty elements
            if not element.get_text().strip():
                continue
                
            # Check for explicit foreground color
            has_color = element.has_attr('style') and ('color:' in element['style'] or 'color :' in element['style'])
            
            # Check for explicit background color
            has_bg_color = element.has_attr('style') and ('background-color:' in element['style'] or 'background-color :' in element['style'])
            
            if has_color or has_bg_color:
                issues.append({
                    'criterion': '1.4.3',
                    'criterion_name': 'Contrast (Minimum)',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Element has explicitly set colors that should be checked for sufficient contrast',
                    'recommendation': 'Ensure text has a contrast ratio of at least 4.5:1 (3:1 for large text)'
                })
        
        # 2. Check for elements with light gray text (common issue)
        light_gray_elements = []
        for element in text_elements:
            if element.has_attr('style') and ('color:' in element['style'] or 'color :' in element['style']):
                style = element['style'].lower()
                # Check for light gray colors in various formats
                if ('color: #ccc' in style or 'color: #ddd' in style or 'color: #eee' in style or 
                    'color: #c0c0c0' in style or 'color: #d0d0d0' in style or 'color: #e0e0e0' in style or
                    'color: rgb(200, 200, 200)' in style or 'color: rgb(220, 220, 220)' in style or
                    'color: rgba(200, 200, 200,' in style or 'color: rgba(220, 220, 220,' in style or
                    'color: lightgray' in style or 'color: silver' in style or 'color: grey' in style):
                    light_gray_elements.append(element)
        
        for element in light_gray_elements:
            issues.append({
                'criterion': '1.4.3',
                'criterion_name': 'Contrast (Minimum)',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element appears to use light gray text which may have insufficient contrast',
                'recommendation': 'Use darker text colors to ensure a minimum contrast ratio of 4.5:1'
            })
        
        # 3. Check for elements with class names suggesting low contrast
        low_contrast_classes = self.soup.select('.text-muted, .text-light, .text-gray, .text-grey, .light-text, .muted, .subtle')
        
        for element in low_contrast_classes:
            if element.get_text().strip():
                issues.append({
                    'criterion': '1.4.3',
                    'criterion_name': 'Contrast (Minimum)',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Element has class suggesting low contrast text',
                    'recommendation': 'Ensure text has a contrast ratio of at least 4.5:1 (3:1 for large text)'
                })
        
        return issues

    def check_resize_text(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.4 Resize Text (Level AA)
        Text can be resized without assistive technology up to 200 percent without loss of content or functionality.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # 1. Check for fixed font sizes
        fixed_font_elements = []
        
        # Find elements with fixed pixel sizes
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and ('font-size' in tag['style'] or 'font-size:' in tag['style'])):
            style = element['style'].lower()
            # Check for fixed pixel sizes
            if 'font-size:' in style or 'font-size :' in style:
                if 'px' in style and not ('em' in style or 'rem' in style or '%' in style):
                    fixed_font_elements.append(element)
        
        for element in fixed_font_elements:
            issues.append({
                'criterion': '1.4.4',
                'criterion_name': 'Resize Text',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element uses fixed pixel size for fonts',
                'recommendation': 'Use relative font sizes (em, rem, or %) instead of fixed pixel sizes'
            })
        
        # 2. Check for fixed container widths that might clip text
        fixed_containers = []
        
        # Find elements with fixed widths and overflow:hidden
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and ('width' in tag['style'] or 'width:' in tag['style'])):
            style = element['style'].lower()
            # Check for fixed width with overflow hidden
            if ('width:' in style or 'width :' in style) and 'px' in style:
                if 'overflow:' in style and ('hidden' in style or 'clip' in style):
                    fixed_containers.append(element)
        
        for element in fixed_containers:
            issues.append({
                'criterion': '1.4.4',
                'criterion_name': 'Resize Text',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Fixed-width container with overflow:hidden may clip text when resized',
                'recommendation': 'Use relative widths or ensure overflow is handled properly when text is resized'
            })
        
        # 3. Check meta viewport settings
        viewport = self.soup.find('meta', attrs={'name': 'viewport'})
        if viewport and viewport.has_attr('content'):
            content = viewport['content'].lower()
            if 'user-scalable=no' in content or 'maximum-scale=1' in content:
                issues.append({
                    'criterion': '1.4.4',
                    'criterion_name': 'Resize Text',
                    'level': 'AA',
                    'element_info': str(viewport),
                    'issue': 'Meta viewport settings prevent text resizing',
                    'recommendation': 'Remove "user-scalable=no" and ensure maximum-scale is at least 2.0'
                })
        
        return issues

    def check_images_of_text(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.5 Images of Text (Level AA)
        If the technologies being used can achieve the visual presentation, text is used to convey 
        information rather than images of text except for:
        - Customizable: The image of text can be visually customized to the user's requirements
        - Essential: A particular presentation of text is essential to the information being conveyed
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check if we're using vision API with a screenshot
        if self.api_key and screenshot:
            vision_issues = self._analyze_images_of_text_with_vision(screenshot, "1.4.5")
            if vision_issues:
                return vision_issues
        
        # Find all images
        images = self.soup.find_all('img')
        
        potential_text_images = []
        for img in images:
            # Skip small images (like icons)
            if img.has_attr('width') and img.has_attr('height'):
                try:
                    width = int(img['width'])
                    height = int(img['height'])
                    if width < 50 or height < 20:  # Too small to contain substantial text
                        continue
                except (ValueError, TypeError):
                    pass  # Couldn't parse dimensions, continue checking
            
            # Check for images that might contain text
            alt_text = img.get('alt', '').lower()
            src = img.get('src', '').lower()
            
            # Check filename and alt text for signs of text in image
            text_indicators = ['text', 'heading', 'title', 'caption', 'quote', 'banner', 'slogan', 'message']
            has_text_indicator = (
                any(indicator in alt_text for indicator in text_indicators) or
                any(indicator in src for indicator in text_indicators)
            )
            
            # Check for file names suggesting formatted text
            is_formatted_text = (
                'heading' in src or 'title' in src or 'banner' in src or
                'hero' in src or 'quote' in src or 'text' in src
            )
            
            if has_text_indicator or is_formatted_text:
                potential_text_images.append(img)
        
        for img in potential_text_images:
            issues.append({
                'criterion': '1.4.5',
                'criterion_name': 'Images of Text',
                'level': 'AA',
                'element_info': str(img)[:100] + ('...' if len(str(img)) > 100 else ''),
                'issue': 'Image may contain text that should be HTML text instead',
                'recommendation': 'Use actual text instead of images of text when possible'
            })
        
        return issues

    def check_contrast_enhanced(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.6 Contrast (Enhanced) (Level AAA)
        The visual presentation of text and images of text has a contrast ratio of at least 7:1, except for:
        - Large Text: At least 4.5:1
        - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
        - Logotypes: Text that is part of a logo or brand name
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check if we're using vision API with a screenshot
        if self.api_key and screenshot:
            vision_issues = self._analyze_contrast_with_vision(screenshot, "1.4.6", "7:1", "4.5:1")
            if vision_issues:
                return vision_issues
        
        # CSS-based analysis (less accurate, but can catch some issues)
        
        # 1. Check text elements with explicit colors
        text_elements = self.soup.find_all(['p', 'span', 'div', 'a', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'td', 'th', 'button', 'label'])
        
        for element in text_elements:
            # Skip empty elements
            if not element.get_text().strip():
                continue
                
            # Check for explicit foreground color
            has_color = element.has_attr('style') and ('color:' in element['style'] or 'color :' in element['style'])
            
            # Check for explicit background color
            has_bg_color = element.has_attr('style') and ('background-color:' in element['style'] or 'background-color :' in element['style'])
            
            if has_color or has_bg_color:
                issues.append({
                    'criterion': '1.4.6',
                    'criterion_name': 'Contrast (Enhanced)',
                    'level': 'AAA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Element has explicitly set colors that should be checked for enhanced contrast',
                    'recommendation': 'Ensure text has a contrast ratio of at least 7:1 (4.5:1 for large text)'
                })
        
        # 2. Check for elements with medium gray text (might pass AA but fail AAA)
        medium_gray_elements = []
        for element in text_elements:
            if element.has_attr('style') and ('color:' in element['style'] or 'color :' in element['style']):
                style = element['style'].lower()
                # Check for medium gray colors in various formats
                if ('color: #999' in style or 'color: #888' in style or 'color: #777' in style or 
                    'color: #909090' in style or 'color: #808080' in style or 'color: #707070' in style or
                    'color: rgb(150, 150, 150)' in style or 'color: rgb(120, 120, 120)' in style or
                    'color: rgba(150, 150, 150,' in style or 'color: rgba(120, 120, 120,' in style or
                    'color: gray' in style or 'color: darkgray' in style):
                    medium_gray_elements.append(element)
        
        for element in medium_gray_elements:
            issues.append({
                'criterion': '1.4.6',
                'criterion_name': 'Contrast (Enhanced)',
                'level': 'AAA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element appears to use medium gray text which may have insufficient contrast for AAA',
                'recommendation': 'Use darker text colors to ensure a minimum contrast ratio of 7:1'
            })
        
        return issues

    def check_low_or_no_background_audio(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.7 Low or No Background Audio (Level AAA)
        For prerecorded audio-only content that contains primarily speech, background sounds
        are at least 20 decibels lower than the foreground speech, can be turned off, or are not present.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Find audio elements
        audio_elements = self.soup.find_all('audio')
        
        for audio in audio_elements:
            # Skip elements with controls (user can control background audio)
            if audio.has_attr('controls'):
                continue
                
            # Check for descriptions suggesting speech content
            if audio.has_attr('title') or audio.has_attr('aria-label'):
                title = audio.get('title', '').lower()
                aria_label = audio.get('aria-label', '').lower()
                
                speech_indicators = ['speech', 'talk', 'interview', 'podcast', 'narration', 'lecture', 'voice']
                has_speech = any(indicator in title or indicator in aria_label for indicator in speech_indicators)
                
                if has_speech:
                    issues.append({
                        'criterion': '1.4.7',
                        'criterion_name': 'Low or No Background Audio',
                        'level': 'AAA',
                        'element_info': str(audio)[:100] + ('...' if len(str(audio)) > 100 else ''),
                        'issue': 'Audio element with speech content should have low or no background sounds',
                        'recommendation': 'Ensure background sounds are at least 20dB lower than speech or provide a version without background audio'
                    })
        
        # Check for video elements that might contain speech
        video_elements = self.soup.find_all('video')
        
        for video in video_elements:
            # Check for descriptions suggesting speech content
            if video.has_attr('title') or video.has_attr('aria-label'):
                title = video.get('title', '').lower()
                aria_label = video.get('aria-label', '').lower()
                
                speech_indicators = ['speech', 'talk', 'interview', 'podcast', 'narration', 'lecture', 'voice']
                has_speech = any(indicator in title or indicator in aria_label for indicator in speech_indicators)
                
                if has_speech:
                    issues.append({
                        'criterion': '1.4.7',
                        'criterion_name': 'Low or No Background Audio',
                        'level': 'AAA',
                        'element_info': str(video)[:100] + ('...' if len(str(video)) > 100 else ''),
                        'issue': 'Video element with speech content should have low or no background sounds',
                        'recommendation': 'Ensure background sounds are at least 20dB lower than speech or provide a version without background audio'
                    })
        
        return issues

    def check_visual_presentation(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.8 Visual Presentation (Level AAA)
        For the visual presentation of blocks of text, a mechanism is available to achieve:
        - Foreground and background colors can be selected by the user
        - Width is no more than 80 characters (40 if CJK)
        - Text is not justified
        - Line spacing is at least space-and-a-half
        - Text can be resized without assistive technology up to 200 percent
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # 1. Check for forced text justification
        justified_text_elements = []
        
        # Look for elements with text-align: justify
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and 'text-align' in tag['style']):
            style = element['style'].lower()
            if 'text-align: justify' in style or 'text-align:justify' in style:
                justified_text_elements.append(element)
        
        # Also check for class names suggesting justified text
        justified_classes = self.soup.select('.justified, .justify, .text-justify')
        justified_text_elements.extend(justified_classes)
        
        for element in justified_text_elements:
            issues.append({
                'criterion': '1.4.8',
                'criterion_name': 'Visual Presentation',
                'level': 'AAA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Text is justified, which can reduce readability',
                'recommendation': 'Avoid justified text alignment; use left-aligned text instead'
            })
        
        # 2. Check for insufficient line spacing
        tight_line_spacing_elements = []
        
        # Look for elements with line-height less than 1.5
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and 'line-height' in tag['style']):
            style = element['style'].lower()
            
            # Extract line-height value
            line_height_match = re.search(r'line-height:\s*([0-9.]+)', style)
            if line_height_match:
                line_height = float(line_height_match.group(1))
                if line_height < 1.5:
                    tight_line_spacing_elements.append(element)
        
        for element in tight_line_spacing_elements:
            issues.append({
                'criterion': '1.4.8',
                'criterion_name': 'Visual Presentation',
                'level': 'AAA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Line spacing is less than 1.5',
                'recommendation': 'Set line-height to at least 1.5 for better readability'
            })
        
        # 3. Check for long line length (more than 80 characters)
        text_blocks = self.soup.find_all(['p', 'div', 'article', 'section'])
        
        for block in text_blocks:
            # Get text content and check for long lines
            text = block.get_text()
            lines = text.split('\n')
            
            for line in lines:
                # Skip very short lines
                if len(line.strip()) < 20:
                    continue
                    
                if len(line.strip()) > 80:
                    issues.append({
                        'criterion': '1.4.8',
                        'criterion_name': 'Visual Presentation',
                        'level': 'AAA',
                        'element_info': str(block)[:100] + ('...' if len(str(block)) > 100 else ''),
                        'issue': 'Text block has lines longer than 80 characters',
                        'recommendation': 'Limit width of text blocks to no more than 80 characters per line'
                    })
                    break  # One issue per block is enough
        
        # 4. Check if foreground/background colors can be selected by user
        # This would typically require theme switchers or similar user controls
        has_theme_switcher = bool(self.soup.select('[class*="theme"], [id*="theme"], [aria-label*="theme"], [class*="color"], [id*="color"]'))
        
        if not has_theme_switcher:
            issues.append({
                'criterion': '1.4.8',
                'criterion_name': 'Visual Presentation',
                'level': 'AAA',
                'element_info': 'Entire page',
                'issue': 'No apparent mechanism for users to select foreground and background colors',
                'recommendation': 'Provide a theme switcher or similar control to allow users to select colors'
            })
        
        return issues

    def check_images_of_text_no_exception(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.9 Images of Text (No Exception) (Level AAA)
        Images of text are only used for pure decoration or where a particular presentation of text is essential
        to the information being conveyed.
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check if we're using vision API with a screenshot
        if self.api_key and screenshot:
            vision_issues = self._analyze_images_of_text_with_vision(screenshot, "1.4.9")
            if vision_issues:
                return vision_issues
        
        # Find all images
        images = self.soup.find_all('img')
        
        # Check for images that might contain text
        potential_text_images = []
        for img in images:
            # Skip images that are explicitly marked as decorative
            if img.has_attr('role') and img['role'] == 'presentation':
                continue
                
            # Check alt text and src for indications of text in the image
            alt_text = img.get('alt', '').lower()
            src = img.get('src', '').lower()
            
            # Use more stringent criteria for AAA than for AA
            text_indicators = ['text', 'heading', 'title', 'caption', 'quote', 'banner', 'slogan', 'message', 'word', 'description']
            has_text_indicator = (
                any(indicator in alt_text for indicator in text_indicators) or
                any(indicator in src for indicator in text_indicators)
            )
            
            if has_text_indicator:
                # Skip if it's likely a logo
                is_logo = 'logo' in src or 'logo' in alt_text or 'brand' in src or 'brand' in alt_text
                if not is_logo:
                    potential_text_images.append(img)
        
        for img in potential_text_images:
            issues.append({
                'criterion': '1.4.9',
                'criterion_name': 'Images of Text (No Exception)',
                'level': 'AAA',
                'element_info': str(img)[:100] + ('...' if len(str(img)) > 100 else ''),
                'issue': 'Image appears to contain text that should be HTML text instead',
                'recommendation': 'Replace images of text with actual text unless the particular presentation is essential'
            })
        
        return issues

    def check_reflow(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.10 Reflow (Level AA)
        Content can be presented without loss of information or functionality, and without requiring
        scrolling in two dimensions for:
        - Vertical scrolling content at a width equivalent to 320 CSS pixels
        - Horizontal scrolling content at a height equivalent to 256 CSS pixels
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # 1. Check meta viewport settings
        viewport = self.soup.find('meta', attrs={'name': 'viewport'})
        if not viewport or not viewport.has_attr('content'):
            issues.append({
                'criterion': '1.4.10',
                'criterion_name': 'Reflow',
                'level': 'AA',
                'element_info': 'Missing viewport meta tag',
                'issue': 'Page is missing the viewport meta tag, which is necessary for proper responsive behavior',
                'recommendation': 'Add <meta name="viewport" content="width=device-width, initial-scale=1.0">'
            })
        elif viewport.has_attr('content'):
            content = viewport['content'].lower()
            if 'user-scalable=no' in content:
                issues.append({
                    'criterion': '1.4.10',
                    'criterion_name': 'Reflow',
                    'level': 'AA',
                    'element_info': str(viewport),
                    'issue': 'Viewport disables scaling, which can prevent effective reflow',
                    'recommendation': 'Remove "user-scalable=no" from the viewport meta tag'
                })
            if 'initial-scale=1.0' not in content and 'initial-scale=1' not in content:
                issues.append({
                    'criterion': '1.4.10',
                    'criterion_name': 'Reflow',
                    'level': 'AA',
                    'element_info': str(viewport),
                    'issue': 'Viewport meta tag missing initial-scale setting',
                    'recommendation': 'Set initial-scale=1.0 in the viewport meta tag'
                })
        
        # 2. Check for fixed width elements that might prevent reflow
        fixed_width_elements = []
        min_width_elements = []
        
        # Look for elements with fixed widths in pixels
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and ('width:' in tag['style'] or 'min-width:' in tag['style'])):
            style = element['style'].lower()
            
            # Check for fixed width
            if 'width:' in style or 'width :' in style:
                width_match = re.search(r'width\s*:\s*(\d+)px', style)
                if width_match and int(width_match.group(1)) > 320:
                    fixed_width_elements.append(element)
            
            # Check for min-width
            if 'min-width:' in style or 'min-width :' in style:
                min_width_match = re.search(r'min-width\s*:\s*(\d+)px', style)
                if min_width_match and int(min_width_match.group(1)) > 320:
                    min_width_elements.append(element)
        
        for element in fixed_width_elements:
            issues.append({
                'criterion': '1.4.10',
                'criterion_name': 'Reflow',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element has fixed width greater than 320px which may prevent proper reflow',
                'recommendation': 'Use relative width units (%, em, rem) or ensure responsive behavior with media queries'
            })
        
        for element in min_width_elements:
            issues.append({
                'criterion': '1.4.10',
                'criterion_name': 'Reflow',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element has minimum width greater than 320px which may prevent proper reflow',
                'recommendation': 'Reduce or remove min-width constraints to allow content to reflow on small screens'
            })
        
        # 3. Check for tables without responsive design
        tables = self.soup.find_all('table')
        for table in tables:
            # Skip tables that might be used for layout
            is_layout_table = table.has_attr('role') and table['role'] in ['presentation', 'none']
            if is_layout_table:
                continue
                
            # Check if table has any responsive features
            has_responsive_class = False
            if table.has_attr('class'):
                responsive_indicators = ['responsive', 'table-responsive', 'mobile', 'flex']
                has_responsive_class = any(indicator in cls for cls in table['class'] for indicator in responsive_indicators)
            
            if not has_responsive_class:
                issues.append({
                    'criterion': '1.4.10',
                    'criterion_name': 'Reflow',
                    'level': 'AA',
                    'element_info': str(table)[:100] + ('...' if len(str(table)) > 100 else ''),
                    'issue': 'Table lacks responsive design features',
                    'recommendation': 'Make tables responsive using techniques like horizontal scrolling containers, collapsible rows, or linearizing content on small screens'
                })
        
        # 4. Check for elements that might cause horizontal scrolling
        overflow_x_elements = []
        
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and 'overflow-x:' in tag['style']):
            style = element['style'].lower()
            if 'overflow-x: auto' in style or 'overflow-x:auto' in style or 'overflow-x: scroll' in style or 'overflow-x:scroll' in style:
                overflow_x_elements.append(element)
        
        for element in overflow_x_elements:
            issues.append({
                'criterion': '1.4.10',
                'criterion_name': 'Reflow',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element with overflow-x may cause horizontal scrolling',
                'recommendation': 'Consider alternative ways to present content that don\'t require horizontal scrolling at narrow widths'
            })
        
        return issues

    def check_non_text_contrast(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.11 Non-text Contrast (Level AA)
        The visual presentation of UI components and graphical objects has a contrast ratio of at least 3:1
        against adjacent color(s).
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check if we're using vision API with a screenshot
        if self.api_key and screenshot:
            vision_issues = self._analyze_non_text_contrast_with_vision(screenshot, "1.4.11", "3:1")
            if vision_issues:
                return vision_issues
        
        # Look for interactive UI components
        interactive_elements = self.soup.select('button, [role="button"], input[type="checkbox"], input[type="radio"], [role="checkbox"], [role="radio"], input[type="submit"], input[type="reset"]')
        
        for element in interactive_elements:
            # Check if element has explicit colors
            has_color = element.has_attr('style') and ('color:' in element['style'] or 'background-color:' in element['style'] or 'border-color:' in element['style'])
            
            if has_color:
                issues.append({
                    'criterion': '1.4.11',
                    'criterion_name': 'Non-text Contrast',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'UI component may have insufficient contrast',
                    'recommendation': 'Ensure UI components have a contrast ratio of at least 3:1 against adjacent colors'
                })
        
        # Check for SVG graphics
        svg_elements = self.soup.find_all('svg')
        
        for svg in svg_elements:
            # Check if it's a standalone graphic (not inside a button or link)
            if not (svg.parent and svg.parent.name in ['button', 'a']):
                issues.append({
                    'criterion': '1.4.11',
                    'criterion_name': 'Non-text Contrast',
                    'level': 'AA',
                    'element_info': str(svg)[:100] + ('...' if len(str(svg)) > 100 else ''),
                    'issue': 'SVG graphic may have insufficient contrast',
                    'recommendation': 'Ensure graphical objects have a contrast ratio of at least 3:1 against adjacent colors'
                })