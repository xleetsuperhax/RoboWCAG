#!/usr/bin/env python3
"""
text_alternatives.py - Module for analyzing text alternatives for non-text content in WCAG 2.1

This module provides functionality to evaluate web content against the text alternatives
success criteria defined in WCAG 2.1 Guideline 1.1, including:
- 1.1.1: Non-text Content (Level A)

It identifies issues with images, multimedia, and other non-text content that lack proper
text alternatives, and provides Robot Framework keywords to test compliance.
"""

import re
import logging
from bs4 import BeautifulSoup, Tag
from typing import Dict, List, Tuple, Optional, Any, Union
from robot.api.deco import keyword, not_keyword
from RoboWCAG.utils.html_extractor import extract_and_parse, get_current_page_html

# Import helper modules
try:
    from ..utils.element_finder import find_images, find_iframes
    from ..utils.attribute_validator import validate_alt_text, validate_iframe_title
    from ..utils.wcag_logger import get_wcag_logger, WCAGCriteria
except ImportError:
    # For standalone usage or testing
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    try:
        from RoboWCAG.utils.element_finder import find_images, find_iframes
        from RoboWCAG.utils.attribute_validator import validate_alt_text, validate_iframe_title
        from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    except ImportError:
        # Fallback for direct testing
        logging.warning("Could not import helper modules. Running with limited functionality.")

# Configure logging
logger = get_wcag_logger('text_alternatives') if 'get_wcag_logger' in locals() else logging.getLogger('text_alternatives')
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

