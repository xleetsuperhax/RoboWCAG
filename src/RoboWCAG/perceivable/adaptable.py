#!/usr/bin/env python3
"""
adaptable.py - Module for analyzing adaptable content requirements in WCAG 2.1

This module provides functionality to evaluate web content against the adaptable
success criteria defined in WCAG 2.1 Guideline 1.3, including:
- 1.3.1: Info and Relationships (Level A)
- 1.3.2: Meaningful Sequence (Level A)
- 1.3.3: Sensory Characteristics (Level A)
- 1.3.4: Orientation (Level AA)
- 1.3.5: Identify Input Purpose (Level AA)
- 1.3.6: Identify Purpose (Level AAA)

It also provides Robot Framework keywords to test compliance at A, AA, and AAA levels.
"""

import re
import logging
import sys
import os
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from robot.api.deco import keyword, not_keyword

# Import HTML extraction utilities
from RoboWCAG.utils.html_extractor import extract_and_parse, get_current_page_html

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Try to import utility modules
try:
    from RoboWCAG.utils.element_finder import (
        find_structure_elements, find_form_controls, find_headings, 
        find_tables, find_landmarks
    )
    from RoboWCAG.utils.attribute_validator import (
        validate_form_labels, validate_table_structure
    )
    from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    
    # Set up WCAG logger
    logger = get_wcag_logger("adaptable", console_output=True)
except ImportError:
    # Fallback to basic logging if utils modules are not found
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

