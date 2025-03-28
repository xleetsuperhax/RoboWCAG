#!/usr/bin/env python3
"""
keyboard_accessible.py - Module for analyzing keyboard accessibility requirements in WCAG 2.1

This module provides functionality to evaluate web content against the keyboard accessibility 
success criteria defined in WCAG 2.1, including:
- 2.1.1: Keyboard (Level A)
- 2.1.2: No Keyboard Trap (Level A)
- 2.1.3: Keyboard (No Exception) (Level AAA)
- 2.1.4: Character Key Shortcuts (Level A)

It also provides Robot Framework keywords to test compliance at A, AA, and AAA levels.
"""

import re
import logging
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple, Optional, Any, Union
from robot.api.deco import keyword, not_keyword

# Import HTML extraction utilities
from RoboWCAG.utils.html_extractor import extract_and_parse, get_current_page_html


# Configure logging
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

@keyword("Check2_1_1_KeyboardOperable")
def check_keyboard_operable(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.1.1 Keyboard (Level A)
    All functionality is operable through a keyboard interface without requiring 
    specific timings for individual keystrokes.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    issues = checker.check_keyboard_operable()
    

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Keyboard Operable Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check2_1_2_KeyboardTrap")
def check_no_keyboard_trap(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.1.2 No Keyboard Trap (Level A)
    Ensure that keyboard focus can be moved away from a component using the keyboard.
    
    Note: This check provides guidance but requires manual testing to confirm.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    issues = checker.check_no_keyboard_trap()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Keyboard Trap Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_1_3_KeyboardNoException")
def check_keyboard_no_exception(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.1.3 Keyboard (No Exception) (Level AAA)
    All functionality is available via keyboard with no exceptions.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    issues = checker.check_keyboard_no_exception()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Keyboard No Exception Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_1_4_CharacterKeyShortcuts")
def check_character_key_shortcuts(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.1.4 Character Key Shortcuts (Level A)
    If a keyboard shortcut uses only letter, punctuation, number, or symbol characters,
    then at least one of the following is true:
    - Turn off: A mechanism is available to turn the shortcut off
    - Remap: A mechanism is available to remap the shortcut
    - Active only on focus: The keyboard shortcut is only active when the component has focus
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return [{'error': extraction_result['message']}]
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    issues = checker.check_character_key_shortcuts()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Character Key Shortcut Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Analyze2_1_Accessibility")
def analyze_keyboard_accessibility(source=None, html_content: str = "", url: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze keyboard accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with results for each WCAG 2.1 keyboard accessibility criterion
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
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    return checker.run_all_checks()

@keyword("Generate2_1_Report")
def generate_accessibility_report(source=None, html_content: str = "", url: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable keyboard accessibility report.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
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
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    return checker.generate_report(include_html)

@keyword("VerifyGuideline2_1_ComplianceA")
def check_keyboard_accessibility_level_a(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A keyboard accessibility requirements.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    compliance = checker.check_compliance_level('A')
    results = checker.run_all_checks()
    
    # Log results
    logger.info(f"\nWCAG 2.1 Level A Keyboard Accessibility Results for {url}")
    logger.info("=" * 50)
    logger.info(f"Overall compliance: {'PASS' if compliance['overall_pass'] else 'FAIL'}\n")
    
    # Log summary
    logger.info("Summary of Results:")
    logger.info("-----------------")
    for criterion, passes in compliance.items():
        if criterion != 'overall_pass':
            status = "PASS" if passes else "FAIL"
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"{criterion_name}: {status}")
    
    # Log detailed issues
    logger.info("\nDetailed Issues:")
    logger.info("---------------")
    
    has_issues = False
    for criterion, issues in results.items():
        # Only show Level A criteria
        if '2.1.3' in criterion:  # Skip AAA criteria
            continue
            
        if issues:
            has_issues = True
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"\n{criterion_name}")
            logger.info("-" * len(criterion_name))
            
            for i, issue in enumerate(issues, 1):
                logger.info(f"\n{i}. {issue['issue']}")
                logger.info(f"   Element: {issue['element_info']}")
                logger.info(f"   Recommendation: {issue['recommendation']}")
    
    if not has_issues:
        logger.info("\nNo issues found for Level A criteria.\n")
    
    return compliance

@keyword("VerifyGuideline2_1_ComplianceAA")
def check_keyboard_accessibility_level_aa(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA keyboard accessibility requirements.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    compliance = checker.check_compliance_level('AA')
    results = checker.run_all_checks()
    
    # Log results
    logger.info(f"\nWCAG 2.1 Level AA Keyboard Accessibility Results for {url}")
    logger.info("=" * 50)
    logger.info(f"Overall compliance: {'PASS' if compliance['overall_pass'] else 'FAIL'}\n")
    
    # Log summary
    logger.info("Summary of Results:")
    logger.info("-----------------")
    for criterion, passes in compliance.items():
        if criterion != 'overall_pass':
            status = "PASS" if passes else "FAIL"
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"{criterion_name}: {status}")
    
    # Log detailed issues
    logger.info("\nDetailed Issues:")
    logger.info("---------------")
    
    has_issues = False
    for criterion, issues in results.items():
        # Only show Level A and AA criteria
        if '2.1.3' in criterion:  # Skip AAA criteria
            continue
            
        if issues:
            has_issues = True
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"\n{criterion_name}")
            logger.info("-" * len(criterion_name))
            
            for i, issue in enumerate(issues, 1):
                logger.info(f"\n{i}. {issue['issue']}")
                logger.info(f"   Element: {issue['element_info']}")
                logger.info(f"   Recommendation: {issue['recommendation']}")
    
    if not has_issues:
        logger.info("\nNo issues found for Level A and AA criteria.\n")
    
    return compliance

@keyword("VerifyGuideline2_1_ComplianceAAA")
def check_keyboard_accessibility_level_aaa(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA keyboard accessibility requirements.
    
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
            logger.error(f"Error extracting HTML: {extraction_result['message']}")
            return {'error': extraction_result['message'], 'overall_pass': False}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    compliance = checker.check_compliance_level('AAA')
    results = checker.run_all_checks()
    
    # Log results
    logger.info(f"\nWCAG 2.1 Level AAA Keyboard Accessibility Results for {url}")
    logger.info("=" * 50)
    logger.info(f"Overall compliance: {'PASS' if compliance['overall_pass'] else 'FAIL'}\n")
    
    # Log summary
    logger.info("Summary of Results:")
    logger.info("-----------------")
    for criterion, passes in compliance.items():
        if criterion != 'overall_pass':
            status = "PASS" if passes else "FAIL"
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"{criterion_name}: {status}")
    
    # Log detailed issues
    logger.info("\nDetailed Issues:")
    logger.info("---------------")
    
    has_issues = False
    for criterion, issues in results.items():
        if issues:
            has_issues = True
            criterion_name = criterion.replace('_', ' ')
            logger.info(f"\n{criterion_name}")
            logger.info("-" * len(criterion_name))
            
            for i, issue in enumerate(issues, 1):
                logger.info(f"\n{i}. {issue['issue']}")
                logger.info(f"   Element: {issue['element_info']}")
                logger.info(f"   Recommendation: {issue['recommendation']}")
    
    if not has_issues:
        logger.info("\nNo issues found for any criteria.\n")
    
    return compliance

@keyword("Generate2_1_ComplianceReport")
def generate_keyboard_accessibility_compliance_report(source=None, html_content: str = "", url: str = "", level: str = "A") -> str:
    """
    Generate a compliance report for WCAG 2.1 keyboard accessibility at the specified level.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        level: Compliance level to check ('A', 'AA', or 'AAA')
        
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
    
    checker = KeyboardAccessibilityChecker(html_content, url)
    return checker.generate_compliance_report(level)

class KeyboardAccessibilityChecker:
    """Analyzes web content for compliance with WCAG 2.1 keyboard accessibility requirements."""
    
    def __init__(self, html_content: str = "", url: str = ""):
        """
        Initialize the KeyboardAccessibilityChecker.
        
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
        
    def check_keyboard_operable(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.1.1 Keyboard (Level A)
        All functionality is operable through a keyboard interface without requiring 
        specific timings for individual keystrokes.
        
        Returns:
            List of issues found
        """
        issues = []
        
        # Check for elements that typically cause keyboard accessibility issues
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for event handlers that may indicate mouse-only functionality
        mouse_only_elements = []
        
        # Check elements with mouse-specific event handlers but no keyboard equivalents
        elements_with_onclick = self.soup.select('[onclick], [onmousedown], [onmouseup], [onmouseover]')
        for element in elements_with_onclick:
            # Check if the element lacks keyboard event handlers
            has_keyboard_handler = (
                element.has_attr('onkeydown') or 
                element.has_attr('onkeyup') or 
                element.has_attr('onkeypress')
            )
            
            # Check if the element is naturally keyboard accessible
            is_naturally_keyboard_accessible = (
                element.name in ['a', 'button', 'input', 'select', 'textarea'] and
                (not element.has_attr('tabindex') or element['tabindex'] != '-1')
            )
            
            if not has_keyboard_handler and not is_naturally_keyboard_accessible:
                mouse_only_elements.append({
                    'element': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'reason': 'Element has mouse event handlers but no keyboard equivalents'
                })
        
        # Check for elements that may not be keyboard accessible
        problematic_elements = self._find_problematic_elements()
        
        # Combine issues
        for element in mouse_only_elements:
            issues.append({
                'criterion': '2.1.1',
                'criterion_name': 'Keyboard',
                'level': 'A',
                'element_info': element['element'],
                'issue': element['reason'],
                'recommendation': 'Add keyboard event handlers or convert to a naturally keyboard-accessible element'
            })
            
        for element in problematic_elements:
            issues.append({
                'criterion': '2.1.1',
                'criterion_name': 'Keyboard',
                'level': 'A',
                'element_info': element['element'],
                'issue': element['reason'],
                'recommendation': element['recommendation']
            })
            
        return issues
        
    def check_no_keyboard_trap(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.1.2 No Keyboard Trap (Level A)
        Ensure that keyboard focus can be moved away from a component using the keyboard.
        
        Note: This check provides guidance but requires manual testing to confirm.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for potential keyboard traps (elements that might trap focus)
        potential_traps = []
        
        # Check custom widgets that manage focus
        custom_widgets = self.soup.select('[role="dialog"], [role="alertdialog"], [aria-modal="true"]')
        for widget in custom_widgets:
            # Check if there's an explicit way to dismiss the dialog
            has_dismiss_button = bool(widget.select('button[aria-label*="close"], button[aria-label*="dismiss"], [role="button"][aria-label*="close"]'))
            
            if not has_dismiss_button:
                potential_traps.append({
                    'element': str(widget)[:100] + ('...' if len(str(widget)) > 100 else ''),
                    'reason': 'Modal dialog may lack keyboard dismissal method',
                    'recommendation': 'Ensure modal dialogs can be closed using Escape key and have a visible close button accessible via keyboard'
                })
        
        # Add warning about JavaScript-based widgets that need manual testing
        if self.soup.find_all('script'):
            issues.append({
                'criterion': '2.1.2',
                'criterion_name': 'No Keyboard Trap',
                'level': 'A',
                'element_info': 'JavaScript detected',
                'issue': 'JavaScript-based components may create keyboard traps that require manual testing',
                'recommendation': 'Manually test all interactive components to ensure focus can be moved to and away from them using keyboard only'
            })
        
        # Add potential trap issues
        for trap in potential_traps:
            issues.append({
                'criterion': '2.1.2',
                'criterion_name': 'No Keyboard Trap',
                'level': 'A',
                'element_info': trap['element'],
                'issue': trap['reason'],
                'recommendation': trap['recommendation']
            })
            
        return issues
    
    def check_keyboard_no_exception(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.1.3 Keyboard (No Exception) (Level AAA)
        All functionality is available via keyboard with no exceptions.
        
        Returns:
            List of issues found
        """
        # This builds on 2.1.1 but is more stringent (no exceptions)
        keyboard_issues = self.check_keyboard_operable()
        
        # Convert Level A issues to AAA for this criterion
        aaa_issues = []
        for issue in keyboard_issues:
            aaa_issue = issue.copy()
            aaa_issue['criterion'] = '2.1.3'
            aaa_issue['criterion_name'] = 'Keyboard (No Exception)'
            aaa_issue['level'] = 'AAA'
            aaa_issues.append(aaa_issue)
            
        # Additional checks specific to 2.1.3
        if not self.soup:
            return aaa_issues
            
        # Check for elements that might rely on path-based input (like drawing)
        canvas_elements = self.soup.find_all('canvas')
        for canvas in canvas_elements:
            aaa_issues.append({
                'criterion': '2.1.3',
                'criterion_name': 'Keyboard (No Exception)',
                'level': 'AAA',
                'element_info': str(canvas)[:100] + ('...' if len(str(canvas)) > 100 else ''),
                'issue': 'Canvas element may require path-based input that is not keyboard accessible',
                'recommendation': 'Provide keyboard-accessible alternatives for any path-based input methods'
            })
            
        return aaa_issues
    
    def check_character_key_shortcuts(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.1.4 Character Key Shortcuts (Level A)
        If a keyboard shortcut uses only letter, punctuation, number, or symbol characters,
        then at least one of the following is true:
        - Turn off: A mechanism is available to turn the shortcut off
        - Remap: A mechanism is available to remap the shortcut
        - Active only on focus: The keyboard shortcut is only active when the component has focus
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Look for potential keyboard shortcut implementations
        # Note: This requires heuristic detection as implementations vary widely
        
        # Check for script elements that might define shortcuts
        scripts = self.soup.find_all('script')
        shortcut_patterns = [
            r'key(down|up|press)',
            r'addEventListener\([\'"]key',
            r'shortcut',
            r'hotkey',
            r'accelerator',
            r'keystroke'
        ]
        
        for script in scripts:
            if script.string:  # Only check inline scripts with content
                for pattern in shortcut_patterns:
                    if re.search(pattern, script.string, re.IGNORECASE):
                        issues.append({
                            'criterion': '2.1.4',
                            'criterion_name': 'Character Key Shortcuts',
                            'level': 'A',
                            'element_info': 'Script potentially implementing keyboard shortcuts',
                            'issue': 'Potential single-character keyboard shortcuts detected',
                            'recommendation': 'Ensure single-character shortcuts can be turned off, remapped, or are only active on focus'
                        })
                        break  # One finding per script is enough
        
        # Check for common libraries and frameworks known for shortcuts
        shortcut_libraries = ['mousetrap', 'hotkeys', 'keymaster', 'jwerty', 'shortcuts.js']
        for script in self.soup.find_all('script', src=True):
            for library in shortcut_libraries:
                if library in script['src'].lower():
                    issues.append({
                        'criterion': '2.1.4',
                        'criterion_name': 'Character Key Shortcuts',
                        'level': 'A',
                        'element_info': f'External script: {script["src"]}',
                        'issue': f'Detected potential keyboard shortcut library: {library}',
                        'recommendation': 'If single-character shortcuts are used, ensure they can be turned off, remapped, or are only active on focus'
                    })
        
        return issues
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all keyboard accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '2.1.1_Keyboard': self.check_keyboard_operable(),
            '2.1.2_No_Keyboard_Trap': self.check_no_keyboard_trap(),
            '2.1.3_Keyboard_No_Exception': self.check_keyboard_no_exception(),
            '2.1.4_Character_Key_Shortcuts': self.check_character_key_shortcuts()
        }
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG keyboard accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['2.1.1_Keyboard', '2.1.2_No_Keyboard_Trap', '2.1.4_Character_Key_Shortcuts'],
            'AA': ['2.1.1_Keyboard', '2.1.2_No_Keyboard_Trap', '2.1.4_Character_Key_Shortcuts'],
            'AAA': ['2.1.1_Keyboard', '2.1.2_No_Keyboard_Trap', '2.1.3_Keyboard_No_Exception', '2.1.4_Character_Key_Shortcuts']
        }
        
        # Check compliance for each criterion at the specified level
        for criterion in level_criteria.get(level, []):
            compliance[criterion] = len(results[criterion]) == 0
            
        # Add overall pass/fail status
        compliance['overall_pass'] = all(compliance.values())
        
        return compliance
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all keyboard accessibility issues.
        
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
            report = f"<h1>Keyboard Accessibility Report</h1>\n"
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
            report = "Keyboard Accessibility Report\n"
            report += "===========================\n\n"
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
        Generate a report of compliance with WCAG keyboard accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Keyboard Accessibility Level {level} Compliance Report\n"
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
            '2.1.1_Keyboard': "https://www.w3.org/WAI/WCAG21/Understanding/keyboard.html",
            '2.1.2_No_Keyboard_Trap': "https://www.w3.org/WAI/WCAG21/Understanding/no-keyboard-trap.html",
            '2.1.3_Keyboard_No_Exception': "https://www.w3.org/WAI/WCAG21/Understanding/keyboard-no-exception.html",
            '2.1.4_Character_Key_Shortcuts': "https://www.w3.org/WAI/WCAG21/Understanding/character-key-shortcuts.html"
        }
        
        # Define which levels are included based on the selected level
        included_levels = {
            'A': ['A'],
            'AA': ['A', 'AA'],
            'AAA': ['A', 'AA', 'AAA']
        }.get(level, [])
        
        has_issues = False
        for criterion, issues in results.items():
            # Only show criteria relevant to the requested level
            if level == 'A' and '2.1.3' in criterion:
                continue
            if level == 'AA' and '2.1.3' in criterion:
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
    
    def _find_problematic_elements(self) -> List[Dict[str, Any]]:
        """
        Find elements that are likely to cause keyboard accessibility issues.
        
        Returns:
            List of problematic elements with reasons and recommendations
        """
        problematic = []
        
        if not self.soup:
            return problematic
            
        # Check elements with negative tabindex (removes from tab order)
        for element in self.soup.select('[tabindex="-1"]'):
            # Skip if it's a programmatically focused element like a modal
            if not (element.has_attr('role') and element['role'] in ['dialog', 'alertdialog']):
                problematic.append({
                    'element': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'reason': 'Element removed from keyboard navigation with tabindex="-1"',
                    'recommendation': 'Remove negative tabindex or ensure element is accessible through alternative keyboard means'
                })
        
        # Check for potentially inaccessible custom controls
        custom_controls = self.soup.select('[role="button"], [role="link"], [role="checkbox"], [role="radio"], [role="tab"]')
        for control in custom_controls:
            # Check if the control lacks necessary keyboard interaction attributes
            if not control.has_attr('tabindex') and control.name not in ['a', 'button', 'input']:
                problematic.append({
                    'element': str(control)[:100] + ('...' if len(str(control)) > 100 else ''),
                    'reason': f'Custom control with role="{control["role"]}" may not be keyboard accessible',
                    'recommendation': 'Add tabindex="0" and appropriate keyboard event handlers for this custom control'
                })
                
        # Check for drag and drop interfaces
        drag_elements = self.soup.select('[draggable="true"]')
        for element in drag_elements:
            problematic.append({
                'element': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'reason': 'Draggable element may not have keyboard alternative',
                'recommendation': 'Provide keyboard alternative for drag and drop functionality'
            })
            
        # Check for interactive elements without keyboard support
        div_with_click = self.soup.select('div[onclick], span[onclick]')
        for element in div_with_click:
            if not element.has_attr('tabindex') and not element.has_attr('role'):
                problematic.append({
                    'element': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'reason': 'Non-interactive element with click handler but no keyboard access',
                    'recommendation': 'Add role="button" and tabindex="0" or convert to a <button> element'
                })
                
        return problematic

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze keyboard accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    
    args = parser.parse_args()
    
    try:
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
            
        if args.level:
            report = generate_keyboard_accessibility_compliance_report(source=source, level=args.level)
        else:
            report = generate_accessibility_report(source=source, include_html=args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)