@keyword("Check1_1_1_NonTextContent")
def check_non_text_content(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.1.1 Non-text Content (Level A)
    All non-text content that is presented to the user has a text alternative 
    that serves the equivalent purpose.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_non_text_content()

@keyword("Analyze1_1_Accessibility")
def analyze_text_alternatives(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze text alternatives accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
    Returns:
        Dictionary with results for each aspect of WCAG 2.1 text alternatives criterion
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.run_all_checks()


@keyword("Generate1_1_Report")
def generate_text_alternatives_report(source=None, html_content: str = "", url: str = "", api_key: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable text alternatives accessibility report.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        include_html: Whether to include HTML formatting in the report
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.generate_report(include_html)

@keyword("VerifyGuideline1_1_ComplianceA")
def check_text_alternatives_level_a(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A text alternatives accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_compliance_level('A')

@keyword("VerifyGuideline1_1_ComplianceAA")
def check_text_alternatives_level_aa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA text alternatives accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_compliance_level('AA')

@keyword("VerifyGuideline1_1_ComplianceAAA")
def check_text_alternatives_level_aaa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA text alternatives accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_compliance_level('AAA')

@keyword("Generate1_1_ComplianceReport")
def generate_text_alternatives_compliance_report(source=None, html_content: str = "", url: str = "", api_key: str = "", level: str = "A") -> str:
    """
    Generate a compliance report for WCAG 2.1 text alternatives accessibility.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        level: Compliance level to check ('A', 'AA', or 'AAA')
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.generate_compliance_report(level)

@keyword("CheckImageAltText")
def check_image_alt_text(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check that all images have appropriate alt text (SC 1.1.1 Non-text Content).
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_image_alt_text()

@keyword("CheckMultimediaAlternatives")
def check_multimedia_alternatives(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check that all multimedia content has appropriate alternatives (SC 1.1.1 Non-text Content).
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_multimedia_alternatives()

@keyword("CheckIframeAlternatives")
def check_iframe_alternatives(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check that all iframes have appropriate title attributes (SC 1.1.1 Non-text Content).
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_iframe_alternatives()

@keyword("CheckCaptchaAlternatives")
def check_captcha_alternatives(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check that CAPTCHA implementations have appropriate alternatives (SC 1.1.1 Non-text Content).
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for external services
        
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
    
    checker = TextAlternativesChecker(html_content, url, api_key)
    return checker.check_captcha_alternatives()

class TextAlternativesChecker:
    """Analyzes web content for compliance with WCAG 2.1 text alternatives requirements."""
    
    def __init__(self, html_content: str = "", url: str = "", api_key: str = ""):
        """
        Initialize the TextAlternativesChecker.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (for reference)
            api_key: Optional API key for external services (if needed)
        """
        self.html_content = html_content
        self.url = url
        self.api_key = api_key
        self.soup = BeautifulSoup(html_content, 'html.parser') if html_content else None
        self.issues = []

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

    def check_non_text_content(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.1.1 Non-text Content (Level A)
        All non-text content that is presented to the user has a text alternative 
        that serves the equivalent purpose.
        
        Returns:
            List of issues found
        """
        # Collect issues from all specific checks for non-text content
        issues = []
        
        # Run all the specific checks
        issues.extend(self.check_image_alt_text())
        issues.extend(self.check_multimedia_alternatives())
        issues.extend(self.check_iframe_alternatives())
        issues.extend(self.check_captcha_alternatives())
        issues.extend(self.check_ascii_art_alternatives())
        issues.extend(self.check_text_in_images())
        
        return issues

    def check_image_alt_text(self) -> List[Dict[str, Any]]:
        """
        Check that all images have appropriate alt text (SC 1.1.1 Non-text Content).
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Find all images using the element_finder helper if available
        if 'find_images' in globals():
            images = find_images(self.soup)
        else:
            # Fallback implementation if helper module isn't available
            images = []
            for img in self.soup.find_all('img'):
                images.append({
                    'element': img,
                    'element_type': 'img',
                    'alt_text': img.get('alt', ''),
                    'has_alt': img.has_attr('alt'),
                    'aria_hidden': img.get('aria-hidden', ''),
                    'role': img.get('role', ''),
                    'is_decorative': img.has_attr('alt') and img.get('alt', '') == '',
                    'src': img.get('src', ''),
                    'parent_link': img.find_parent('a') is not None
                })
            
            # Add SVG elements
            for svg in self.soup.find_all('svg'):
                title_elem = svg.find('title')
                desc_elem = svg.find('desc')
                images.append({
                    'element': svg,
                    'element_type': 'svg',
                    'has_title': title_elem is not None,
                    'title_text': title_elem.get_text() if title_elem else '',
                    'has_desc': desc_elem is not None,
                    'desc_text': desc_elem.get_text() if desc_elem else '',
                    'aria_label': svg.get('aria-label', ''),
                    'aria_labelledby': svg.get('aria-labelledby', ''),
                    'aria_hidden': svg.get('aria-hidden', ''),
                    'role': svg.get('role', '')
                })
        
        # Check each image for proper alternative text
        for img in images:
            if not isinstance(img, dict):
                logger.warning(f"Invalid image object: {img}")
                continue
                
            element_type = img.get('element_type', '')
            element = img.get('element')
            
            if not element:
                logger.warning("Image object missing element")
                continue
            
            # Skip decorative images that are properly marked
            if (element_type == 'img' and 
                img.get('is_decorative', False) and 
                (img.get('aria_hidden', '') == 'true' or img.get('role', '') == 'presentation')):
                continue
                
            # Skip SVGs that are marked as decorative
            if (element_type == 'svg' and 
                (img.get('aria_hidden', '') == 'true' or img.get('role', '') == 'presentation')):
                continue
            
            # Check for alternative text based on element type
            if element_type == 'img':
                if not img.get('has_alt', False):
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Image missing alt attribute',
                        'recommendation': 'Add an alt attribute to the image. Use empty alt (alt="") for decorative images.'
                    })
                elif not img.get('alt_text', '') and not img.get('is_decorative', False):
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Image has empty alt text but is not marked as decorative',
                        'recommendation': 'Add descriptive alt text or mark as decorative with role="presentation" or aria-hidden="true"'
                    })
                elif img.get('alt_text') and 'validate_alt_text' in globals():
                    # Validate quality of alt text if helper is available
                    validation = validate_alt_text(img['alt_text'])
                    if validation.get('is_filename', False):
                        issues.append({
                            'criterion': '1.1.1',
                            'criterion_name': 'Non-text Content',
                            'level': 'A',
                            'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                            'issue': f'Image alt text appears to be a filename: "{img["alt_text"]}"',
                            'recommendation': 'Replace with descriptive alt text that conveys the image\'s purpose'
                        })
                    elif validation.get('is_placeholder', False):
                        issues.append({
                            'criterion': '1.1.1',
                            'criterion_name': 'Non-text Content',
                            'level': 'A',
                            'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                            'issue': f'Image alt text appears to be a placeholder: "{img["alt_text"]}"',
                            'recommendation': 'Replace with descriptive alt text that conveys the image\'s purpose'
                        })
            
            elif element_type == 'svg':
                has_accessible_name = (
                    img.get('has_title', False) or 
                    img.get('has_desc', False) or 
                    bool(img.get('aria_label', '')) or 
                    bool(img.get('aria_labelledby', ''))
                )
                
                if not has_accessible_name:
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'SVG lacks accessible name or description',
                        'recommendation': 'Add title, desc elements, aria-label, or aria-labelledby attributes to the SVG'
                    })
            
            elif element_type == 'canvas':
                has_fallback = img.get('has_fallback', False)
                
                if not has_fallback:
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Canvas element lacks fallback content',
                        'recommendation': 'Add text content inside the canvas element for non-canvas supporting browsers'
                    })
        
        return issues

    def check_multimedia_alternatives(self) -> List[Dict[str, Any]]:
        """
        Check that all multimedia content has appropriate alternatives (SC 1.1.1 Non-text Content).
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check audio elements
        for audio in self.soup.find_all('audio'):
            has_transcript = False
            
            # Check for transcript link near the audio
            parent = audio.parent
            links_near_audio = parent.find_all('a', string=re.compile(r'transcript|text|script', re.IGNORECASE))
            if links_near_audio:
                has_transcript = True
            
            if not has_transcript:
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': str(audio)[:100] + ('...' if len(str(audio)) > 100 else ''),
                    'issue': 'Audio element without apparent transcript',
                    'recommendation': 'Provide a transcript for audio content'
                })
        
        # Check video elements
        for video in self.soup.find_all('video'):
            has_track = bool(video.find('track', attrs={'kind': 'captions'}))
            has_desc_track = bool(video.find('track', attrs={'kind': 'descriptions'}))
            
            if not has_track:
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': str(video)[:100] + ('...' if len(str(video)) > 100 else ''),
                    'issue': 'Video element without captions track',
                    'recommendation': 'Add a captions track element to the video'
                })
            
            # Note for audio descriptions (this is more a 1.2.x requirement but good to mention)
            if not has_desc_track:
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': str(video)[:100] + ('...' if len(str(video)) > 100 else ''),
                    'issue': 'Video element without audio descriptions track',
                    'recommendation': 'Consider adding audio descriptions for important visual content'
                })
        
        # Check for embedded media (object, embed)
        for embed in self.soup.find_all(['object', 'embed']):
            has_text_alternative = False
            
            # Check for text near the embed
            if embed.parent and len(embed.parent.get_text().strip()) > 50:
                has_text_alternative = True
            
            if not has_text_alternative:
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': str(embed)[:100] + ('...' if len(str(embed)) > 100 else ''),
                    'issue': f'{embed.name.capitalize()} element without apparent text alternative',
                    'recommendation': f'Provide a text alternative that describes the content of the {embed.name}'
                })
        
        return issues

    def check_iframe_alternatives(self) -> List[Dict[str, Any]]:
        """
        Check that all iframes have appropriate title attributes (SC 1.1.1 Non-text Content).
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Find all iframes using the element_finder helper if available
        if 'find_iframes' in globals():
            iframes = find_iframes(self.soup)
        else:
            # Fallback implementation if helper module isn't available
            iframes = []
            for iframe in self.soup.find_all('iframe'):
                iframes.append({
                    'element': iframe,
                    'title': iframe.get('title', None),
                    'has_title': iframe.has_attr('title') and bool(iframe['title'].strip()),
                    'src': iframe.get('src', None),
                    'aria_label': iframe.get('aria-label', None),
                    'aria_labelledby': iframe.get('aria-labelledby', None),
                    'is_hidden': iframe.get('aria-hidden') == 'true',
                    'is_presentation': iframe.get('role') == 'presentation' or iframe.get('role') == 'none'
                })
        
        # Check each iframe for proper title
        for iframe in iframes:
            element = iframe['element']
            
            # Skip hidden/decorative iframes
            if iframe.get('is_hidden', False) or iframe.get('is_presentation', False):
                continue
            
            if not iframe.get('has_title', False) and not iframe.get('aria_label', None) and not iframe.get('aria_labelledby', None):
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Iframe missing title attribute and accessible name',
                    'recommendation': 'Add a descriptive title attribute to the iframe'
                })
            elif iframe.get('title') and 'validate_iframe_title' in globals():
                # Validate quality of title if helper is available
                validation = validate_iframe_title(iframe['title'])
                if not validation.get('is_descriptive', True):
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Iframe has non-descriptive title: "{iframe["title"]}"',
                        'recommendation': 'Use a more descriptive title that explains the iframe\'s purpose'
                    })
        
        return issues

    def check_captcha_alternatives(self) -> List[Dict[str, Any]]:
        """
        Check that CAPTCHA implementations have appropriate alternatives (SC 1.1.1 Non-text Content).
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Look for common CAPTCHA implementations
        captcha_indicators = [
            # Text indicators
            self.soup.find_all(string=re.compile(r'captcha', re.IGNORECASE)),
            # Image alt text
            self.soup.find_all('img', alt=re.compile(r'captcha', re.IGNORECASE)),
            # Common CAPTCHA services
            self.soup.find_all('div', {'class': re.compile(r'recaptcha|captcha', re.IGNORECASE)}),
            self.soup.find_all('iframe', {'src': re.compile(r'recaptcha|captcha', re.IGNORECASE)})
        ]
        
        # Check for any CAPTCHA indicators
        has_captcha = any(len(indicators) > 0 for indicators in captcha_indicators)
        
        if has_captcha:
            # Check for alternative methods
            has_alternatives = False
            
            # Look for links to alternative verification methods
            alternative_links = self.soup.find_all('a', string=re.compile(r'alternative|audio|different', re.IGNORECASE))
            if alternative_links:
                has_alternatives = True
            
            # Look for audio option (common alternative)
            audio_options = self.soup.find_all(['a', 'button', 'img'], 
                                               attrs={'alt': re.compile(r'audio', re.IGNORECASE)} or 
                                                     {'aria-label': re.compile(r'audio', re.IGNORECASE)} or
                                                     {'title': re.compile(r'audio', re.IGNORECASE)})
            if audio_options:
                has_alternatives = True
            
            if not has_alternatives:
                issues.append({
                    'criterion': '1.1.1',
                    'criterion_name': 'Non-text Content',
                    'level': 'A',
                    'element_info': 'CAPTCHA implementation',
                    'issue': 'CAPTCHA found without apparent alternative methods',
                    'recommendation': 'Provide alternative CAPTCHA methods (like audio CAPTCHA) and ensure they are accessible'
                })
        
        return issues

    def check_ascii_art_alternatives(self) -> List[Dict[str, Any]]:
        """
        Check for ASCII art with appropriate alternatives (SC 1.1.1 Non-text Content).
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Look for potential ASCII art by finding pre or code elements with patterns of symbols
        for element in self.soup.find_all(['pre', 'code']):
            text = element.get_text()
            # Simple heuristic for ASCII art: multiple lines with special characters
            lines = text.split("\n")
            if len(lines) > 3:
                special_char_count = sum(1 for line in lines for char in line if char in r'\/|_-+=*()[]{}#@')
                total_chars = sum(len(line) for line in lines)
                
                # If high density of special characters, it might be ASCII art
                if special_char_count > 0 and (special_char_count / total_chars) > 0.15:
                    # Check for accessible alternatives
                    has_aria_label = element.get('aria-label', '')
                    has_description = (
                        element.find_previous_sibling(['p', 'div', 'span']) or 
                        element.find_next_sibling(['p', 'div', 'span'])
                    )
                    
                    if not has_aria_label and not has_description:
                        issues.append({
                            'criterion': '1.1.1',
                            'criterion_name': 'Non-text Content',
                            'level': 'A',
                            'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                            'issue': 'Potential ASCII art without text alternative',
                            'recommendation': 'Add a text description or aria-label to explain what the ASCII art represents'
                        })
        
        return issues

    def check_text_in_images(self) -> List[Dict[str, Any]]:
        """
        Check for images that may contain text without adequate alternatives (SC 1.1.1 Non-text Content).
        
        Note: This is a heuristic check since we can't analyze image content directly.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Indicators in file names or alt text that suggest text in images
        text_in_image_patterns = [
            re.compile(r'text|letter|word|quote|saying|phrase', re.IGNORECASE),
            re.compile(r'heading|title|header|banner', re.IGNORECASE),
            re.compile(r'button|menu|nav', re.IGNORECASE),
            re.compile(r'infographic|chart|graph|diagram', re.IGNORECASE)
        ]
        
        # Find images that might contain text based on filename or alt text
        for img in self.soup.find_all('img'):
            src = img.get('src', '').split('/')[-1]  # Get filename portion
            alt = img.get('alt', '')
            
            # Skip if image is decorative
            if alt == '' and (img.get('role') == 'presentation' or img.get('aria-hidden') == 'true'):
                continue
            
            # Check if filename or alt text suggests text in image
            matches_pattern = any(pattern.search(src) or pattern.search(alt) for pattern in text_in_image_patterns)
            
            if matches_pattern:
                # Check if alt text is likely adequate
                if len(alt) < 10 and matches_pattern:
                    issues.append({
                        'criterion': '1.1.1',
                        'criterion_name': 'Non-text Content',
                        'level': 'A',
                        'element_info': str(img)[:100] + ('...' if len(str(img)) > 100 else ''),
                        'issue': 'Image may contain text with insufficient alt text',
                        'recommendation': 'Ensure alt text includes all text contained in the image, or consider using actual text instead of an image'
                    })
        
        return issues

    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all text alternatives accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each aspect of the criterion
        """
        try:
            if not self.soup:
                logger.error("No HTML content available for analysis")
                return {'1.1.1_Non_Text_Content': []}
                
            results = {
                '1.1.1_Non_Text_Content': self.check_non_text_content()
            }
            
            # Ensure all values are lists
            for key, value in results.items():
                if not isinstance(value, list):
                    logger.error(f"Invalid result format for {key}: {type(value)}")
                    results[key] = []
                    
            return results
            
        except Exception as e:
            logger.error(f"Error in run_all_checks: {str(e)}")
            return {'1.1.1_Non_Text_Content': []}
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG text alternatives accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        try:
            results = self.run_all_checks()
            compliance = {}
            
            # Ensure results is a dictionary
            if not isinstance(results, dict):
                logger.error("run_all_checks() did not return a dictionary")
                return {'error': 'Invalid results format', 'overall_pass': False}
            
            # 1.1.1 is only Level A, so we always check it for any level
            for criterion, issues in results.items():
                if not isinstance(issues, list):
                    logger.error(f"Invalid issues format for criterion {criterion}")
                    continue
                    
                if criterion == '1.1.1_Non_Text_Content' or (level in ['AA', 'AAA'] and '1.1.1' in criterion):
                    compliance[criterion] = len(issues) == 0
            
            # Add overall pass/fail status
            compliance['overall_pass'] = all(compliance.values())
            
            return compliance
            
        except Exception as e:
            logger.error(f"Error in check_compliance_level: {str(e)}")
            return {'error': str(e), 'overall_pass': False}
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all text alternatives accessibility issues.
        
        Args:
            include_html: Whether to include HTML formatting in the report
            
        Returns:
            Formatted report as string
        """
        results = self.run_all_checks()
        
        # Count issues by level
        issue_count = {'A': 0, 'AA': 0, 'AAA': 0}
        for criterion, issues in results.items():
            for issue in issues:
                issue_count[issue['level']] += 1
        
        # Build report
        if include_html:
            report = f"<h1>Text Alternatives Accessibility Report</h1>\n"
            report += f"<p>URL: {self.url}</p>\n"
            report += f"<p>Issues found: {sum(issue_count.values())} "
            report += f"(Level A: {issue_count['A']}, Level AA: {issue_count['AA']}, Level AAA: {issue_count['AAA']})</p>\n"
            
            for criterion, issues in results.items():
                if issues:
                    criterion_name = criterion.replace('_', ' ')
                    report += f"<h2>{criterion_name}</h2>\n"
                    report += "<ul>\n"
                    for issue in issues:
                        report += f"<li><strong>{issue['issue']}</strong><br>\n"
                        report += f"Element: <code>{issue['element_info']}</code><br>\n"
                        report += f"Recommendation: {issue['recommendation']}</li>\n"
                    report += "</ul>\n"
        else:
            report = "Text Alternatives Accessibility Report\n"
            report += "====================================\n\n"
            report += f"URL: {self.url}\n"
            report += f"Issues found: {sum(issue_count.values())} "
            report += f"(Level A: {issue_count['A']}, Level AA: {issue_count['AA']}, Level AAA: {issue_count['AAA']})\n\n"
            
            for criterion, issues in results.items():
                if issues:
                    criterion_name = criterion.replace('_', ' ')
                    report += f"{criterion_name}\n"
                    report += "-" * len(criterion_name) + "\n"
                    for issue in issues:
                        report += f"Issue: {issue['issue']}\n"
                        report += f"Element: {issue['element_info']}\n"
                        report += f"Recommendation: {issue['recommendation']}\n\n"
        
        return report
    
    def generate_compliance_report(self, level: str) -> str:
        """
        Generate a report of compliance with WCAG text alternatives accessibility.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Text Alternatives Accessibility Compliance Report (Level {level})\n"
        report += "=" * len(report) + "\n\n"
        report += f"URL: {self.url}\n"
        report += f"Overall compliance: {'PASS' if compliance['overall_pass'] else 'FAIL'}\n\n"
        
        # Summary section
        report += "Summary of Results:\n"
        report += "-----------------\n"
        for criterion, passes in compliance.items():
            if criterion != 'overall_pass':
                status = "PASS" if passes else "FAIL"
                criterion_name = criterion.replace('_', ' ')
                report += f"{criterion_name}: {status}\n"
        
        # Detailed issues section
        report += "\nDetailed Issues:\n"
        report += "---------------\n"
        
        # Define WCAG references
        wcag_ref = "https://www.w3.org/WAI/WCAG21/Understanding/non-text-content.html"
        
        has_issues = False
        for criterion, issues in results.items():
            if issues:
                has_issues = True
                criterion_name = criterion.replace('_', ' ')
                
                report += f"\n{criterion_name} - WCAG Reference: {wcag_ref}\n"
                report += "-" * (len(criterion_name) + 20) + "\n"
                
                for idx, issue in enumerate(issues, 1):
                    report += f"{idx}. Issue: {issue['issue']}\n"
                    report += f"   Element: {issue['element_info']}\n"
                    report += f"   Recommendation: {issue['recommendation']}\n"
                    report += f"   Level: {issue['level']}\n\n"
        
        if not has_issues:
            report += "\nNo issues found for the criteria at this level.\n"
            
        return report

# Update the main block
if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze text alternatives accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    parser.add_argument('--api-key', help='API key for external services')
    parser.add_argument('--criterion', choices=['1.1.1'], 
                       help='Check a specific criterion')
    
    args = parser.parse_args()
    
    try:
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
            
        # Run specific criterion check if requested
        if args.criterion:
            criterion_methods = {
                '1.1.1': check_non_text_content
            }
            
            if args.criterion in criterion_methods:
                issues = criterion_methods[args.criterion](source=source, api_key=args.api_key)
                report = f"WCAG 2.1 {args.criterion} Check Results\n"
                report += "=" * len(report) + "\n\n"
                
                if issues:
                    for idx, issue in enumerate(issues, 1):
                        report += f"{idx}. Issue: {issue['issue']}\n"
                        report += f"   Element: {issue['element_info']}\n"
                        report += f"   Recommendation: {issue['recommendation']}\n\n"
                else:
                    report += "No issues found.\n"
            else:
                report = f"Unknown criterion: {args.criterion}"
        elif args.level:
            report = generate_text_alternatives_compliance_report(source=source, api_key=args.api_key, level=args.level)
        else:
            report = generate_text_alternatives_report(source=source, api_key=args.api_key, include_html=args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)