@keyword("Check1_3_1_InfoAndRelationships")
def check_info_and_relationships(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.1 Info and Relationships (Level A)
    Information, structure, and relationships conveyed through presentation
    can be programmatically determined or are available in text.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_info_and_relationships()

@keyword("Check1_3_2_MeaningfulSequence")
def check_meaningful_sequence(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.2 Meaningful Sequence (Level A)
    When the sequence in which content is presented affects its meaning,
    a correct reading sequence can be programmatically determined.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_meaningful_sequence()

@keyword("Check1_3_3_SensoryCharacteristics")
def check_sensory_characteristics(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.3 Sensory Characteristics (Level A)
    Instructions for understanding and operating content do not rely solely on sensory
    characteristics such as shape, color, size, visual location, orientation, or sound.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_sensory_characteristics()

@keyword("Check1_3_4_Orientation")
def check_orientation(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.4 Orientation (Level AA)
    Content does not restrict its view and operation to a single display orientation,
    such as portrait or landscape, unless a specific display orientation is essential.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_orientation()

@keyword("Check1_3_5_InputPurpose")
def check_identify_input_purpose(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.5 Identify Input Purpose (Level AA)
    The purpose of each input field collecting information about the user
    can be programmatically determined.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_identify_input_purpose()

@keyword("Check1_3_6_IdentifyPurpose")
def check_identify_purpose(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.3.6 Identify Purpose (Level AAA)
    The purpose of user interface components, icons, and regions
    can be programmatically determined.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.check_identify_purpose()

@keyword("Analyze1_3_Accessibility")
def analyze_adaptable_accessibility(source=None, html_content: str = "", url: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze adaptable accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with results for each WCAG 2.1 adaptable accessibility criterion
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.run_all_checks()

@keyword("Generate1_3_Report")
def generate_adaptable_accessibility_report(source=None, html_content: str = "", url: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable adaptable accessibility report.
    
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
    
    checker = AdaptableChecker(html_content, url)
    return checker.generate_report(include_html)

@keyword("VerifyGuideline1_3_ComplianceA")

def check_adaptable_accessibility_level_a(source=None, html_content: str = "", url: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level A adaptable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with test results for each criterion, overall pass/fail status, and compliance report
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
            return {'error': extraction_result['message'], 'overall_pass': False, 'report': f"Error: {extraction_result['message']}"}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = AdaptableChecker(html_content, url)
    compliance = checker.check_compliance_level('A')
    results = checker.run_all_checks()
    
    # Filter results to only include Level A criteria
    level_a_criteria = ['1.3.1_Info_and_Relationships', '1.3.2_Meaningful_Sequence', '1.3.3_Sensory_Characteristics']
    filtered_results = {k: v for k, v in results.items() if k in level_a_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Adaptable Accessibility Issues Found (Level A)")
        print("=================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.3.1_Info_and_Relationships': "https://www.w3.org/WAI/WCAG21/Understanding/info-and-relationships.html",
            '1.3.2_Meaningful_Sequence': "https://www.w3.org/WAI/WCAG21/Understanding/meaningful-sequence.html",
            '1.3.3_Sensory_Characteristics': "https://www.w3.org/WAI/WCAG21/Understanding/sensory-characteristics.html"
        }
        
        for criterion, issues in filtered_results.items():
            if issues:
                criterion_name = criterion.replace('_', ' ')
                wcag_link = wcag_refs.get(criterion, "#")
                
                print(f"\n{criterion_name} - WCAG Reference: {wcag_link}")
                print("-" * (len(criterion_name) + 20))
                
                for idx, issue in enumerate(issues, 1):
                    print(f"{idx}. Issue: {issue['issue']}")
                    print(f"   Element: {issue['element_info']}")
                    print(f"   Recommendation: {issue['recommendation']}\n")
    else:
        print("\nNo WCAG 2.1 Level A adaptable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('A')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline1_3_ComplianceAA")
def check_adaptable_accessibility_level_aa(source=None, html_content: str = "", url: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA adaptable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with test results for each criterion, overall pass/fail status, and compliance report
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
            return {'error': extraction_result['message'], 'overall_pass': False, 'report': f"Error: {extraction_result['message']}"}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = AdaptableChecker(html_content, url)
    compliance = checker.check_compliance_level('AA')
    results = checker.run_all_checks()
    
    # Filter results to include Level A and AA criteria
    level_aa_criteria = [
        '1.3.1_Info_and_Relationships', '1.3.2_Meaningful_Sequence', '1.3.3_Sensory_Characteristics',
        '1.3.4_Orientation', '1.3.5_Identify_Input_Purpose'
    ]
    filtered_results = {k: v for k, v in results.items() if k in level_aa_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Adaptable Accessibility Issues Found (Level AA)")
        print("==================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.3.1_Info_and_Relationships': "https://www.w3.org/WAI/WCAG21/Understanding/info-and-relationships.html",
            '1.3.2_Meaningful_Sequence': "https://www.w3.org/WAI/WCAG21/Understanding/meaningful-sequence.html",
            '1.3.3_Sensory_Characteristics': "https://www.w3.org/WAI/WCAG21/Understanding/sensory-characteristics.html",
            '1.3.4_Orientation': "https://www.w3.org/WAI/WCAG21/Understanding/orientation.html",
            '1.3.5_Identify_Input_Purpose': "https://www.w3.org/WAI/WCAG21/Understanding/identify-input-purpose.html"
        }
        
        for criterion, issues in filtered_results.items():
            if issues:
                criterion_name = criterion.replace('_', ' ')
                wcag_link = wcag_refs.get(criterion, "#")
                
                print(f"\n{criterion_name} - WCAG Reference: {wcag_link}")
                print("-" * (len(criterion_name) + 20))
                
                for idx, issue in enumerate(issues, 1):
                    print(f"{idx}. Issue: {issue['issue']}")
                    print(f"   Element: {issue['element_info']}")
                    print(f"   Recommendation: {issue['recommendation']}\n")
    else:
        print("\nNo WCAG 2.1 Level AA adaptable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AA')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline1_3_ComplianceAAA")
def check_adaptable_accessibility_level_aaa(source=None, html_content: str = "", url: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA adaptable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with test results for each criterion, overall pass/fail status, and compliance report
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
            return {'error': extraction_result['message'], 'overall_pass': False, 'report': f"Error: {extraction_result['message']}"}
        
        # Use the extracted content
        html_content = extraction_result['html']
        url = extraction_result['url'] if not url else url
    
    checker = AdaptableChecker(html_content, url)
    compliance = checker.check_compliance_level('AAA')
    results = checker.run_all_checks()
    
    # Count total issues
    total_issues = sum(len(issues) for issues in results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Adaptable Accessibility Issues Found (Level AAA)")
        print("===================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.3.1_Info_and_Relationships': "https://www.w3.org/WAI/WCAG21/Understanding/info-and-relationships.html",
            '1.3.2_Meaningful_Sequence': "https://www.w3.org/WAI/WCAG21/Understanding/meaningful-sequence.html",
            '1.3.3_Sensory_Characteristics': "https://www.w3.org/WAI/WCAG21/Understanding/sensory-characteristics.html",
            '1.3.4_Orientation': "https://www.w3.org/WAI/WCAG21/Understanding/orientation.html",
            '1.3.5_Identify_Input_Purpose': "https://www.w3.org/WAI/WCAG21/Understanding/identify-input-purpose.html",
            '1.3.6_Identify_Purpose': "https://www.w3.org/WAI/WCAG21/Understanding/identify-purpose.html"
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
                    print(f"   Recommendation: {issue['recommendation']}\n")
    else:
        print("\nNo WCAG 2.1 Level AAA adaptable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    # Add a summary of issues by criterion
    if total_issues > 0:
        print("\nSummary of Issues by Criterion:")
        print("-------------------------------")
        for criterion, issues in results.items():
            if issues:
                criterion_name = criterion.replace('_', ' ')
                print(f"{criterion_name}: {len(issues)} issues")
        print(f"\nTotal: {total_issues} issues\n")
    
    report = checker.generate_compliance_report('AAA')
    return {**compliance, 'report': report}

class AdaptableChecker:
    """Analyzes web content for compliance with WCAG 2.1 adaptable requirements."""
    
    def __init__(self, html_content: str = "", url: str = ""):
        """
        Initialize the AdaptableChecker.
        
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
        
    def check_info_and_relationships(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.1 Info and Relationships (Level A)
        Information, structure, and relationships conveyed through presentation 
        can be programmatically determined or are available in text.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for semantic structure - headers, sections, etc.
        structure_elements = find_structure_elements(self.soup) if 'find_structure_elements' in globals() else {}
        
        # If utility functions not available, fallback to direct checks
        if not structure_elements:
            structure_elements = {
                'sections': self.soup.find_all('section'),
                'articles': self.soup.find_all('article'),
                'asides': self.soup.find_all('aside'),
                'headers': self.soup.find_all('header'),
                'footers': self.soup.find_all('footer'),
                'navs': self.soup.find_all('nav'),
                'mains': self.soup.find_all('main')
            }
        
        # Check if page has proper semantic structure
        has_semantic_structure = any(len(elems) > 0 for elems in structure_elements.values())
        if not has_semantic_structure:
            issues.append({
                'criterion': '1.3.1',
                'criterion_name': 'Info and Relationships',
                'level': 'A',
                'element_info': 'Entire page',
                'issue': 'No semantic structure elements found',
                'recommendation': 'Use semantic HTML elements like header, nav, main, section, etc., to convey structure'
            })
        
        # Check headings hierarchy
        headings = self.soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if headings:
            # Check for proper heading hierarchy (not skipping levels)
            prev_level = None
            for heading in headings:
                current_level = int(heading.name[1])
                
                if prev_level is not None and current_level > prev_level + 1:
                    issues.append({
                        'criterion': '1.3.1',
                        'criterion_name': 'Info and Relationships',
                        'level': 'A',
                        'element_info': str(heading)[:100] + ('...' if len(str(heading)) > 100 else ''),
                        'issue': f'Heading level skipped from h{prev_level} to h{current_level}',
                        'recommendation': 'Use sequential heading levels without skipping (e.g., h1 to h2 to h3)'
                    })
                prev_level = current_level
        else:
            issues.append({
                'criterion': '1.3.1',
                'criterion_name': 'Info and Relationships',
                'level': 'A',
                'element_info': 'Entire page',
                'issue': 'No heading elements found',
                'recommendation': 'Use headings (h1-h6) to structure content and convey document hierarchy'
            })
        
        # Check for form labels
        form_controls = self.soup.select('input:not([type="hidden"]), select, textarea')
        for control in form_controls:
            # Check for associated label (for attribute matching input id)
            has_label = False
            input_id = control.get('id', '')
            if input_id:
                label = self.soup.find('label', attrs={'for': input_id})
                if label:
                    has_label = True
            
            # Check for wrapping label
            if not has_label and control.find_parent('label'):
                has_label = True
                
            # Check for aria-label or aria-labelledby
            has_aria_label = control.has_attr('aria-label') and bool(control['aria-label'].strip())
            has_aria_labelledby = control.has_attr('aria-labelledby') and bool(control['aria-labelledby'].strip())
            
            # Skip submit, reset, and button input types (they have implicit labels)
            if control.name == 'input' and control.get('type', '').lower() in ['submit', 'reset', 'button']:
                continue
                
            if not (has_label or has_aria_label or has_aria_labelledby):
                issues.append({
                    'criterion': '1.3.1',
                    'criterion_name': 'Info and Relationships',
                    'level': 'A',
                    'element_info': str(control)[:100] + ('...' if len(str(control)) > 100 else ''),
                    'issue': 'Form control without proper label',
                    'recommendation': 'Associate a label with the form control using <label for="id">, or provide aria-label/aria-labelledby'
                })
        
        # Check for fieldset and legend for grouped controls
        grouped_controls = self.soup.select('input[type="radio"], input[type="checkbox"]')
        radio_groups = {}
        checkbox_groups = {}
        
        # Group radio buttons by name attribute
        for control in grouped_controls:
            control_type = control.get('type', '').lower()
            control_name = control.get('name', '')
            
            if control_type == 'radio' and control_name:
                if control_name not in radio_groups:
                    radio_groups[control_name] = []
                radio_groups[control_name].append(control)
            elif control_type == 'checkbox' and control_name and control_name.endswith('[]'):
                group_base = control_name.rstrip('[]')
                if group_base not in checkbox_groups:
                    checkbox_groups[group_base] = []
                checkbox_groups[group_base].append(control)
        
        # Check each radio group for fieldset/legend
        for group_name, controls in radio_groups.items():
            if len(controls) > 1:
                # Check if any of the controls is in a fieldset with legend
                in_fieldset_with_legend = False
                for control in controls:
                    fieldset = control.find_parent('fieldset')
                    if fieldset and fieldset.find('legend'):
                        in_fieldset_with_legend = True
                        break
                
                if not in_fieldset_with_legend:
                    issues.append({
                        'criterion': '1.3.1',
                        'criterion_name': 'Info and Relationships',
                        'level': 'A',
                        'element_info': f'Radio button group: {group_name}',
                        'issue': 'Radio button group not enclosed in fieldset with legend',
                        'recommendation': 'Wrap related radio buttons in a fieldset with a descriptive legend'
                    })
        
        # Similarly for checkbox groups
        for group_name, controls in checkbox_groups.items():
            if len(controls) > 1:
                in_fieldset_with_legend = False
                for control in controls:
                    fieldset = control.find_parent('fieldset')
                    if fieldset and fieldset.find('legend'):
                        in_fieldset_with_legend = True
                        break
                
                if not in_fieldset_with_legend:
                    issues.append({
                        'criterion': '1.3.1',
                        'criterion_name': 'Info and Relationships',
                        'level': 'A',
                        'element_info': f'Checkbox group: {group_name}',
                        'issue': 'Checkbox group not enclosed in fieldset with legend',
                        'recommendation': 'Wrap related checkboxes in a fieldset with a descriptive legend'
                    })
        
        # Check for table structure
        for table in self.soup.find_all('table'):
            # Skip tables with role="presentation" or role="none" (layout tables)
            if table.get('role') in ['presentation', 'none']:
                continue
                
            # Check for headers (th elements)
            headers = table.find_all('th')
            if not headers:
                issues.append({
                    'criterion': '1.3.1',
                    'criterion_name': 'Info and Relationships',
                    'level': 'A',
                    'element_info': str(table)[:100] + ('...' if len(str(table)) > 100 else ''),
                    'issue': 'Table missing header cells (th elements)',
                    'recommendation': 'Add th elements to identify column or row headers'
                })
            
            # Check for caption or summary
            has_caption = bool(table.find('caption'))
            has_summary = table.has_attr('summary') and bool(table['summary'].strip())
            has_aria_label = table.has_attr('aria-label') and bool(table['aria-label'].strip())
            has_aria_labelledby = table.has_attr('aria-labelledby') and bool(table['aria-labelledby'].strip())
            
            if not (has_caption or has_summary or has_aria_label or has_aria_labelledby):
                issues.append({
                    'criterion': '1.3.1',
                    'criterion_name': 'Info and Relationships',
                    'level': 'A',
                    'element_info': str(table)[:100] + ('...' if len(str(table)) > 100 else ''),
                    'issue': 'Table missing caption or accessible name',
                    'recommendation': 'Add a caption element or use aria-label/aria-labelledby to describe the table'
                })
            
            # Check for scope attribute on th elements
            headers_with_scope = [th for th in headers if th.has_attr('scope')]
            
            # Check for id attributes on th elements for headers/id association
            headers_with_id = [th for th in headers if th.has_attr('id')]
            cells_with_headers = table.find_all('td', attrs={'headers': True})
            
            if headers and not (headers_with_scope or (headers_with_id and cells_with_headers)):
                issues.append({
                    'criterion': '1.3.1',
                    'criterion_name': 'Info and Relationships',
                    'level': 'A',
                    'element_info': str(table)[:100] + ('...' if len(str(table)) > 100 else ''),
                    'issue': 'Table headers not properly associated with data cells',
                    'recommendation': 'Add scope attributes to th elements or use headers/id association'
                })
        
        # Check for lists (should use ul/ol/dl instead of br or p for list-like content)
        paragraphs = self.soup.find_all('p')
        for p in paragraphs:
            p_text = p.get_text()
            
            # Check for list-like structures using line breaks
            if len(p.find_all('br')) > 2:
                # Look for list-like patterns (numbered items or bullet points)
                lines = p_text.split('\n')
                list_item_patterns = [
                    r'^\s*\d+\.', # Numbered lists: "1. Item"
                    r'^\s*•',      # Bullet points: "• Item"
                    r'^\s*\*',     # Asterisks: "* Item"
                    r'^\s*-',      # Dashes: "- Item"
                    r'^\s*[a-zA-Z]\.', # Lettered lists: "a. Item"
                ]
                
                list_like_count = 0
                for line in lines:
                    for pattern in list_item_patterns:
                        if re.match(pattern, line.strip()):
                            list_like_count += 1
                            break
                
                # If multiple list-like items detected
                if list_like_count > 2:
                    issues.append({
                        'criterion': '1.3.1',
                        'criterion_name': 'Info and Relationships',
                        'level': 'A',
                        'element_info': str(p)[:100] + ('...' if len(str(p)) > 100 else ''),
                        'issue': 'List-like content not using proper list elements',
                        'recommendation': 'Use ul, ol, or dl elements for lists instead of paragraphs with line breaks'
                    })
                    break
        
        # Check for proper use of emphasis elements
        emphasis_elements = self.soup.find_all(['b', 'i', 'u'])
        for elem in emphasis_elements:
            issues.append({
                'criterion': '1.3.1',
                'criterion_name': 'Info and Relationships',
                'level': 'A',
                'element_info': str(elem)[:100] + ('...' if len(str(elem)) > 100 else ''),
                'issue': f'Presentational element <{elem.name}> used for styling instead of semantic elements',
                'recommendation': 'Use semantic elements (strong, em) or CSS for styling instead of presentational elements (b, i, u)'
            })
        
        return issues
        
    def check_meaningful_sequence(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.2 Meaningful Sequence (Level A)
        When the sequence in which content is presented affects its meaning,
        a correct reading sequence can be programmatically determined.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for elements that might disrupt the natural reading order
        
        # Check for tabindex values > 0 (changes reading order)
        positive_tabindex = self.soup.select('[tabindex]:not([tabindex="-1"]):not([tabindex="0"])')
        for element in positive_tabindex:
            try:
                if int(element['tabindex']) > 0:
                    issues.append({
                        'criterion': '1.3.2',
                        'criterion_name': 'Meaningful Sequence',
                        'level': 'A',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Positive tabindex value ({element["tabindex"]}) changes reading order',
                        'recommendation': 'Avoid using positive tabindex values; use document structure to control reading order'
                    })
            except ValueError:
                # Skip if tabindex is not a valid integer
                pass
        
        # Check for CSS that might affect reading order
        style_elements = self.soup.find_all('style')
        for style in style_elements:
            style_content = style.string if style.string else ''
            if 'position:' in style_content and ('absolute' in style_content or 'fixed' in style_content):
                issues.append({
                    'criterion': '1.3.2',
                    'criterion_name': 'Meaningful Sequence',
                    'level': 'A',
                    'element_info': 'CSS style element',
                    'issue': 'CSS positioning may affect reading order',
                    'recommendation': 'Ensure that absolutely positioned elements maintain logical reading order'
                })
        
        # Check for inline styles that might affect reading order
        positioned_elements = self.soup.select('[style*="position:absolute"], [style*="position: absolute"], '
                                            '[style*="position:fixed"], [style*="position: fixed"]')
        if positioned_elements:
            issues.append({
                'criterion': '1.3.2',
                'criterion_name': 'Meaningful Sequence',
                'level': 'A',
                'element_info': f'{len(positioned_elements)} absolutely positioned elements',
                'issue': 'Absolutely positioned elements may affect reading order',
                'recommendation': 'Ensure that positioned elements maintain logical reading order in the DOM'
            })
        
        # Check for potentially problematic float layouts
        float_elements = self.soup.select('[style*="float:"], [style*="float: "]')
        if len(float_elements) > 5:  # Only flag if there are multiple floated elements
            issues.append({
                'criterion': '1.3.2',
                'criterion_name': 'Meaningful Sequence',
                'level': 'A',
                'element_info': f'{len(float_elements)} floated elements',
                'issue': 'Multiple floated elements may affect reading order',
                'recommendation': 'Ensure floated elements maintain logical reading order in the DOM'
            })
        
        # Check for tables used for layout
        layout_tables = [table for table in self.soup.find_all('table') 
                        if table.get('role') in ['presentation', 'none'] or not table.find_all('th')]
        for table in layout_tables:
            issues.append({
                'criterion': '1.3.2',
                'criterion_name': 'Meaningful Sequence',
                'level': 'A',
                'element_info': str(table)[:100] + ('...' if len(str(table)) > 100 else ''),
                'issue': 'Table used for layout may affect reading order',
                'recommendation': 'Use CSS for layout instead of tables and ensure content follows a logical order'
            })
        
        # Check for multiple columns that might not read in the expected order
        column_divs = self.soup.select('[class*="col"], [class*="column"]')
        if len(column_divs) > 3:  # Only flag if there are multiple column elements
            issues.append({
                'criterion': '1.3.2',
                'criterion_name': 'Meaningful Sequence',
                'level': 'A',
                'element_info': 'Multiple column elements',
                'issue': 'Columnar layout may not read in the expected order',
                'recommendation': 'Ensure content in columns follows a logical reading order in the DOM'
            })
        
        # General informational note about manual testing
        issues.append({
            'criterion': '1.3.2',
            'criterion_name': 'Meaningful Sequence',
            'level': 'A',
            'element_info': 'Entire page',
            'issue': 'Full assessment of meaningful sequence requires manual testing',
            'recommendation': 'Manually verify that the reading order makes sense when CSS is disabled and when using a screen reader'
        })
        
        return issues

    def check_sensory_characteristics(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.3 Sensory Characteristics (Level A)
        Instructions for understanding and operating content do not rely solely on sensory 
        characteristics such as shape, color, size, visual location, orientation, or sound.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Look for text that might rely on sensory characteristics
        sensory_terms = [
            r'above', r'below', r'to the right', r'to the left', r'top', r'bottom',
            r'click the green', r'click the red', r'blue button', r'yellow area',
            r'round button', r'square icon', r'look for the circle',
            r'larger', r'smaller', r'bigger than', r'listen for the beep'
        ]
        
        # Find paragraphs, list items, and other text-containing elements
        text_elements = self.soup.find_all(['p', 'li', 'div', 'span', 'a', 'button', 'label', 'figcaption'])
        
        for element in text_elements:
            element_text = element.get_text().lower()
            
            for term in sensory_terms:
                if re.search(rf'\b{term}\b', element_text):
                    # Skip if there's also a non-sensory reference (e.g., "the submit button below")
                    has_non_sensory_ref = any(
                        ref in element_text for ref in 
                        ['button labeled', 'labeled as', 'named', 'with the name', 'with the text']
                    )
                    
                    if not has_non_sensory_ref:
                        issues.append({
                            'criterion': '1.3.3',
                            'criterion_name': 'Sensory Characteristics',
                            'level': 'A',
                            'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                            'issue': f'Instructions may rely on sensory characteristics: "{term}"',
                            'recommendation': 'Add non-sensory identifying information (e.g., "the Submit button" instead of "the green button")'
                        })
                        break  # One finding per element is enough
        
        return issues

    def check_orientation(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.4 Orientation (Level AA)
        Content does not restrict its view and operation to a single display orientation, 
        such as portrait or landscape, unless a specific display orientation is essential.
        
        Returns:
            List of issues found (warning, as this requires manual verification)
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues

        # Check for meta viewport tag that restricts orientation
        meta_viewport = self.soup.find('meta', attrs={'name': 'viewport'})
        if meta_viewport and 'orientation' in meta_viewport.get('content', ''):
            issues.append({
                'criterion': '1.3.4',
                'criterion_name': 'Orientation',
                'level': 'AA',
                'element_info': str(meta_viewport),
                'issue': 'Viewport meta tag restricts orientation',
                'recommendation': 'Remove orientation restrictions from the viewport meta tag'
            })
        
        # Check for CSS media queries that might restrict orientation
        style_elements = self.soup.find_all('style')
        for style in style_elements:
            style_content = style.string if style.string else ''
            if 'orientation' in style_content and ('portrait' in style_content or 'landscape' in style_content):
                # Check if it's just applying styling or actually restricting content
                if 'display: none' in style_content or 'visibility: hidden' in style_content:
                    issues.append({
                        'criterion': '1.3.4',
                        'criterion_name': 'Orientation',
                        'level': 'AA',
                        'element_info': 'CSS style element',
                        'issue': 'CSS may hide content based on orientation',
                        'recommendation': 'Ensure content is accessible in both portrait and landscape orientations'
                    })
        
        # Check for scripts that might detect and restrict orientation
        scripts = self.soup.find_all('script')
        orientation_script_patterns = [
            'orientation', 'screen.orientation', 'window.orientation',
            'window.matchMedia.*orientation'
        ]
        
        for script in scripts:
            if script.string:  # Only check inline scripts
                for pattern in orientation_script_patterns:
                    if re.search(pattern, script.string):
                        issues.append({
                            'criterion': '1.3.4',
                            'criterion_name': 'Orientation',
                            'level': 'AA',
                            'element_info': 'JavaScript may restrict orientation',
                            'issue': 'Script contains orientation detection code that might restrict content',
                            'recommendation': 'Ensure any orientation-specific code does not prevent access to content'
                        })
                        break  # One finding per script is enough
        
        # Add a general note about manual testing
        issues.append({
            'criterion': '1.3.4',
            'criterion_name': 'Orientation',
            'level': 'AA',
            'element_info': 'Entire page',
            'issue': 'Complete orientation assessment requires manual testing on mobile devices',
            'recommendation': 'Test page in both portrait and landscape orientations on mobile devices to ensure content is accessible'
        })
        
        return issues

    def check_identify_input_purpose(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.5 Identify Input Purpose (Level AA)
        The purpose of each input field collecting information about the user 
        can be programmatically determined.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Define common input fields that should have autocomplete attributes
        common_inputs = {
            'name': ['name', 'fname', 'firstname', 'first-name', 'first_name'],
            'family-name': ['lname', 'lastname', 'surname', 'last-name', 'last_name'],
            'email': ['email', 'e-mail', 'mail'],
            'username': ['username', 'user', 'uname', 'user-id', 'userid'],
            'current-password': ['password', 'pass', 'pwd'],
            'new-password': ['new-password', 'new_password', 'newpassword'],
            'tel': ['phone', 'telephone', 'mobile', 'cell', 'cellphone'],
            'street-address': ['address', 'street', 'addr', 'street-address'],
            'postal-code': ['zip', 'zipcode', 'postal', 'postcode', 'postal-code'],
            'country': ['country', 'nation'],
            'cc-number': ['cc', 'creditcard', 'credit-card', 'card-number', 'cardnumber'],
            'cc-exp': ['cc-exp', 'expiry', 'expiration', 'exp-date', 'expdate'],
            'cc-csc': ['cvv', 'cvc', 'csc', 'security-code', 'securitycode']
        }
        
        # Check all input fields
        input_fields = self.soup.select('input:not([type="hidden"]):not([type="submit"]):not([type="reset"]):not([type="button"])')
        
        for input_field in input_fields:
            input_type = input_field.get('type', 'text').lower()
            input_name = input_field.get('name', '').lower()
            input_id = input_field.get('id', '').lower()
            has_autocomplete = input_field.has_attr('autocomplete') and input_field['autocomplete'] != 'off'
            
            # Skip inputs that don't collect user information
            if input_type in ['checkbox', 'radio', 'file', 'image', 'range']:
                continue
                
            # Check if this appears to be a user information field
            identified_purpose = None
            for purpose, patterns in common_inputs.items():
                if any(pattern in input_name for pattern in patterns) or any(pattern in input_id for pattern in patterns):
                    identified_purpose = purpose
                    break
            
            if identified_purpose and not has_autocomplete:
                issues.append({
                    'criterion': '1.3.5',
                    'criterion_name': 'Identify Input Purpose',
                    'level': 'AA',
                    'element_info': str(input_field)[:100] + ('...' if len(str(input_field)) > 100 else ''),
                    'issue': f'Input field appears to collect user information ({identified_purpose}) but lacks autocomplete attribute',
                    'recommendation': f'Add autocomplete="{identified_purpose}" to help users fill the form more easily'
                })
        
        return issues

    def check_identify_purpose(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.3.6 Identify Purpose (Level AAA)
        The purpose of user interface components, icons, and regions 
        can be programmatically determined.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for missing landmarks
        regions = {
            'banner': self.soup.select('header, [role="banner"]'),
            'main': self.soup.select('main, [role="main"]'),
            'navigation': self.soup.select('nav, [role="navigation"]'),
            'contentinfo': self.soup.select('footer, [role="contentinfo"]')
        }
        
        missing_landmarks = [name for name, elements in regions.items() if not elements]
        
        for landmark in missing_landmarks:
            issues.append({
                'criterion': '1.3.6',
                'criterion_name': 'Identify Purpose',
                'level': 'AAA',
                'element_info': 'Entire page',
                'issue': f'Missing {landmark} landmark',
                'recommendation': f'Add a {landmark} landmark to identify page regions'
            })
        
        # Check for user interface components without accessible names
        ui_components = self.soup.select('button, [role="button"], [role="tab"], [role="menuitem"], [role="checkbox"], [role="radio"]')
        for component in ui_components:
            has_text = bool(component.get_text().strip())
            has_aria_label = component.has_attr('aria-label') and bool(component['aria-label'].strip())
            has_aria_labelledby = component.has_attr('aria-labelledby') and bool(component['aria-labelledby'].strip())
            
            if not (has_text or has_aria_label or has_aria_labelledby):
                issues.append({
                    'criterion': '1.3.6',
                    'criterion_name': 'Identify Purpose',
                    'level': 'AAA',
                    'element_info': str(component)[:100] + ('...' if len(str(component)) > 100 else ''),
                    'issue': 'UI component without accessible name',
                    'recommendation': 'Add descriptive text content or aria-label to identify the purpose of the component'
                })
        
        # Check for icons without accessible names
        icons = self.soup.select('[class*="icon"], i[class], span[class*="fa-"], span[class*="icon"]')
        for icon in icons:
            # Skip icons that are inside elements with text or labels
            parent_with_text = False
            for parent in icon.parents:
                if parent.name in ['button', 'a'] and (
                    parent.get_text().strip() or
                    parent.has_attr('aria-label') or
                    parent.has_attr('aria-labelledby') or
                    parent.has_attr('title')
                ):
                    parent_with_text = True
                    break
            
            if parent_with_text:
                continue
                
            # Check if the icon itself has an accessible name
            has_aria_label = icon.has_attr('aria-label') and bool(icon['aria-label'].strip())
            has_aria_labelledby = icon.has_attr('aria-labelledby') and bool(icon['aria-labelledby'].strip())
            has_title = icon.has_attr('title') and bool(icon['title'].strip())
            has_alt = icon.has_attr('alt') and bool(icon['alt'].strip())
            
            if not (has_aria_label or has_aria_labelledby or has_title or has_alt):
                issues.append({
                    'criterion': '1.3.6',
                    'criterion_name': 'Identify Purpose',
                    'level': 'AAA',
                    'element_info': str(icon)[:100] + ('...' if len(str(icon)) > 100 else ''),
                    'issue': 'Icon without accessible name',
                    'recommendation': 'Add aria-label, title, or ensure the icon is inside a labeled control'
                })
        
        return issues
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all adaptable accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '1.3.1_Info_and_Relationships': self.check_info_and_relationships(),
            '1.3.2_Meaningful_Sequence': self.check_meaningful_sequence(),
            '1.3.3_Sensory_Characteristics': self.check_sensory_characteristics(),
            '1.3.4_Orientation': self.check_orientation(),
            '1.3.5_Identify_Input_Purpose': self.check_identify_input_purpose(),
            '1.3.6_Identify_Purpose': self.check_identify_purpose()
        }
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG adaptable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['1.3.1_Info_and_Relationships', '1.3.2_Meaningful_Sequence', '1.3.3_Sensory_Characteristics'],
            'AA': ['1.3.1_Info_and_Relationships', '1.3.2_Meaningful_Sequence', '1.3.3_Sensory_Characteristics',
                   '1.3.4_Orientation', '1.3.5_Identify_Input_Purpose'],
            'AAA': ['1.3.1_Info_and_Relationships', '1.3.2_Meaningful_Sequence', '1.3.3_Sensory_Characteristics',
                    '1.3.4_Orientation', '1.3.5_Identify_Input_Purpose', '1.3.6_Identify_Purpose']
        }
        
        # Check compliance for each criterion at the specified level
        for criterion in level_criteria.get(level, []):
            # Filter out issues that are just warnings for manual testing
            actual_issues = [issue for issue in results[criterion] 
                            if not ("requires manual testing" in issue['issue'] or 
                                    "requires manual verification" in issue['issue'])]
            compliance[criterion] = len(actual_issues) == 0
            
        # Add overall pass/fail status
        compliance['overall_pass'] = all(compliance.values())
        
        return compliance
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all adaptable accessibility issues.
        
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
            report = f"<h1>Adaptable Accessibility Report</h1>\n"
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
            report = "Adaptable Accessibility Report\n"
            report += "=============================\n\n"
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
        Generate a report of compliance with WCAG adaptable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Adaptable Accessibility Level {level} Compliance Report\n"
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
            '1.3.1_Info_and_Relationships': "https://www.w3.org/WAI/WCAG21/Understanding/info-and-relationships.html",
            '1.3.2_Meaningful_Sequence': "https://www.w3.org/WAI/WCAG21/Understanding/meaningful-sequence.html",
            '1.3.3_Sensory_Characteristics': "https://www.w3.org/WAI/WCAG21/Understanding/sensory-characteristics.html",
            '1.3.4_Orientation': "https://www.w3.org/WAI/WCAG21/Understanding/orientation.html",
            '1.3.5_Identify_Input_Purpose': "https://www.w3.org/WAI/WCAG21/Understanding/identify-input-purpose.html",
            '1.3.6_Identify_Purpose': "https://www.w3.org/WAI/WCAG21/Understanding/identify-purpose.html"
        }
        
        # Define which levels are included based on the selected level
        included_levels = {
            'A': ['A'],
            'AA': ['A', 'AA'],
            'AAA': ['A', 'AA', 'AAA']
        }.get(level, [])
        
        has_issues = False
        for criterion, issues in results.items():
            # Skip criteria not relevant to the requested level
            if level == 'A' and ('AA' in criterion or 'AAA' in criterion):
                continue
            if level == 'AA' and 'AAA' in criterion:
                continue
            
            # Filter out issues that are just warnings for manual testing
            # Also filter issues to only include those at the appropriate level or below
            actual_issues = [
                issue for issue in issues 
                if (
                    # Filter out warnings that are just for manual testing
                    not ("requires manual testing" in issue['issue'] or 
                        "requires manual verification" in issue['issue'])
                    # Only include issues where the level matches the current compliance level or below
                    and issue['level'] in included_levels
                )
            ]
                    
            if actual_issues:
                has_issues = True
                criterion_name = criterion.replace('_', ' ')
                wcag_link = wcag_refs.get(criterion, "#")
                
                report += f"\n{criterion_name} - WCAG Reference: {wcag_link}\n"
                report += "-" * (len(criterion_name) + 20) + "\n"
                
                for idx, issue in enumerate(actual_issues, 1):
                    report += f"{idx}. Issue: {issue['issue']}\n"
                    report += f"   Element: {issue['element_info']}\n"
                    report += f"   Recommendation: {issue['recommendation']}\n"
                    report += f"   Level: {issue['level']}\n\n"
        
        if not has_issues:
            report += "\nNo issues found for the criteria at this level (other than those requiring manual verification).\n"
            report += "Note: Several criteria in the Adaptable guideline require manual testing to fully verify compliance.\n"
            
        return report

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze adaptable accessibility of HTML content.')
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
            report = generate_adaptable_accessibility_compliance_report(source=source, level=args.level)
        else:
            report = generate_adaptable_accessibility_report(source=source, include_html=args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)