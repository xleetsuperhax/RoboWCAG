#!/usr/bin/env python3
"""
navigable.py - Module for analyzing navigation accessibility requirements in WCAG 2.1

This module provides functionality to evaluate web content against the navigable
success criteria defined in WCAG 2.1 Guideline 2.4, including:
- 2.4.1: Bypass Blocks (Level A)
- 2.4.2: Page Titled (Level A)
- 2.4.4: Link Purpose (In Context) (Level A)
- 2.4.5: Multiple Ways (Level AA)
- 2.4.6: Headings and Labels (Level AA)
- 2.4.7: Focus Visible (Level AA)
- 2.4.8: Location (Level AAA)
- 2.4.9: Link Purpose (Link Only) (Level AAA)
- 2.4.10: Section Headings (Level AAA)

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
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@keyword("Check2_4_1_BypassBlocks")
def check_bypass_blocks(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.1 Bypass Blocks (Level A)
    A mechanism is available to bypass blocks of content that are repeated on multiple web pages.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_bypass_blocks()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Bypass Blocks Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_2_PageTitle")
def check_page_titled(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.2 Page Titled (Level A)
    Web pages have titles that describe topic or purpose.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_page_titled()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Page Title Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_4_LinkPurposeInContext")
def check_link_purpose_in_context(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.4 Link Purpose (In Context) (Level A)
    The purpose of each link can be determined from the link text alone
    or from the link text together with its programmatically determined link context.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_link_purpose_in_context()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Link Purpose In Context Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_5_MultipleWays")
def check_multiple_ways(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.5 Multiple Ways (Level AA)
    More than one way is available to locate a web page within a set of web pages
    except where the Web Page is the result of, or a step in, a process.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_multiple_ways()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Multiple Ways Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_6_HeadingsAndLabels")
def check_headings_and_labels(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.6 Headings and Labels (Level AA)
    Headings and labels describe topic or purpose.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_headings_and_labels()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Headings and Labels Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_7_FocusVisible")
def check_focus_visible(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.7 Focus Visible (Level AA)
    Any keyboard operable user interface has a mode of operation
    where the keyboard focus indicator is visible.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        List of issues found (warning, as this requires human verification)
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_focus_visible()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Focus Visible Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_8_Location")
def check_location(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.8 Location (Level AAA)
    Information about the user's location within a set of web pages is available.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_location()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Location Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_9_LinkPurposeLinkOnly")
def check_link_purpose_link_only(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.9 Link Purpose (Link Only) (Level AAA)
    A mechanism is available to allow the purpose of each link to be identified from link text alone.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_link_purpose_link_only()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Link Purpose (Link Only) Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check2_4_10_SectionHeadings")
def check_section_headings(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 2.4.10 Section Headings (Level AAA)
    Section headings are used to organize the content.
    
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
    
    checker = NavigableChecker(html_content, url)
    issues = checker.check_section_headings()
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.4 Section Headings Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Analyze2_4_Accessibility")
def analyze_navigable_accessibility(source=None, html_content: str = "", url: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze navigable accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        
    Returns:
        Dictionary with results for each WCAG 2.1 navigable accessibility criterion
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
    
    checker = NavigableChecker(html_content, url)
    return checker.run_all_checks()

@keyword("Generate2_4_Report")
def generate_navigable_accessibility_report(source=None, html_content: str = "", url: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable navigable accessibility report.
    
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
    
    checker = NavigableChecker(html_content, url)
    return checker.generate_report(include_html)

@keyword("VerifyGuideline2_4_ComplianceA")
def check_navigable_accessibility_level_a(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A navigable requirements.
    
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
    
    checker = NavigableChecker(html_content, url)
    results = checker.run_all_checks()
    
    # Filter results to only include Level A criteria
    level_a_criteria = ['2.4.1_Bypass_Blocks', '2.4.2_Page_Titled', '2.4.4_Link_Purpose_In_Context']
    filtered_results = {k: v for k, v in results.items() if k in level_a_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Navigable Issues Found")
        print("==============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '2.4.1_Bypass_Blocks': "https://www.w3.org/WAI/WCAG21/Understanding/bypass-blocks.html",
            '2.4.2_Page_Titled': "https://www.w3.org/WAI/WCAG21/Understanding/page-titled.html",
            '2.4.4_Link_Purpose_In_Context': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-in-context.html"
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
    
    # Check compliance for each criterion
    compliance = {}
    for criterion in level_a_criteria:
        compliance[criterion] = len(filtered_results.get(criterion, [])) == 0
    
    # Add overall pass/fail status
    compliance['overall_pass'] = all(compliance.values())
    
    return compliance

@keyword("VerifyGuideline2_4_ComplianceAA")
def check_navigable_accessibility_level_aa(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA navigable requirements.
    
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
    
    checker = NavigableChecker(html_content, url)
    results = checker.run_all_checks()
    
    # Filter results to include Level A and AA criteria
    level_aa_criteria = [
        '2.4.1_Bypass_Blocks', '2.4.2_Page_Titled', '2.4.4_Link_Purpose_In_Context',
        '2.4.5_Multiple_Ways', '2.4.6_Headings_And_Labels', '2.4.7_Focus_Visible'
    ]
    filtered_results = {k: v for k, v in results.items() if k in level_aa_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Navigable Issues Found")
        print("==============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '2.4.1_Bypass_Blocks': "https://www.w3.org/WAI/WCAG21/Understanding/bypass-blocks.html",
            '2.4.2_Page_Titled': "https://www.w3.org/WAI/WCAG21/Understanding/page-titled.html",
            '2.4.4_Link_Purpose_In_Context': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-in-context.html",
            '2.4.5_Multiple_Ways': "https://www.w3.org/WAI/WCAG21/Understanding/multiple-ways.html",
            '2.4.6_Headings_And_Labels': "https://www.w3.org/WAI/WCAG21/Understanding/headings-and-labels.html",
            '2.4.7_Focus_Visible': "https://www.w3.org/WAI/WCAG21/Understanding/focus-visible.html"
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
    
    # Check compliance for each criterion
    compliance = {}
    for criterion in level_aa_criteria:
        compliance[criterion] = len(filtered_results.get(criterion, [])) == 0
    
    # Add overall pass/fail status
    compliance['overall_pass'] = all(compliance.values())
    
    return compliance

@keyword("VerifyGuideline2_4_ComplianceAAA")
def check_navigable_accessibility_level_aaa(source=None, html_content: str = "", url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA navigable requirements.
    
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
    
    checker = NavigableChecker(html_content, url)
    results = checker.run_all_checks()
    
    # Count total issues
    total_issues = sum(len(issues) for issues in results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Navigable Issues Found")
        print("==============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '2.4.1_Bypass_Blocks': "https://www.w3.org/WAI/WCAG21/Understanding/bypass-blocks.html",
            '2.4.2_Page_Titled': "https://www.w3.org/WAI/WCAG21/Understanding/page-titled.html",
            '2.4.4_Link_Purpose_In_Context': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-in-context.html",
            '2.4.5_Multiple_Ways': "https://www.w3.org/WAI/WCAG21/Understanding/multiple-ways.html",
            '2.4.6_Headings_And_Labels': "https://www.w3.org/WAI/WCAG21/Understanding/headings-and-labels.html",
            '2.4.7_Focus_Visible': "https://www.w3.org/WAI/WCAG21/Understanding/focus-visible.html",
            '2.4.8_Location': "https://www.w3.org/WAI/WCAG21/Understanding/location.html",
            '2.4.9_Link_Purpose_Link_Only': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-link-only.html",
            '2.4.10_Section_Headings': "https://www.w3.org/WAI/WCAG21/Understanding/section-headings.html"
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
    
    # Check compliance for each criterion
    compliance = {}
    for criterion in results.keys():
        compliance[criterion] = len(results.get(criterion, [])) == 0
    
    # Add overall pass/fail status
    compliance['overall_pass'] = all(compliance.values())
    
    return compliance

class NavigableChecker:
    """Analyzes web content for compliance with WCAG 2.1 navigable requirements."""
    
    def __init__(self, html_content: str = "", url: str = ""):
        """
        Initialize the NavigableChecker.
        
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
        
    def check_bypass_blocks(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.1 Bypass Blocks (Level A)
        A mechanism is available to bypass blocks of content that are repeated on multiple web pages.
        
        Returns:
            List of issues found
        """
        issues = []
        
        # Check for elements that typically cause keyboard accessibility issues
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for skip links
        skip_links = self.soup.select('a[href^="#"]:contains("skip"), a[href^="#"]:contains("Skip")')
        
        # Check for landmarks/regions
        landmarks = self.soup.select('[role="banner"], [role="navigation"], [role="main"], [role="complementary"], ' +
                                    '[role="contentinfo"], [role="search"], header, nav, main, aside, footer')
        
        # Check for headings structure for navigation
        headings = self.soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        if not skip_links and not landmarks and not headings:
            issues.append({
                'criterion': '2.4.1',
                'criterion_name': 'Bypass Blocks',
                'level': 'A',
                'element_info': 'Entire page',
                'issue': 'No bypass mechanism found (skip links, landmarks, or heading structure)',
                'recommendation': 'Add skip navigation links, ARIA landmarks, or proper heading structure'
            })
        else:
            # More detailed checks
            if not skip_links and len(self.soup.select('nav, [role="navigation"]')) > 0:
                issues.append({
                    'criterion': '2.4.1',
                    'criterion_name': 'Bypass Blocks',
                    'level': 'A',
                    'element_info': str(self.soup.select('nav, [role="navigation"]')[0])[:100] + ('...' if len(str(self.soup.select('nav, [role="navigation"]')[0])) > 100 else ''),
                    'issue': 'Navigation block without skip link',
                    'recommendation': 'Add skip navigation link at the beginning of the page'
                })
        
        return issues

    def check_page_titled(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.2 Page Titled (Level A)
        Web pages have titles that describe topic or purpose.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for title element
        title = self.soup.find('title')
        if not title:
            issues.append({
                'criterion': '2.4.2',
                'criterion_name': 'Page Titled',
                'level': 'A',
                'element_info': 'Missing title element',
                'issue': 'Page does not have a title element',
                'recommendation': 'Add a descriptive title element to the page'
            })
        elif not title.text.strip():
            issues.append({
                'criterion': '2.4.2',
                'criterion_name': 'Page Titled',
                'level': 'A',
                'element_info': f'<title>{title.text}</title>',
                'issue': 'Page has an empty title element',
                'recommendation': 'Add descriptive content to the title element'
            })
        elif len(title.text.strip()) < 5:
            issues.append({
                'criterion': '2.4.2',
                'criterion_name': 'Page Titled',
                'level': 'A',
                'element_info': f'<title>{title.text}</title>',
                'issue': 'Page has a very short title that may not be descriptive',
                'recommendation': 'Make title more descriptive of page content/purpose'
            })
        elif title.text.strip().lower() in ['untitled', 'untitled document', 'untitled page', 'new page', 'page title']:
            issues.append({
                'criterion': '2.4.2',
                'criterion_name': 'Page Titled',
                'level': 'A',
                'element_info': f'<title>{title.text}</title>',
                'issue': 'Page has a generic/default title',
                'recommendation': 'Replace with a specific, descriptive title'
            })
        
        return issues

    def check_link_purpose_in_context(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.4 Link Purpose (In Context) (Level A)
        The purpose of each link can be determined from the link text alone
        or from the link text together with its programmatically determined link context.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for links with non-descriptive text
        problematic_links = []
        generic_link_texts = ['click here', 'click', 'here', 'this link', 'this page', 'more', 'read more', 
                             'details', 'link', 'this', 'go', 'go to', 'view', 'view more']
        
        for link in self.soup.find_all('a', href=True):
            link_text = link.get_text().strip().lower()
            
            # Skip links with images (may have alt text)
            if link.find('img'):
                continue
                
            # Check for generic or empty link text
            if not link_text or link_text in generic_link_texts:
                # Check if there's additional context (title, aria-label)
                has_context = (link.has_attr('title') and link['title'].strip()) or \
                             (link.has_attr('aria-label') and link['aria-label'].strip()) or \
                             (link.has_attr('aria-labelledby'))
                
                if not has_context:
                    problematic_links.append({
                        'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                        'text': link_text or '(empty)',
                        'reason': 'Generic or empty link text without additional context'
                    })
            
            # Check for links that are just URLs
            elif link_text.startswith('http://') or link_text.startswith('https://') or link_text.startswith('www.'):
                problematic_links.append({
                    'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                    'text': link_text,
                    'reason': 'Link text is a URL'
                })
        
        # Add issues for problematic links
        for link in problematic_links:
            issues.append({
                'criterion': '2.4.4',
                'criterion_name': 'Link Purpose (In Context)',
                'level': 'A',
                'element_info': link['element'],
                'issue': f'Non-descriptive link text: "{link["text"]}" - {link["reason"]}',
                'recommendation': 'Use descriptive link text that indicates purpose, or add title/aria-label attributes'
            })
        
        return issues

    def check_multiple_ways(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.5 Multiple Ways (Level AA)
        More than one way is available to locate a web page within a set of web pages
        except where the Web Page is the result of, or a step in, a process.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for navigation mechanisms
        has_site_search = bool(self.soup.select('input[type="search"], [role="search"], form:has(input[type="text"]):contains("search")'))
        has_sitemap = bool(self.soup.find(string=re.compile(r'site\s*map', re.IGNORECASE)) or 
                        self.soup.find('a', href=re.compile(r'sitemap', re.IGNORECASE)))
        has_nav_menu = bool(self.soup.select('nav, [role="navigation"]'))
        has_toc = bool(self.soup.select('.toc, #toc, [role="directory"]') or 
                    self.soup.find(string=re.compile(r'table\s*of\s*contents', re.IGNORECASE)))
        has_breadcrumbs = bool(self.soup.select('[aria-label="breadcrumb"], .breadcrumb, .breadcrumbs') or 
                             self.soup.find('nav', class_=re.compile(r'breadcrumb', re.IGNORECASE)))
        has_all_pages_link = bool(self.soup.find('a', string=re.compile(r'all\s*pages', re.IGNORECASE)))
        
        # Count available navigation mechanisms
        nav_methods = [has_site_search, has_sitemap, has_nav_menu, has_toc, has_breadcrumbs, has_all_pages_link]
        nav_count = sum(1 for method in nav_methods if method)
        
        if nav_count < 2:
            issues.append({
                'criterion': '2.4.5',
                'criterion_name': 'Multiple Ways',
                'level': 'AA',
                'element_info': 'Entire page',
                'issue': f'Found only {nav_count} navigation mechanism(s). At least 2 are required.',
                'recommendation': 'Add additional navigation methods such as search, site map, table of contents, or breadcrumbs'
            })
        
        return issues

    def check_headings_and_labels(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.6 Headings and Labels (Level AA)
        Headings and labels describe topic or purpose.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for empty or non-descriptive headings
        for heading in self.soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']):
            heading_text = heading.get_text().strip()
            
            if not heading_text:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(heading)[:100] + ('...' if len(str(heading)) > 100 else ''),
                    'issue': f'Empty {heading.name} heading',
                    'recommendation': 'Add descriptive text to the heading'
                })
            elif heading_text.lower() in ['untitled', 'section', 'heading', 'title'] or len(heading_text) <= 2:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(heading)[:100] + ('...' if len(str(heading)) > 100 else ''),
                    'issue': f'Non-descriptive {heading.name} heading: "{heading_text}"',
                    'recommendation': 'Replace with descriptive heading that indicates the topic or purpose'
                })
        
        # Check for non-descriptive form labels
        for label in self.soup.find_all('label'):
            label_text = label.get_text().strip()
            
            if not label_text:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(label)[:100] + ('...' if len(str(label)) > 100 else ''),
                    'issue': 'Empty form label',
                    'recommendation': 'Add descriptive text to the label'
                })
            elif label_text.lower() in ['input', 'select', 'checkbox', 'radio', 'button', 'submit'] or len(label_text) <= 2:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(label)[:100] + ('...' if len(str(label)) > 100 else ''),
                    'issue': f'Non-descriptive form label: "{label_text}"',
                    'recommendation': 'Replace with descriptive label that indicates the purpose of the form control'
                })
        
        # Check for ARIA labels
        for element in self.soup.select('[aria-label]'):
            aria_label = element.get('aria-label', '').strip()
            
            if not aria_label:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Empty aria-label attribute',
                    'recommendation': 'Add descriptive text to the aria-label attribute'
                })
            elif len(aria_label) <= 2:
                issues.append({
                    'criterion': '2.4.6',
                    'criterion_name': 'Headings and Labels',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Very short aria-label: "{aria_label}"',
                    'recommendation': 'Replace with more descriptive aria-label'
                })
        
        return issues

    def check_focus_visible(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.7 Focus Visible (Level AA)
        Any keyboard operable user interface has a mode of operation
        where the keyboard focus indicator is visible.
        
        Returns:
            List of issues found (warning, as this requires human verification)
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for potential focus visibility issues
        
        # Look for CSS that might hide focus outlines
        for style in self.soup.find_all('style'):
            if style.string and re.search(r'(:focus\s*{\s*outline\s*:\s*none)|(:focus\s*{\s*outline\s*:\s*0)', style.string):
                issues.append({
                    'criterion': '2.4.7',
                    'criterion_name': 'Focus Visible',
                    'level': 'AA',
                    'element_info': 'CSS style',
                    'issue': 'CSS removes focus outline without providing alternative',
                    'recommendation': 'Avoid removing focus outlines or provide visible alternative focus indicators'
                })
        
        # Look for inline styles that might hide focus outlines
        elements_with_outline_none = self.soup.select('[style*="outline:none"], [style*="outline: none"], [style*="outline:0"], [style*="outline: 0"]')
        if elements_with_outline_none:
            issues.append({
                'criterion': '2.4.7',
                'criterion_name': 'Focus Visible',
                'level': 'AA',
                'element_info': f'{len(elements_with_outline_none)} elements with outline:none inline style',
                'issue': 'Inline styles remove focus outline without providing alternative',
                'recommendation': 'Avoid removing focus outlines or provide visible alternative focus indicators'
            })
        
        # General warning about focus visibility requiring manual testing
        issues.append({
            'criterion': '2.4.7',
            'criterion_name': 'Focus Visible',
            'level': 'AA',
            'element_info': 'Entire page',
            'issue': 'Focus visibility requires manual testing with keyboard navigation',
            'recommendation': 'Verify that focus indicators are visible for all interactive elements during keyboard navigation'
        })
        
        return issues

    def check_location(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.8 Location (Level AAA)
        Information about the user's location within a set of web pages is available.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for breadcrumb navigation
        has_breadcrumbs = bool(self.soup.select('[aria-label="breadcrumb"], .breadcrumb, .breadcrumbs') or 
                             self.soup.find('nav', class_=re.compile(r'breadcrumb', re.IGNORECASE)))
        
        # Check for "You are here" indicators
        has_you_are_here = bool(self.soup.find(string=re.compile(r'you\s*are\s*here', re.IGNORECASE)))
        
        # Check for highlighted current page in navigation
        has_highlighted_current = bool(self.soup.select('a.current, a.active, .current > a, .active > a, [aria-current="page"]'))
        
        # Check for page title matching a visible heading (indicating where user is)
        title_element = self.soup.find('title')
        title_text = title_element.get_text().strip() if title_element else ''
        title_parts = title_text.split('|') if title_text else []
        main_title = title_parts[0].strip() if title_parts else ''
        
        h1_element = self.soup.find('h1')
        h1_text = h1_element.get_text().strip() if h1_element else ''
        
        has_matching_h1 = bool(main_title and h1_text and (
            main_title in h1_text or h1_text in main_title
        ))
        
        # Count location indicators
        location_indicators = [has_breadcrumbs, has_you_are_here, has_highlighted_current, has_matching_h1]
        location_count = sum(1 for indicator in location_indicators if indicator)
        
        if location_count == 0:
            issues.append({
                'criterion': '2.4.8',
                'criterion_name': 'Location',
                'level': 'AAA',
                'element_info': 'Entire page',
                'issue': 'No location indicators found',
                'recommendation': 'Add breadcrumb navigation, "You are here" indicators, or highlight current page in navigation'
            })
        
        return issues

    def check_link_purpose_link_only(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.9 Link Purpose (Link Only) (Level AAA)
        A mechanism is available to allow the purpose of each link to be identified from link text alone.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # This is a stricter version of 2.4.4
        problematic_links = []
        
        for link in self.soup.find_all('a', href=True):
            link_text = link.get_text().strip()
            
            # Skip links with images (may have alt text)
            if link.find('img'):
                continue
            
            # Check if the link text is descriptive on its own
            if not link_text:
                problematic_links.append({
                    'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                    'text': '(empty)',
                    'reason': 'Empty link text'
                })
            elif len(link_text) <= 4:
                problematic_links.append({
                    'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                    'text': link_text,
                    'reason': 'Very short link text'
                })
            elif link_text.lower() in ['click here', 'click', 'here', 'this link', 'link', 'more', 'read more', 
                                     'details', 'this', 'go', 'view', 'download', 'this page']:
                problematic_links.append({
                    'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                    'text': link_text,
                    'reason': 'Non-descriptive link text'
                })
            elif link_text.startswith('http://') or link_text.startswith('https://') or link_text.startswith('www.'):
                problematic_links.append({
                    'element': str(link)[:100] + ('...' if len(str(link)) > 100 else ''),
                    'text': link_text,
                    'reason': 'Link text is a URL'
                })
        
        # Add issues for problematic links
        for link in problematic_links:
            issues.append({
                'criterion': '2.4.9',
                'criterion_name': 'Link Purpose (Link Only)',
                'level': 'AAA',
                'element_info': link['element'],
                'issue': f'Link text not descriptive on its own: "{link["text"]}" - {link["reason"]}',
                'recommendation': 'Modify link text to be descriptive and self-explanatory, avoiding generic terms'
            })
        
        return issues

    def check_section_headings(self) -> List[Dict[str, Any]]:
        """
        Check SC 2.4.10 Section Headings (Level AAA)
        Section headings are used to organize the content.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Count all headings
        headings = self.soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        
        # Check if there are any sections without headings
        sections = self.soup.find_all(['section', 'article', 'aside', 'nav', 'div[role="region"]'])
        sections_without_headings = []
        
        for section in sections:
            # Skip small divs that might not be real sections
            if section.name == 'div' and len(section.get_text().strip()) < 100:
                continue
                
            has_heading = bool(section.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']))
            has_aria_heading = bool(section.find(attrs={'role': 'heading'}))
            
            if not (has_heading or has_aria_heading) and len(section.get_text().strip()) > 200:
                sections_without_headings.append(section)
        
        # Check for proper heading hierarchy
        heading_levels = [int(h.name[1]) for h in headings]
        hierarchy_issues = []
        
        if heading_levels:
            prev_level = heading_levels[0]
            for i, level in enumerate(heading_levels[1:], 1):
                # Check for skipped heading levels (e.g., h2 followed by h4)
                if level - prev_level > 1:
                    hierarchy_issues.append({
                        'element_info': str(headings[i])[:100] + ('...' if len(str(headings[i])) > 100 else ''),
                        'issue': f'Skipped heading level: {headings[i-1].name} followed by {headings[i].name}'
                    })
                prev_level = level
        
        # Add issues
        if len(headings) == 0:
            issues.append({
                'criterion': '2.4.10',
                'criterion_name': 'Section Headings',
                'level': 'AAA',
                'element_info': 'Entire page',
                'issue': 'No headings found on page',
                'recommendation': 'Add descriptive headings to organize content sections'
            })
        
        for section in sections_without_headings:
            issues.append({
                'criterion': '2.4.10',
                'criterion_name': 'Section Headings',
                'level': 'AAA',
                'element_info': str(section)[:100] + ('...' if len(str(section)) > 100 else ''),
                'issue': f'Section without heading',
                'recommendation': 'Add appropriate heading elements to each significant section'
            })
        
        for issue in hierarchy_issues:
            issues.append({
                'criterion': '2.4.10',
                'criterion_name': 'Section Headings',
                'level': 'AAA',
                'element_info': issue['element_info'],
                'issue': issue['issue'],
                'recommendation': 'Maintain a logical heading hierarchy without skipping levels'
            })
        
        return issues
        
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all navigable checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '2.4.1_Bypass_Blocks': self.check_bypass_blocks(),
            '2.4.2_Page_Titled': self.check_page_titled(),
            '2.4.4_Link_Purpose_In_Context': self.check_link_purpose_in_context(),
            '2.4.5_Multiple_Ways': self.check_multiple_ways(),
            '2.4.6_Headings_And_Labels': self.check_headings_and_labels(),
            '2.4.7_Focus_Visible': self.check_focus_visible(),
            '2.4.8_Location': self.check_location(),
            '2.4.9_Link_Purpose_Link_Only': self.check_link_purpose_link_only(),
            '2.4.10_Section_Headings': self.check_section_headings()
        }
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG navigable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['2.4.1_Bypass_Blocks', '2.4.2_Page_Titled', '2.4.4_Link_Purpose_In_Context'],
            'AA': ['2.4.1_Bypass_Blocks', '2.4.2_Page_Titled', '2.4.4_Link_Purpose_In_Context',
                  '2.4.5_Multiple_Ways', '2.4.6_Headings_And_Labels', '2.4.7_Focus_Visible'],
            'AAA': ['2.4.1_Bypass_Blocks', '2.4.2_Page_Titled', '2.4.4_Link_Purpose_In_Context',
                   '2.4.5_Multiple_Ways', '2.4.6_Headings_And_Labels', '2.4.7_Focus_Visible', '2.4.8_Location',
                   '2.4.9_Link_Purpose_Link_Only', '2.4.10_Section_Headings']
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
        Generate a human-readable report of all navigable accessibility issues.
        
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
            report = f"<h1>Navigable Accessibility Report</h1>\n"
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
            report = "Navigable Accessibility Report\n"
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
        Generate a report of compliance with WCAG navigable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Navigable Accessibility Level {level} Compliance Report\n"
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
            '2.4.1_Bypass_Blocks': "https://www.w3.org/WAI/WCAG21/Understanding/bypass-blocks.html",
            '2.4.2_Page_Titled': "https://www.w3.org/WAI/WCAG21/Understanding/page-titled.html",
            '2.4.4_Link_Purpose_In_Context': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-in-context.html",
            '2.4.5_Multiple_Ways': "https://www.w3.org/WAI/WCAG21/Understanding/multiple-ways.html",
            '2.4.6_Headings_And_Labels': "https://www.w3.org/WAI/WCAG21/Understanding/headings-and-labels.html",
            '2.4.7_Focus_Visible': "https://www.w3.org/WAI/WCAG21/Understanding/focus-visible.html",
            '2.4.8_Location': "https://www.w3.org/WAI/WCAG21/Understanding/location.html",
            '2.4.9_Link_Purpose_Link_Only': "https://www.w3.org/WAI/WCAG21/Understanding/link-purpose-link-only.html",
            '2.4.10_Section_Headings': "https://www.w3.org/WAI/WCAG21/Understanding/section-headings.html"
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
            report += "Note: Several criteria in the Navigable guideline require manual testing to fully verify compliance.\n"
            
        return report

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze navigable accessibility of HTML content.')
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
            report = generate_navigable_accessibility_compliance_report(source=source, level=args.level)
        else:
            report = generate_navigable_accessibility_report(source=source, include_html=args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)