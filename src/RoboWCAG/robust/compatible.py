#!/usr/bin/env python3
"""
compatible.py - Module for analyzing compatibility requirements in WCAG 2.1

This module provides functionality to evaluate web content against the compatibility
success criteria defined in WCAG 2.1 Guideline 4.1, including:
- 4.1.1: Parsing (Level A)
- 4.1.2: Name, Role, Value (Level A)
- 4.1.3: Status Messages (Level AA)

It also provides Robot Framework keywords to test compliance at A and AA levels.
"""

import re
import logging
import sys
import os
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from robot.api.deco import keyword, not_keyword
from RoboWCAG.utils.html_extractor import extract_and_parse, get_current_page_html
from html.parser import HTMLParser

# Add parent directory to sys.path to import utility modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from RoboWCAG.utils.element_finder import (
        find_interactive_elements, find_form_controls, 
        find_elements_with_attribute
    )
    from RoboWCAG.utils.attribute_validator import (
        validate_aria_attributes, validate_id_attribute,
        validate_role_attribute
    )
    from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    
    # Set up WCAG logger
    logger = get_wcag_logger("compatible", console_output=True)
except ImportError:
    # Fallback to basic logging if utils modules are not found
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

class DuplicateAttributeParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.duplicate_attrs = []
        self.current_tag = None
        self.current_attrs = set()
    
    def handle_starttag(self, tag, attrs):
        self.current_tag = tag
        self.current_attrs = set()
        for name, value in attrs:
            if name in self.current_attrs:
                self.duplicate_attrs.append((tag, name, value))
            self.current_attrs.add(name)

@keyword("Check4_1_1_Parsing")
def check_parsing(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 4.1.1 Parsing (Level A)
    In content implemented using markup languages, elements have complete start and end tags,
    elements are nested according to their specifications, elements do not contain duplicate 
    attributes, and any IDs are unique, except where the specifications allow these features.
    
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
    
    checker = CompatibilityChecker(html_content, url)
    issues = checker.check_parsing()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Parsing Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check4_1_2_NameRoleValue")
def check_name_role_value(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 4.1.2 Name, Role, Value (Level A)
    For all user interface components, the name and role can be programmatically determined;
    states, properties, and values can be programmatically set; and notification of changes
    to these items is available to user agents, including assistive technologies.
    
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
    
    checker = CompatibilityChecker(html_content, url)
    issues = checker.check_name_role_value()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Name, Role, Value Issues Found")
        print("=====================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check4_1_3_StatusMessages")
def check_status_messages(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 4.1.3 Status Messages (Level AA)
    In content implemented using markup languages, status messages can be programmatically
    determined through role or properties such that they can be presented to the user
    by assistive technologies without receiving focus.
    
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
    
    checker = CompatibilityChecker(html_content, url)
    issues = checker.check_status_messages()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Status Messages Issues Found")
        print("====================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("VerifyGuideline4_1_ComplianceA")
def check_compatibility_level_a(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A compatibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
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
    
    checker = CompatibilityChecker(html_content, url)
    return checker.check_compliance_level('A')

@keyword("VerifyGuideline4_1_ComplianceAA")
def check_compatibility_level_aa(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA compatibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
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
    
    checker = CompatibilityChecker(html_content, url)
    return checker.check_compliance_level('AA')

@keyword("Generate4_1_ComplianceReport")
def generate_compatibility_compliance_report(source=None, html_content: str = "", url: str = "", level: str = "A") -> str:
    """
    Generate a compliance report for WCAG 2.1 compatibility at the specified level.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        level: Compliance level to check ('A' or 'AA')
        
    Returns:
        Formatted compliance report as string with:
        - Overall compliance status
        - Summary of results by criterion
        - Detailed issues with WCAG references
        - Recommendations for fixes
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
    
    checker = CompatibilityChecker(html_content, url)
    return checker.generate_compliance_report(level)


class CompatibilityChecker:
    """Analyzes web content for compliance with WCAG 2.1 compatibility requirements."""
    
    def __init__(self, html_content: str = "", url: str = ""):
        """
        Initialize the CompatibilityChecker.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (for reference)
        """
        self.html_content = html_content
        self.url = url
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
    
    # WCAG Success Criteria Check Methods
    
    def check_parsing(self) -> List[Dict[str, Any]]:
        """
        Check SC 4.1.1 Parsing (Level A)
        In content implemented using markup languages, elements have complete start and end tags,
        elements are nested according to their specifications, elements do not contain duplicate 
        attributes, and any IDs are unique, except where the specifications allow these features.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for duplicate IDs
        ids = {}
        for element in self.soup.find_all(attrs={"id": True}):
            element_id = element.get("id", "").strip()
            if not element_id:
                continue
                
            if element_id in ids:
                ids[element_id].append(element)
            else:
                ids[element_id] = [element]
        
        for element_id, elements in ids.items():
            if len(elements) > 1:
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': f'ID: {element_id} used {len(elements)} times',
                    'issue': f'Duplicate ID found: "{element_id}"',
                    'recommendation': 'Ensure each ID is unique within the document'
                })
        
        # Check for elements with duplicate attributes using HTMLParser
        parser = DuplicateAttributeParser()
        parser.feed(self.html_content)
        
        for tag, attr_name, attr_value in parser.duplicate_attrs:
            # Find the element in BeautifulSoup that matches this tag and attribute
            element = self.soup.find(tag, attrs={attr_name: attr_value})
            if element:
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Element has duplicate attributes: {attr_name}',
                    'recommendation': 'Remove duplicate attributes from elements'
                })
        
        # Check for malformed markup (unclosed tags)
        # This is tricky because BeautifulSoup often fixes these issues
        # Here we look for potential signs of unclosed tags
        
        # Check for suspicious nesting that might indicate unclosed tags
        for element in self.soup.find_all(['a', 'button', 'li', 'dt', 'dd']):
            # Check if an interactive element contains another interactive element
            if element.name in ['a', 'button'] and element.find(['a', 'button']):
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Suspicious nesting: {element.name} contains another interactive element',
                    'recommendation': 'Verify HTML structure; interactive elements should not be nested'
                })
            
            # Check if a list item contains another list without a parent list
            if element.name == 'li' and (element.find('li') and not element.find(['ul', 'ol'])):
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'List item (li) contains another list item without a parent list',
                    'recommendation': 'Verify list structure; nested lists should have proper parent elements'
                })
                
            # Check definition lists
            if element.name in ['dt', 'dd'] and element.find(['dt', 'dd']) and not element.find('dl'):
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Definition list element ({element.name}) contains another definition list element improperly',
                    'recommendation': 'Verify definition list structure'
                })
        
        # Check for invalid nesting of form elements
        for form in self.soup.find_all('form'):
            if form.find('form'):
                issues.append({
                    'criterion': '4.1.1',
                    'criterion_name': 'Parsing',
                    'level': 'A',
                    'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                    'issue': 'Form contains another form (invalid nesting)',
                    'recommendation': 'Forms should not be nested within other forms'
                })
        
        return issues
        
    def check_name_role_value(self) -> List[Dict[str, Any]]:
        """
        Check SC 4.1.2 Name, Role, Value (Level A)
        For all user interface components, the name and role can be programmatically determined;
        states, properties, and values can be programmatically set; and notification of changes
        to these items is available to user agents, including assistive technologies.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Get interactive elements
        interactive_elements = []
        if 'find_interactive_elements' in globals():
            interactive_elements = find_interactive_elements(self.soup)
        else:
            # Fallback if utility function is not available
            interactive_elements = self.soup.select(
                'a[href], button, input:not([type="hidden"]), select, textarea, '
                '[role="button"], [role="link"], [role="checkbox"], [role="radio"], '
                '[role="textbox"], [role="combobox"], [tabindex]:not([tabindex="-1"])'
            )
        
        # Check if interactive elements have accessible names
        for element in interactive_elements:
            # Skip hidden elements
            if (element.has_attr('hidden') or 
                (element.has_attr('aria-hidden') and element['aria-hidden'] == 'true') or
                (element.has_attr('style') and 'display: none' in element['style'])):
                continue
                
            has_accessible_name = False
            
            # Check if it's an input element with type that doesn't need a label
            if element.name == 'input' and element.get('type', '').lower() in ['submit', 'reset', 'button', 'image']:
                has_accessible_name = True
            else:
                # Check for text content
                text_content = element.get_text().strip()
                if text_content:
                    has_accessible_name = True
                
                # Check for aria-label
                elif element.has_attr('aria-label') and element['aria-label'].strip():
                    has_accessible_name = True
                
                # Check for aria-labelledby
                elif element.has_attr('aria-labelledby') and element['aria-labelledby'].strip():
                    has_accessible_name = True
                
                # Check for title attribute
                elif element.has_attr('title') and element['title'].strip():
                    has_accessible_name = True
                
                # Check for alt text on images inside the element
                elif element.find('img') and element.find('img').has_attr('alt') and element.find('img')['alt'].strip():
                    has_accessible_name = True
                
                # Check for label element (for form controls)
                elif element.has_attr('id') and self.soup.find('label', attrs={'for': element['id']}):
                    has_accessible_name = True
            
            if not has_accessible_name:
                issues.append({
                    'criterion': '4.1.2',
                    'criterion_name': 'Name, Role, Value',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Interactive element has no accessible name',
                    'recommendation': 'Add text content, aria-label, aria-labelledby, or proper labeling for the interactive element'
                })
        
        # Check for elements with ARIA roles
        elements_with_roles = self.soup.select('[role]')
        for element in elements_with_roles:
            role = element.get('role', '').lower()
            
            # Skip presentation/none roles
            if role in ['presentation', 'none']:
                continue
                
            # Check for appropriate role usage
            is_valid_role = self._is_valid_aria_role(role)
            if not is_valid_role:
                issues.append({
                    'criterion': '4.1.2',
                    'criterion_name': 'Name, Role, Value',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Invalid ARIA role: "{role}"',
                    'recommendation': 'Use a valid ARIA role or remove the role attribute'
                })
                continue
            
            # Check if role requires specific states/properties
            required_attrs = self._get_required_aria_attributes(role)
            for attr in required_attrs:
                if not element.has_attr(attr) or not element[attr].strip():
                    issues.append({
                        'criterion': '4.1.2',
                        'criterion_name': 'Name, Role, Value',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Element with role="{role}" is missing required attribute: {attr}',
                        'recommendation': f'Add the {attr} attribute to the element with role="{role}"'
                    })
            
            # Check for incompatible roles
            if element.name in ['input', 'button', 'select', 'textarea']:
                incompatible_roles = self._get_incompatible_roles(element.name, element)
                if role in incompatible_roles:
                    issues.append({
                        'criterion': '4.1.2',
                        'criterion_name': 'Name, Role, Value',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Incompatible role="{role}" used on <{element.name}> element',
                        'recommendation': f'Remove incompatible role or use appropriate HTML element'
                    })
        
        # Check for invalid ARIA attributes
        elements_with_aria_attrs = self.soup.find_all(lambda tag: any(attr.startswith('aria-') for attr in tag.attrs))
        for element in elements_with_aria_attrs:
            aria_attrs = [attr for attr in element.attrs if attr.startswith('aria-')]
            
            for attr in aria_attrs:
                # Check for valid aria attribute names
                if not self._is_valid_aria_attribute(attr):
                    issues.append({
                        'criterion': '4.1.2',
                        'criterion_name': 'Name, Role, Value',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Invalid ARIA attribute: "{attr}"',
                        'recommendation': 'Use valid ARIA attributes or remove invalid ones'
                    })
                    continue
                
                # Check if boolean attributes have valid values
                if attr in ['aria-hidden', 'aria-disabled', 'aria-checked', 'aria-selected', 'aria-expanded', 'aria-pressed']:
                    if element[attr].lower() not in ['true', 'false']:
                        issues.append({
                            'criterion': '4.1.2',
                            'criterion_name': 'Name, Role, Value',
                            'level': 'A',
                            'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                            'issue': f'Invalid value for {attr}: "{element[attr]}". Should be "true" or "false"',
                            'recommendation': f'Use "true" or "false" as values for {attr}'
                        })
        
        return issues
        
    def check_status_messages(self) -> List[Dict[str, Any]]:
        """
        Check SC 4.1.3 Status Messages (Level AA)
        In content implemented using markup languages, status messages can be programmatically
        determined through role or properties such that they can be presented to the user
        by assistive technologies without receiving focus.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Look for potential status message elements
        potential_status_messages = []
        
        # Check elements with common status message class names
        status_classes = ['status', 'message', 'alert', 'notification', 'toast', 'error', 'success', 'warning', 'info']
        for class_name in status_classes:
            elements = self.soup.select(f'.{class_name}')
            potential_status_messages.extend(elements)
        
        # Check elements with common ID patterns for status messages
        status_ids = ['status', 'message', 'alert', 'notification', 'toast', 'error', 'success', 'warning', 'info']
        for id_name in status_ids:
            elements = self.soup.select(f'#{id_name}, [id*="{id_name}"]')
            potential_status_messages.extend(elements)

        # Check elements with role="status" or aria-live
        elements_with_role = self.soup.find_all(attrs={'role': 'status'})
        elements_with_live = self.soup.find_all(attrs={'aria-live': True})
        potential_status_messages.extend(elements_with_role)
        potential_status_messages.extend(elements_with_live)
        
        # Check all div elements for potential status messages based on content
        all_divs = self.soup.find_all('div')
        for div in all_divs:
            # Skip if div is already in potential_status_messages
            if div in potential_status_messages:
                continue
                
            # Check text content for status message patterns
            text_content = div.get_text().strip()
            if text_content:
                status_patterns = [
                    r'success', r'error', r'fail', r'invalid', r'valid',
                    r'saved', r'complete', r'done', r'finished',
                    r'processing', r'loading', r'sending', r'updating',
                    r'warning', r'alert', r'notification', r'message',
                    r'operation completed', r'error occurred'
                ]
                
                for pattern in status_patterns:
                    if re.search(pattern, text_content, re.IGNORECASE):
                        potential_status_messages.append(div)
                        break
        
        # Remove duplicates while preserving order
        seen = set()
        potential_status_messages = [x for x in potential_status_messages if not (x in seen or seen.add(x))]
        
        # Check for proper ARIA roles and attributes on potential status messages
        status_roles = ['status', 'alert', 'alertdialog', 'log', 'marquee', 'progressbar', 'timer']
        
        for element in potential_status_messages:
            has_role = element.has_attr('role') and element['role'] in status_roles
            has_live = element.has_attr('aria-live')
            
            # Skip if element has both required attributes
            if has_role and has_live:
                continue
            
            # Check if this is likely a status message
            is_likely_status = False
            
            # If it has either role or aria-live, it's definitely a status message
            if has_role or has_live:
                is_likely_status = True
            else:
                # Check for common status message patterns in the text
                element_text = element.get_text().strip()
                status_patterns = [
                    r'success', r'error', r'fail', r'invalid', r'valid',
                    r'saved', r'complete', r'done', r'finished',
                    r'processing', r'loading', r'sending', r'updating',
                    r'warning', r'alert', r'notification', r'message',
                    r'operation completed', r'error occurred'
                ]
                
                for pattern in status_patterns:
                    if re.search(pattern, element_text, re.IGNORECASE):
                        is_likely_status = True
                        break
            
            if is_likely_status:
                if not has_role and not has_live:
                    issues.append({
                        'criterion': '4.1.3',
                        'criterion_name': 'Status Messages',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Status message without appropriate ARIA role and live region',
                        'recommendation': 'Add both role="status" and aria-live attributes to ensure the status message is announced by assistive technologies'
                    })
                elif not has_role:
                    issues.append({
                        'criterion': '4.1.3',
                        'criterion_name': 'Status Messages',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Status message with aria-live but missing appropriate role',
                        'recommendation': 'Add role="status" or another appropriate role to the element'
                    })
                elif not has_live:
                    issues.append({
                        'criterion': '4.1.3',
                        'criterion_name': 'Status Messages',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Status message with role but missing aria-live',
                        'recommendation': 'Add aria-live attribute to ensure the status message is announced'
                    })
        
        # JavaScript event message check
        scripts = self.soup.find_all('script')
        for script in scripts:
            # Skip external scripts
            if not script.string:
                continue
                
            # Check for JavaScript functions that might create status messages
            alert_patterns = [
                r'\.innerHTML\s*=',
                r'\.textContent\s*=',
                r'\.innerText\s*=',
                r'\.append',
                r'\.prepend',
                r'\.insertAdjacentHTML',
                r'\.showMessage',
                r'\.showAlert',
                r'\.showNotification',
                r'\.toast',
                r'\.alert',
                r'\.notify'
            ]
            
            for pattern in alert_patterns:
                if re.search(pattern, script.string, re.IGNORECASE):
                    issues.append({
                        'criterion': '4.1.3',
                        'criterion_name': 'Status Messages',
                        'level': 'AA',
                        'element_info': 'JavaScript code potentially generating dynamic messages',
                        'issue': 'JavaScript may be creating dynamic status messages without appropriate ARIA attributes',
                        'recommendation': 'When dynamically creating status messages, ensure they have appropriate role="status" and aria-live attributes'
                    })
                    break
        
        return issues
    
    # Helper methods for ARIA validation
    
    def _is_valid_aria_role(self, role: str) -> bool:
        """
        Check if an ARIA role is valid.
        
        Args:
            role: ARIA role to check
            
        Returns:
            True if the role is valid, False otherwise
        """
        valid_roles = [
            # Landmark roles
            'banner', 'complementary', 'contentinfo', 'form', 'main',
            'navigation', 'region', 'search', 'application',
            
            # Widget roles
            'alert', 'alertdialog', 'button', 'checkbox', 'dialog',
            'gridcell', 'link', 'log', 'marquee', 'menubar', 'menuitem',
            'menuitemcheckbox', 'menuitemradio', 'option', 'progressbar',
            'radio', 'radiogroup', 'scrollbar', 'slider', 'spinbutton',
            'status', 'switch', 'tab', 'tablist', 'tabpanel', 'textbox', 'timer',
            'tooltip', 'tree', 'treegrid', 'treeitem', 'combobox',
            
            # Document structure roles
            'article', 'columnheader', 'definition', 'directory', 'document',
            'group', 'heading', 'img', 'list', 'listitem', 'math', 'note',
            'presentation', 'none', 'row', 'rowgroup', 'rowheader', 'separator', 'toolbar',
            
            # Live region roles
            'marquee', 'status', 'timer', 'alert', 'log', 'progressbar'
        ]
        
        return role in valid_roles
    
    def _is_valid_aria_attribute(self, attribute: str) -> bool:
        """
        Check if an ARIA attribute is valid.
        
        Args:
            attribute: ARIA attribute to check
            
        Returns:
            True if the attribute is valid, False otherwise
        """
        valid_attributes = [
            'aria-activedescendant', 'aria-atomic', 'aria-autocomplete', 'aria-busy',
            'aria-checked', 'aria-colcount', 'aria-colindex', 'aria-colspan',
            'aria-controls', 'aria-current', 'aria-describedby', 'aria-details',
            'aria-disabled', 'aria-dropeffect', 'aria-errormessage', 'aria-expanded',
            'aria-flowto', 'aria-grabbed', 'aria-haspopup', 'aria-hidden',
            'aria-invalid', 'aria-keyshortcuts', 'aria-label', 'aria-labelledby',
            'aria-level', 'aria-live', 'aria-modal', 'aria-multiline',
            'aria-multiselectable', 'aria-orientation', 'aria-owns', 'aria-placeholder',
            'aria-posinset', 'aria-pressed', 'aria-readonly', 'aria-relevant',
            'aria-required', 'aria-roledescription', 'aria-rowcount', 'aria-rowindex',
            'aria-rowspan', 'aria-selected', 'aria-setsize', 'aria-sort',
            'aria-valuemax', 'aria-valuemin', 'aria-valuenow', 'aria-valuetext'
        ]
        
        return attribute in valid_attributes
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all compatibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '4.1.1_Parsing': self.check_parsing(),
            '4.1.2_Name_Role_Value': self.check_name_role_value(),
            '4.1.3_Status_Messages': self.check_status_messages()
        }
        
        # Print formatted results if there are any issues
        has_issues = any(len(issues) > 0 for issues in results.values())
        if has_issues:
            print("\nWCAG 2.1 Compatibility Issues Found")
            print("===================================\n")
            
            # Define WCAG references for each criterion
            wcag_refs = {
                '4.1.1_Parsing': "https://www.w3.org/WAI/WCAG21/Understanding/parsing.html",
                '4.1.2_Name_Role_Value': "https://www.w3.org/WAI/WCAG21/Understanding/name-role-value.html",
                '4.1.3_Status_Messages': "https://www.w3.org/WAI/WCAG21/Understanding/status-messages.html"
            }
            
            for criterion, issues in results.items():
                if issues:
                    criterion_name = criterion.replace('_', ' ')
                    wcag_link = wcag_refs.get(criterion, "#")
                    
                    print(f"\n{criterion_name} - WCAG Reference: {wcag_link}")
                    print("-" * (len(criterion_name) + 20))
                    
                    for idx, issue in enumerate(issues, 1):
                        print(f"{idx}. Issue: {issue['issue']}")
                        print(f"   Element: {issue['element_info']}")
                        print(f"   Recommendation: {issue['recommendation']}")
                        print(f"   Level: {issue['level']}\n")
            
            print("\nTotal Issues Found:")
            print("-------------------")
            for criterion, issues in results.items():
                if issues:
                    criterion_name = criterion.replace('_', ' ')
                    print(f"{criterion_name}: {len(issues)} issues")
        
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG compatibility at the specified level.
        
        Args:
            level: Compliance level to check ('A' or 'AA')
            
        Returns:
            Dictionary with test results for each criterion and overall pass/fail status
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['4.1.1_Parsing', '4.1.2_Name_Role_Value'],
            'AA': ['4.1.1_Parsing', '4.1.2_Name_Role_Value', '4.1.3_Status_Messages']
        }
        
        # Check compliance for each criterion at the specified level
        for criterion in level_criteria.get(level, []):
            compliance[criterion] = len(results[criterion]) == 0
            
        # Add overall pass/fail status
        compliance['overall_pass'] = all(compliance.values())
        
        return compliance
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all compatibility issues.
        
        Args:
            include_html: Whether to include HTML formatting in the report
            
        Returns:
            Formatted report as string
        """
        results = self.run_all_checks()
        
        # Count issues by level
        issue_count = {'A': 0, 'AA': 0}
        for criterion, issues in results.items():
            for issue in issues:
                issue_count[issue['level']] += 1
        
        # Build report
        if include_html:
            report = f"<h1>Compatibility Accessibility Report</h1>\n"
            report += f"<p>URL: {self.url}</p>\n"
            report += f"<p>Issues found: {sum(issue_count.values())} "
            report += f"(Level A: {issue_count['A']}, Level AA: {issue_count['AA']})</p>\n"
            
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
            report = "Compatibility Accessibility Report\n"
            report += "=================================\n\n"
            report += f"URL: {self.url}\n"
            report += f"Issues found: {sum(issue_count.values())} "
            report += f"(Level A: {issue_count['A']}, Level AA: {issue_count['AA']})\n\n"
            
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
        Generate a report of compliance with WCAG compatibility at the specified level.
        
        Args:
            level: Compliance level to check ('A' or 'AA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Compatibility Level {level} Compliance Report\n"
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
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '4.1.1_Parsing': "https://www.w3.org/WAI/WCAG21/Understanding/parsing.html",
            '4.1.2_Name_Role_Value': "https://www.w3.org/WAI/WCAG21/Understanding/name-role-value.html",
            '4.1.3_Status_Messages': "https://www.w3.org/WAI/WCAG21/Understanding/status-messages.html"
        }
        
        # Define which levels are included based on the selected level
        included_levels = {
            'A': ['A'],
            'AA': ['A', 'AA']
        }.get(level, [])
        
        has_issues = False
        for criterion, issues in results.items():
            # Skip criteria not relevant to the requested level
            if level == 'A' and criterion == '4.1.3_Status_Messages':
                continue
            
            # Filter issues to only include those at the appropriate level or below
            filtered_issues = [
                issue for issue in issues 
                if issue['level'] in included_levels
            ]
            
            if filtered_issues:
                has_issues = True
                criterion_name = criterion.replace('_', ' ')
                wcag_link = wcag_refs.get(criterion, "#")
                
                report += f"\n{criterion_name} - WCAG Reference: {wcag_link}\n"
                report += "-" * (len(criterion_name) + 20) + "\n"
                
                for idx, issue in enumerate(filtered_issues, 1):
                    report += f"{idx}. Issue: {issue['issue']}\n"
                    report += f"   Element: {issue['element_info']}\n"
                    report += f"   Recommendation: {issue['recommendation']}\n"
                    report += f"   Level: {issue['level']}\n\n"
        
        if not has_issues:
            report += "\nNo issues found for the criteria at this level.\n"
            
        return report    
    def _get_incompatible_roles(self, element_name: str, element=None) -> List[str]:
        """
        Get the list of ARIA roles that are incompatible with a specific HTML element.
        
        Args:
            element_name: HTML element name
            element: Optional element object for context (e.g., for input types)
            
        Returns:
            List of incompatible ARIA roles
        """
        incompatible_roles = {
            'button': ['textbox', 'combobox', 'checkbox', 'radio', 'link', 'progressbar', 'slider', 'spinbutton'],
            'input': [],  # Depends on input type, handled separately
            'select': ['button', 'link', 'textbox', 'progressbar', 'slider', 'spinbutton'],
            'textarea': ['button', 'link', 'checkbox', 'radio', 'progressbar', 'slider', 'spinbutton'],
            'a': ['button', 'checkbox', 'radio', 'textbox', 'combobox', 'progressbar', 'slider', 'spinbutton']
        }
        
        # Special case for input element based on type
        if element_name == 'input' and element is not None:
            input_type = element.get('type', 'text').lower()
            if input_type in ['text', 'email', 'password', 'tel', 'url', 'search']:
                return ['button', 'link', 'checkbox', 'radio', 'progressbar', 'slider', 'spinbutton']
            elif input_type in ['checkbox']:
                return ['button', 'link', 'textbox', 'combobox', 'radio', 'progressbar', 'slider', 'spinbutton']
            elif input_type in ['radio']:
                return ['button', 'link', 'textbox', 'combobox', 'checkbox', 'progressbar', 'slider', 'spinbutton']
            elif input_type in ['button', 'submit', 'reset']:
                return ['link', 'textbox', 'combobox', 'checkbox', 'radio', 'progressbar', 'slider', 'spinbutton']
        
        return incompatible_roles.get(element_name, [])    
    def _get_required_aria_attributes(self, role: str) -> List[str]:
        """
        Get the required ARIA attributes for a specific role.
        
        Args:
            role: ARIA role to check
            
        Returns:
            List of required attributes for the role
        """
        required_attributes = {
            'checkbox': ['aria-checked'],
            'combobox': ['aria-expanded'],
            'scrollbar': ['aria-valuemin', 'aria-valuemax', 'aria-valuenow'],
            'slider': ['aria-valuemin', 'aria-valuemax', 'aria-valuenow'],
            'spinbutton': ['aria-valuemin', 'aria-valuemax', 'aria-valuenow'],
            'radio': ['aria-checked'],
            'switch': ['aria-checked'],
            'tab': ['aria-selected'],
            'gridcell': ['aria-selected'],
            'option': ['aria-selected'],
            'row': ['aria-selected'],
            'columnheader': ['aria-sort'],
            'rowheader': ['aria-sort'],
            'textbox': ['aria-multiline'],
            'progressbar': ['aria-valuemin', 'aria-valuemax', 'aria-valuenow']
        }
        
        return required_attributes.get(role, [])

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze compatibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA'], default=None, 
                        help='Check compliance with specific WCAG level')
    
    args = parser.parse_args()
    
    try:
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
            
        if args.level:
            report = generate_compatibility_compliance_report(source=source, level=args.level)
        else:
            checker = CompatibilityChecker()
            result = extract_and_parse(source)
            if result['status'] == 'error':
                report = f"Error: {result['message']}"
            else:
                checker.set_content(result['html'], result['url'])
                report = checker.generate_report(args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)