#!/usr/bin/env python3
"""
input_assistance.py - Module for analyzing input assistance requirements in WCAG 2.1

This module provides functionality to evaluate web content against the input assistance
success criteria defined in WCAG 2.1 Guideline 3.3, including:
- 3.3.1: Error Identification (Level A)
- 3.3.2: Labels or Instructions (Level A)
- 3.3.3: Error Suggestion (Level AA)
- 3.3.4: Error Prevention (Legal, Financial, Data) (Level AA)
- 3.3.5: Help (Level AAA)
- 3.3.6: Error Prevention (All) (Level AAA)

It also provides Robot Framework keywords to test compliance at A, AA, and AAA levels.
"""

import re
import logging
import sys
import os
import json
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
    from RoboWCAG.utils.element_finder import find_form_controls, find_unlabeled_form_controls
    from RoboWCAG.utils.attribute_validator import validate_form_labels
    from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    from RoboWCAG.utils.api_validator import validate_api_key, get_api_key, check_api_key
    
    # Set up WCAG logger
    logger = get_wcag_logger("input_assistance", console_output=True)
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

@keyword("Check3_3_1_ErrorIdentification")
def check_error_identification(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#
    
    Check SC 3.3.1 Error Identification (Level A)
    If an input error is automatically detected, the item that is in error is identified
    and the error is described to the user in text.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services (for deeper error analysis)
        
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    return checker.check_error_identification()

@keyword("Check3_3_2_LabelsOrInstructions")
def check_labels_or_instructions(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.3.2 Labels or Instructions (Level A)
    Labels or instructions are provided when content requires user input.
    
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
    
    checker = InputAssistanceChecker(html_content, url)
    return checker.check_labels_or_instructions()

@keyword("Check3_3_3_ErrorSuggestion")
def check_error_suggestion(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#
    
    Check SC 3.3.3 Error Suggestion (Level AA)
    If an input error is automatically detected and suggestions for correction are known,
    then the suggestions are provided to the user, unless it would jeopardize
    the security or purpose of the content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services (for analyzing error suggestion quality)
        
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    return checker.check_error_suggestion()

@keyword("Check3_3_4_ErrorPreventionLegal")
def check_error_prevention_legal(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.3.4 Error Prevention (Legal, Financial, Data) (Level AA)
    For web pages that cause legal commitments or financial transactions,
    or that modify or delete user-controllable data, at least one of these is true:
    - Submissions are reversible
    - Data entered is checked for errors and user can correct them
    - A confirmation is available before final submission
    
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
    
    checker = InputAssistanceChecker(html_content, url)
    return checker.check_error_prevention_legal()

@keyword("Check3_3_5_Help")
def check_help(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.3.5 Help (Level AAA)
    Context-sensitive help is available.
    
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
    
    checker = InputAssistanceChecker(html_content, url)
    return checker.check_help()

@keyword("Check3_3_6_ErrorPreventionAll")
def check_error_prevention_all(source=None, html_content: str = "", url: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.3.6 Error Prevention (All) (Level AAA)
    For web pages that require the user to submit information, at least one of these is true:
    - Submissions are reversible
    - Data entered is checked for errors and user can correct them
    - A confirmation is available before final submission
    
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
    
    checker = InputAssistanceChecker(html_content, url)
    return checker.check_error_prevention_all()

@keyword("Analyze3_3_Accessibility")
def analyze_input_assistance_accessibility(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze input assistance accessibility of provided HTML content.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
    Returns:
        Dictionary with results for each WCAG 2.1 input assistance criterion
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    return checker.run_all_checks()

@keyword("Generate3_3_Report")
def generate_input_assistance_report(source=None, html_content: str = "", url: str = "", api_key: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable input assistance accessibility report.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    return checker.generate_report(include_html)

@keyword("VerifyGuideline3_3_ComplianceA")
def check_input_assistance_level_a(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level A input assistance requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('A')
    results = checker.run_all_checks()
    
    # Filter results to only include Level A criteria
    level_a_criteria = ['3.3.1_Error_Identification', '3.3.2_Labels_or_Instructions']
    filtered_results = {k: v for k, v in results.items() if k in level_a_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Input Assistance Issues Found (Level A)")
        print("============================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.3.1_Error_Identification': "https://www.w3.org/WAI/WCAG21/Understanding/error-identification.html",
            '3.3.2_Labels_or_Instructions': "https://www.w3.org/WAI/WCAG21/Understanding/labels-or-instructions.html"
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
        print("\nNo WCAG 2.1 Level A input assistance issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('A')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline3_3_ComplianceAA")
def check_input_assistance_level_aa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA input assistance requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AA')
    results = checker.run_all_checks()
    
    # Filter results to include Level A and AA criteria
    level_aa_criteria = [
        '3.3.1_Error_Identification', '3.3.2_Labels_or_Instructions',
        '3.3.3_Error_Suggestion', '3.3.4_Error_Prevention_Legal'
    ]
    filtered_results = {k: v for k, v in results.items() if k in level_aa_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Input Assistance Issues Found (Level AA)")
        print("=============================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.3.1_Error_Identification': "https://www.w3.org/WAI/WCAG21/Understanding/error-identification.html",
            '3.3.2_Labels_or_Instructions': "https://www.w3.org/WAI/WCAG21/Understanding/labels-or-instructions.html",
            '3.3.3_Error_Suggestion': "https://www.w3.org/WAI/WCAG21/Understanding/error-suggestion.html",
            '3.3.4_Error_Prevention_Legal': "https://www.w3.org/WAI/WCAG21/Understanding/error-prevention-legal-financial-data.html"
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
        print("\nNo WCAG 2.1 Level AA input assistance issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AA')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline3_3_ComplianceAAA")
def check_input_assistance_level_aaa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA input assistance requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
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
    
    checker = InputAssistanceChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AAA')
    results = checker.run_all_checks()
    
    # Count total issues
    total_issues = sum(len(issues) for issues in results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Input Assistance Issues Found (Level AAA)")
        print("==============================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.3.1_Error_Identification': "https://www.w3.org/WAI/WCAG21/Understanding/error-identification.html",
            '3.3.2_Labels_or_Instructions': "https://www.w3.org/WAI/WCAG21/Understanding/labels-or-instructions.html",
            '3.3.3_Error_Suggestion': "https://www.w3.org/WAI/WCAG21/Understanding/error-suggestion.html",
            '3.3.4_Error_Prevention_Legal': "https://www.w3.org/WAI/WCAG21/Understanding/error-prevention-legal-financial-data.html",
            '3.3.5_Help': "https://www.w3.org/WAI/WCAG21/Understanding/help.html",
            '3.3.6_Error_Prevention_All': "https://www.w3.org/WAI/WCAG21/Understanding/error-prevention-all.html"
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
        
        # Add a summary of issues by criterion
        print("\nSummary of Issues by Criterion:")
        print("-------------------------------")
        for criterion, issues in results.items():
            if issues:
                criterion_name = criterion.replace('_', ' ')
                print(f"{criterion_name}: {len(issues)} issues")
        print(f"\nTotal: {total_issues} issues\n")
    else:
        print("\nNo WCAG 2.1 Level AAA input assistance issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AAA')
    return {**compliance, 'report': report}

class InputAssistanceChecker:
    """Analyzes web content for compliance with WCAG 2.1 input assistance requirements."""
    
    def __init__(self, html_content: str = "", url: str = "", api_key: str = ""):
        """
        Initialize the InputAssistanceChecker.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (for reference)
            api_key: Optional API key for Claude AI services
        """
        self.html_content = html_content
        self.url = url
        self.api_key = api_key
        self.soup = BeautifulSoup(html_content, 'html.parser') if html_content else None
        self.issues = []
        
        # Claude API endpoint (placeholder - would be set to the actual endpoint)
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
        
    def call_claude_api(self, prompt: str, criterion: str) -> Dict[str, Any]:
        """
        Call Claude API to analyze content for accessibility issues.
        
        Args:
            prompt: The prompt to send to Claude
            criterion: The WCAG criterion being checked
            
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
                        "content": prompt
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
            
    def check_error_identification(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.1 Error Identification (Level A)
        If an input error is automatically detected, the item that is in error is identified
        and the error is described to the user in text.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Find potential error messages
        error_messages = self._find_error_messages()
        
        # If no error messages found, look for form controls that might need error messages
        if not error_messages:
            # Check forms for potential validation but no error messaging
            forms = self.soup.find_all('form')
            for form in forms:
                required_inputs = form.select('input[required], select[required], textarea[required]')
                if required_inputs:
                    has_validation_without_errors = True
                    
                    # Check if there's any error container or ARIA live region 
                    error_containers = form.select('[role="alert"], [aria-live], .error, .errors, #error, #errors, [class*="error"]')
                    if error_containers:
                        has_validation_without_errors = False
                    
                    if has_validation_without_errors:
                        issues.append({
                            'criterion': '3.3.1',
                            'criterion_name': 'Error Identification',
                            'level': 'A',
                            'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                            'issue': 'Form has required fields but may lack error identification mechanism',
                            'recommendation': 'Ensure errors are clearly identified with text and associated with specific form fields'
                        })
            
            return issues
        
        # Analyze error messages
        for error in error_messages:
            error_element = error['element']
            error_text = error['text']
            
            # Check if the error message is descriptive enough
            if len(error_text) < 5:
                issues.append({
                    'criterion': '3.3.1',
                    'criterion_name': 'Error Identification',
                    'level': 'A',
                    'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                    'issue': f'Very short error message: "{error_text}"',
                    'recommendation': 'Provide descriptive error messages that clearly explain the issue'
                })
                continue
            
            # Check if error is associated with a specific form control
            if not error.get('associated_input'):
                issues.append({
                    'criterion': '3.3.1',
                    'criterion_name': 'Error Identification',
                    'level': 'A',
                    'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                    'issue': 'Error message not clearly associated with a specific form control',
                    'recommendation': 'Associate error messages with specific form controls using aria-describedby, aria-errormessage, or position them adjacent to inputs'
                })
            
            # Check if the error message actually explains the error
            if self.api_key:
                # Use Claude API to analyze error message quality
                error_text_analysis = self._analyze_error_message(error_text)
                
                if error_text_analysis.get('is_descriptive') is False:
                    issues.append({
                        'criterion': '3.3.1',
                        'criterion_name': 'Error Identification',
                        'level': 'A',
                        'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                        'issue': f'Error message not sufficiently descriptive: "{error_text}"',
                        'recommendation': error_text_analysis.get('recommendation', 'Make error message more descriptive')
                    })
            else:
                # Fallback analysis without API
                generic_error_phrases = ['error', 'invalid', 'incorrect', 'wrong', 'failed']
                if any(phrase == error_text.lower() for phrase in generic_error_phrases):
                    issues.append({
                        'criterion': '3.3.1',
                        'criterion_name': 'Error Identification',
                        'level': 'A',
                        'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                        'issue': f'Generic error message: "{error_text}"',
                        'recommendation': 'Provide specific error messages that explain what is wrong and how to fix it'
                    })
        
        return issues
        
    def check_labels_or_instructions(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.2 Labels or Instructions (Level A)
        Labels or instructions are provided when content requires user input.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Find all form controls
        form_controls = []
        if 'find_form_controls' in globals():
            form_controls = find_form_controls(self.soup)
        else:
            # Fallback if utility function is not available
            form_controls = self.soup.select('input:not([type="hidden"]), select, textarea, button, [role="checkbox"], [role="radio"], [role="textbox"]')
        
        # Find all unlabeled form controls
        unlabeled_controls = []
        if 'find_unlabeled_form_controls' in globals():
            unlabeled_controls = find_unlabeled_form_controls(self.soup)
        else:
            # Fallback implementation
            for control in form_controls:
                # Skip submit/reset/button/hidden/image types as they have implicit labels
                if control.name == 'input' and control.get('type', '').lower() in ['submit', 'reset', 'button', 'hidden', 'image']:
                    continue
                
                # Check for label association
                has_label = False
                input_id = control.get('id', '')
                if input_id:
                    label = self.soup.find('label', attrs={'for': input_id})
                    if label and label.get_text().strip():
                        has_label = True
                
                # Check for wrapping label
                if not has_label:
                    parent_label = control.find_parent('label')
                    if parent_label and parent_label.get_text().strip():
                        has_label = True
                
                # Check for aria-label or aria-labelledby
                has_aria_label = control.has_attr('aria-label') and bool(control['aria-label'].strip())
                has_aria_labelledby = control.has_attr('aria-labelledby') and bool(control['aria-labelledby'].strip())
                
                # Check for placeholder (not sufficient alone, but check separately)
                has_placeholder = control.has_attr('placeholder') and bool(control['placeholder'].strip())
                
                # Add to list if no proper label is found
                if not (has_label or has_aria_label or has_aria_labelledby):
                    unlabeled_controls.append({
                        'element': control,
                        'has_placeholder': has_placeholder
                    })
        
        # Add issues for each unlabeled control
        for control in unlabeled_controls:
            element = control['element'] if isinstance(control, dict) else control
            has_placeholder = control.get('has_placeholder', False) if isinstance(control, dict) else element.has_attr('placeholder')
            
            if has_placeholder:
                issues.append({
                    'criterion': '3.3.2',
                    'criterion_name': 'Labels or Instructions',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Form control has placeholder but no label',
                    'recommendation': 'Add a label element or aria-label attribute; placeholders alone are not sufficient as they disappear when users start typing'
                })
            else:
                issues.append({
                    'criterion': '3.3.2',
                    'criterion_name': 'Labels or Instructions',
                    'level': 'A',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': 'Form control has no label or instructions',
                    'recommendation': 'Add a proper label using <label>, aria-label, or aria-labelledby'
                })
        
        # Check for instructions near forms
        forms = self.soup.find_all('form')
        for form in forms:
            # Check for form elements that typically need instructions
            password_fields = form.find_all('input', {'type': 'password'})
            date_fields = form.find_all('input', {'type': ['date', 'datetime-local', 'month', 'week']})
            number_fields = form.find_all('input', {'type': 'number'})
            required_fields = form.select('[required]')
            
            fields_needing_instructions = {
                'password': password_fields,
                'date': date_fields,
                'number': number_fields,
                'required': required_fields
            }
            
            # Look for instructions near the form
            potential_instructions = []
            
            # Check for legend elements (for fieldsets)
            legends = form.find_all('legend')
            for legend in legends:
                potential_instructions.append(legend.get_text().strip())
            
            # Check for text nodes directly in the form or in p/div elements
            paragraphs = form.find_all(['p', 'div', 'span'])
            for p in paragraphs:
                if p.get_text().strip() and not p.find('input'):
                    potential_instructions.append(p.get_text().strip())
            
            # Check for aria-describedby references
            for field_type, fields in fields_needing_instructions.items():
                for field in fields:
                    if field.has_attr('aria-describedby'):
                        describedby_id = field['aria-describedby']
                        described_element = self.soup.find(id=describedby_id)
                        if described_element:
                            potential_instructions.append(described_element.get_text().strip())
            
            # Check if there are sufficient instructions for each field type
            has_instructions = len(potential_instructions) > 0
                        
            if not has_instructions and any(len(fields) > 0 for fields in fields_needing_instructions.values()):
                fields_without_instructions = []
                for field_type, fields in fields_needing_instructions.items():
                    if fields:
                        fields_without_instructions.append(field_type)
                        
                issues.append({
                    'criterion': '3.3.2',
                    'criterion_name': 'Labels or Instructions',
                    'level': 'A',
                    'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                    'issue': f'Form may need instructions for: {", ".join(fields_without_instructions)}',
                    'recommendation': 'Add descriptive instructions explaining format requirements, constraints, or other important information for form fields'
                })
        
        return issues

    def check_error_suggestion(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.3 Error Suggestion (Level AA)
        If an input error is detected, suggestions for correction are provided,
        unless it would jeopardize security or purpose.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Find potential error messages
        error_messages = self._find_error_messages()
        
        # If no error messages found, we can't check for suggestions
        if not error_messages:
            return issues
        
        # Analyze error messages for suggestions
        for error in error_messages:
            error_element = error['element']
            error_text = error['text']
            
            # If using Claude API, analyze if the error provides correction suggestions
            if self.api_key:
                error_suggestion_analysis = self._analyze_error_suggestion(error_text)
                
                if error_suggestion_analysis.get('has_suggestion') is False:
                    issues.append({
                        'criterion': '3.3.3',
                        'criterion_name': 'Error Suggestion',
                        'level': 'AA',
                        'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                        'issue': f'Error message lacks correction suggestion: "{error_text}"',
                        'recommendation': error_suggestion_analysis.get('recommendation', 'Include specific suggestions for how to correct the error')
                    })
            else:
                # Fallback analysis without API
                # Basic heuristics to check for suggestion patterns in error text
                suggestion_phrases = ['should', 'try', 'please', 'must', 'needs to', 'example', 'format']
                suggestion_pattern = re.compile(r'(e\.g\.|example|format|try|should be|must be|please|instead|valid)')
                
                has_suggestion = any(phrase in error_text.lower() for phrase in suggestion_phrases) or suggestion_pattern.search(error_text.lower())
                
                if not has_suggestion and len(error_text) < 30:
                    issues.append({
                        'criterion': '3.3.3',
                        'criterion_name': 'Error Suggestion',
                        'level': 'AA',
                        'element_info': str(error_element)[:100] + ('...' if len(str(error_element)) > 100 else ''),
                        'issue': f'Error message likely lacks correction suggestion: "{error_text}"',
                        'recommendation': 'Include specific suggestions for how to correct the error, such as format requirements or valid input examples'
                    })
        
        return issues

    def check_error_prevention_legal(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.4 Error Prevention (Legal, Financial, Data) (Level AA)
        For web pages that cause legal commitments or financial transactions,
        or that modify or delete user-controllable data, at least one of these is true:
        - Submissions are reversible
        - Data entered is checked for errors and user can correct them
        - A confirmation is available before final submission
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check if page contains forms that appear to involve legal commitments,
        # financial transactions, or data modification
        
        # Look for forms with specific keywords in action, ID, or class
        legal_financial_forms = self.soup.select(
            'form[action*="checkout"], form[action*="payment"], form[action*="purchase"], ' +
            'form[action*="buy"], form[action*="order"], form[action*="submit"], form[action*="delete"], ' +
            'form[id*="checkout"], form[id*="payment"], form[id*="purchase"], ' +
            'form[id*="buy"], form[id*="order"], form[class*="checkout"], ' +
            'form[class*="payment"], form[class*="purchase"], form[class*="order"]'
        )
        
        # Also look for forms with specific input types
        credit_card_forms = self.soup.select('form:has(input[name*="credit"], input[name*="card"], input[name*="payment"])')
        
        # Combine all potentially sensitive forms
        sensitive_forms = list(set(legal_financial_forms + credit_card_forms))
        
        for form in sensitive_forms:
            # Check for error prevention mechanisms
            
            # 1. Check for confirmation mechanism
            has_confirmation = False
            confirmation_patterns = [
                # JavaScript confirm dialogs
                'confirm(', 'window.confirm(', 
                # Two-step forms with confirmation page
                'confirm', 'confirmation', 'verify', 'review', 
                # Hidden fields indicating a multi-step process
                'step', 'phase', 'stage'
            ]
            
            # Check form attributes and IDs
            form_attrs = str(form)
            if any(pattern in form_attrs for pattern in confirmation_patterns):
                has_confirmation = True
            
            # Check for scripts near the form that might contain confirmation logic
            nearby_scripts = form.find_all('script')
            for script in nearby_scripts:
                if script.string and any(pattern in script.string for pattern in confirmation_patterns):
                    has_confirmation = True
                    break
            
            # 2. Check for review mechanism
            has_review = False
            review_indicators = self.soup.select('#review, .review, [id*="review"], [class*="review"]')
            if review_indicators:
                has_review = True
            
            # 3. Check for data validation
            has_validation = False
            # Look for required attributes, pattern validation, or JS validation
            if form.select('[required], [pattern], [min], [max], [minlength], [maxlength]'):
                has_validation = True
            
            # Check for scripts that might contain validation
            for script in nearby_scripts:
                if script.string and ('validate' in script.string or 'validation' in script.string):
                    has_validation = True
                    break
            
            # If none of the mechanisms were found, report an issue
            if not (has_confirmation or has_review or has_validation):
                issues.append({
                    'criterion': '3.3.4',
                    'criterion_name': 'Error Prevention (Legal, Financial, Data)',
                    'level': 'AA',
                    'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                    'issue': 'Form appears to involve legal/financial transactions but lacks error prevention mechanisms',
                    'recommendation': 'Implement at least one of: data validation with error correction, confirmation step before submission, or ability to review and reverse submissions'
                })
        
        return issues

    def check_help(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.5 Help (Level AAA)
        Context-sensitive help is available.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Look for forms that might need help
        forms = self.soup.find_all('form')
        
        for form in forms:
            # Skip simple forms like search forms
            if len(form.find_all('input')) <= 1 and not form.find_all('select') and not form.find_all('textarea'):
                continue
                
            # Check for help mechanisms
            help_indicators = []
            
            # 1. Check for explicit help links
            help_links = form.select('a:contains("help"), a:contains("Help"), a:contains("?"), [aria-label*="help"], [title*="help"]')
            if help_links:
                help_indicators.append('Help links')
            
            # 2. Check for tooltips or hover help
            tooltips = form.select('[title], [data-tooltip], [role="tooltip"], .tooltip, [class*="tooltip"]')
            if tooltips:
                help_indicators.append('Tooltips')
            
            # 3. Check for additional descriptions
            descriptions = form.select('[aria-describedby]')
            if descriptions:
                help_indicators.append('Descriptions')
            
            # 4. Check for help text near inputs
            help_texts = []
            for input_elem in form.find_all(['input', 'select', 'textarea']):
                next_elem = input_elem.find_next_sibling()
                if next_elem and next_elem.name in ['small', 'span', 'div', 'p'] and len(next_elem.get_text().strip()) > 10:
                    help_texts.append(next_elem)
            
            if help_texts:
                help_indicators.append('Help text')
            
            # 5. Check for help icon
            help_icons = form.select('[class*="help-icon"], [class*="helpIcon"], [class*="icon-help"]')
            if help_icons:
                help_indicators.append('Help icons')
            
            # If no help indicators found, report an issue
            if not help_indicators:
                issues.append({
                    'criterion': '3.3.5',
                    'criterion_name': 'Help',
                    'level': 'AAA',
                    'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                    'issue': 'Form lacks context-sensitive help',
                    'recommendation': 'Add help mechanisms such as tooltips, help links, inline instructions, or descriptive examples'
                })
        
        return issues

    def check_error_prevention_all(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.3.6 Error Prevention (All) (Level AAA)
        For web pages that require the user to submit information, at least one of these is true:
        - Submissions are reversible
        - Data entered is checked for errors and user can correct them
        - A confirmation is available before final submission
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # This is similar to 3.3.4 but applies to all forms, not just legal/financial ones
        forms = self.soup.find_all('form')
        
        for form in forms:
            # Skip very simple forms (like search)
            inputs = form.find_all(['input', 'select', 'textarea'])
            if len(inputs) <= 1 and all(input_elem.get('type', '') in ['search', 'hidden'] for input_elem in inputs if input_elem.name == 'input'):
                continue
                
            # Check for error prevention mechanisms
            
            # 1. Check for confirmation mechanism
            has_confirmation = False
            confirmation_patterns = [
                # JavaScript confirm dialogs
                'confirm(', 'window.confirm(', 
                # Two-step forms with confirmation page
                'confirm', 'confirmation', 'verify', 'review', 
                # Hidden fields indicating a multi-step process
                'step', 'phase', 'stage'
            ]
            
            # Check form attributes and IDs
            form_attrs = str(form)
            if any(pattern in form_attrs for pattern in confirmation_patterns):
                has_confirmation = True
            
            # Check for scripts near the form that might contain confirmation logic
            nearby_scripts = form.find_all('script')
            for script in nearby_scripts:
                if script.string and any(pattern in script.string for pattern in confirmation_patterns):
                    has_confirmation = True
                    break
            
            # 2. Check for review mechanism
            has_review = False
            review_indicators = form.select('#review, .review, [id*="review"], [class*="review"]')
            if review_indicators:
                has_review = True
            
            # 3. Check for data validation
            has_validation = False
            # Look for required attributes, pattern validation, or JS validation
            if form.select('[required], [pattern], [min], [max], [minlength], [maxlength]'):
                has_validation = True
            
            # Check for scripts that might contain validation
            for script in nearby_scripts:
                if script.string and ('validate' in script.string or 'validation' in script.string):
                    has_validation = True
                    break
            
            # If none of the mechanisms were found, report an issue
            if not (has_confirmation or has_review or has_validation):
                issues.append({
                    'criterion': '3.3.6',
                    'criterion_name': 'Error Prevention (All)',
                    'level': 'AAA',
                    'element_info': str(form)[:100] + ('...' if len(str(form)) > 100 else ''),
                    'issue': 'Form lacks error prevention mechanisms',
                    'recommendation': 'Implement at least one of: data validation with error correction, confirmation step before submission, or ability to review and reverse submissions'
                })
        
        return issues
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all input assistance accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '3.3.1_Error_Identification': self.check_error_identification(),
            '3.3.2_Labels_or_Instructions': self.check_labels_or_instructions(),
            '3.3.3_Error_Suggestion': self.check_error_suggestion(),
            '3.3.4_Error_Prevention_Legal': self.check_error_prevention_legal(),
            '3.3.5_Help': self.check_help(),
            '3.3.6_Error_Prevention_All': self.check_error_prevention_all()
        }
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG input assistance accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['3.3.1_Error_Identification', '3.3.2_Labels_or_Instructions'],
            'AA': ['3.3.1_Error_Identification', '3.3.2_Labels_or_Instructions', '3.3.3_Error_Suggestion', '3.3.4_Error_Prevention_Legal'],
            'AAA': ['3.3.1_Error_Identification', '3.3.2_Labels_or_Instructions', '3.3.3_Error_Suggestion', '3.3.4_Error_Prevention_Legal',
                    '3.3.5_Help', '3.3.6_Error_Prevention_All']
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
        Generate a human-readable report of all input assistance accessibility issues.
        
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
            report = f"<h1>Input Assistance Accessibility Report</h1>\n"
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
            report = "Input Assistance Accessibility Report\n"
            report += "===================================\n\n"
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
        Generate a report of compliance with WCAG input assistance accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Input Assistance Accessibility Level {level} Compliance Report\n"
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
            '3.3.1_Error_Identification': "https://www.w3.org/WAI/WCAG21/Understanding/error-identification.html",
            '3.3.2_Labels_or_Instructions': "https://www.w3.org/WAI/WCAG21/Understanding/labels-or-instructions.html",
            '3.3.3_Error_Suggestion': "https://www.w3.org/WAI/WCAG21/Understanding/error-suggestion.html",
            '3.3.4_Error_Prevention_Legal': "https://www.w3.org/WAI/WCAG21/Understanding/error-prevention-legal-financial-data.html",
            '3.3.5_Help': "https://www.w3.org/WAI/WCAG21/Understanding/help.html",
            '3.3.6_Error_Prevention_All': "https://www.w3.org/WAI/WCAG21/Understanding/error-prevention-all.html"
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
            
        return report
    
    # Helper methods
    
    def _find_error_messages(self) -> List[Dict[str, Any]]:
        """
        Find potential error messages in the HTML.
        
        Returns:
            List of error message elements with their text and related info
        """
        error_messages = []
        
        if not self.soup:
            return error_messages
            
        # Common error message patterns
        error_classes = [
            'error', 'invalid', 'warning', 'alert', 'danger',
            'validation-error', 'field-error', 'error-message',
            'form-error'
        ]
        
        error_ids = [
            'error', 'errorMessage', 'validation-error', 'formError',
            'alert', 'warning'
        ]
        
        # Look for elements with error-related classes
        for error_class in error_classes:
            elements = self.soup.select(f'.{error_class}')
            for element in elements:
                # Skip empty elements
                if not element.get_text().strip():
                    continue
                    
                # Skip hidden elements
                if element.has_attr('hidden') or element.has_attr('style') and 'display: none' in element['style']:
                    continue
                    
                error_messages.append({
                    'element': element,
                    'text': element.get_text().strip(),
                    'associated_input': self._find_associated_input(element)
                })
        
        # Look for elements with error-related IDs
        for error_id in error_ids:
            elements = self.soup.select(f'#{error_id}')
            for element in elements:
                # Skip empty elements
                if not element.get_text().strip():
                    continue
                    
                # Skip hidden elements
                if element.has_attr('hidden') or element.has_attr('style') and 'display: none' in element['style']:
                    continue
                    
                error_messages.append({
                    'element': element,
                    'text': element.get_text().strip(),
                    'associated_input': self._find_associated_input(element)
                })
        
        # Look for elements with ARIA alert roles
        elements = self.soup.select('[role="alert"], [role="alertdialog"]')
        for element in elements:
            # Skip empty elements
            if not element.get_text().strip():
                continue
                
            # Skip hidden elements
            if element.has_attr('hidden') or element.has_attr('style') and 'display: none' in element['style']:
                continue
                
            error_messages.append({
                'element': element,
                'text': element.get_text().strip(),
                'associated_input': self._find_associated_input(element)
            })
        
        # Look for aria-errormessage attributes
        elements_with_errormessage = self.soup.select('[aria-errormessage]')
        for element in elements_with_errormessage:
            errormessage_id = element.get('aria-errormessage', '')
            if errormessage_id:
                error_element = self.soup.find(id=errormessage_id)
                if error_element and error_element.get_text().strip():
                    error_messages.append({
                        'element': error_element,
                        'text': error_element.get_text().strip(),
                        'associated_input': element
                    })
        
        # Look for aria-invalid attributes with error messages
        elements_with_invalid = self.soup.select('[aria-invalid="true"]')
        for element in elements_with_invalid:
            next_sibling = element.find_next_sibling()
            if next_sibling and next_sibling.get_text().strip():
                # Check if sibling looks like an error message
                sibling_text = next_sibling.get_text().strip().lower()
                if any(term in sibling_text for term in ['error', 'invalid', 'incorrect', 'required', 'please']):
                    error_messages.append({
                        'element': next_sibling,
                        'text': next_sibling.get_text().strip(),
                        'associated_input': element
                    })
        
        # Remove duplicates while preserving order
        unique_errors = []
        seen_elements = set()
        for error in error_messages:
            element_str = str(error['element'])
            if element_str not in seen_elements:
                seen_elements.add(element_str)
                unique_errors.append(error)
        
        return unique_errors
        
    def _find_associated_input(self, error_element) -> Optional[Any]:
        """
        Attempt to find the input element associated with an error message.
        
        Args:
            error_element: The element containing the error message
            
        Returns:
            Associated input element or None
        """
        if not error_element:
            return None
            
        # Check if error element has an id that matches an aria-errormessage attribute
        error_id = error_element.get('id', '')
        if error_id:
            associated_input = self.soup.find('[aria-errormessage="%s"]' % error_id)
            if associated_input:
                return associated_input
        
        # Check if error element has an id that matches an aria-describedby attribute
        if error_id:
            associated_input = self.soup.find('[aria-describedby="%s"]' % error_id)
            if associated_input:
                return associated_input
        
        # Check if error is adjacent to an input
        prev_sibling = error_element.find_previous_sibling()
        if prev_sibling and prev_sibling.name in ['input', 'select', 'textarea']:
            return prev_sibling
        
        # Check if error is inside a label that's associated with an input
        parent_label = error_element.find_parent('label')
        if parent_label and parent_label.get('for'):
            input_id = parent_label['for']
            associated_input = self.soup.find(id=input_id)
            if associated_input:
                return associated_input
        
        # Look for input near the error based on error text and context
        error_text = error_element.get_text().strip().lower()
        
        # First, try to find the closest form control within the same form group
        form_group = error_element.find_parent('div', class_='form-group')
        if form_group:
            # Look for input within the same form group
            form_control = form_group.find(['input', 'select', 'textarea'])
            if form_control:
                return form_control
        
        # If no form group or no control found, try finding the closest form control
        closest_control = None
        min_distance = float('inf')
        
        # Get all form controls
        form_controls = self.soup.find_all(['input', 'select', 'textarea'])
        
        # Find the closest form control by checking siblings and parents
        for control in form_controls:
            # Skip hidden controls
            if control.has_attr('hidden') or (control.has_attr('style') and 'display: none' in control['style']):
                continue
                
            # Calculate distance by checking common ancestors
            distance = 0
            error_parent = error_element.parent
            control_parent = control.parent
            
            while error_parent and control_parent:
                if error_parent == control_parent:
                    break
                distance += 1
                error_parent = error_parent.parent
                control_parent = control_parent.parent
            
            if distance < min_distance:
                min_distance = distance
                closest_control = control
        
        # If we found a close control, check if it's likely associated with the error
        if closest_control:
            # Check if the error text mentions the control's name, id, or label
            control_name = closest_control.get('name', '').lower()
            control_id = closest_control.get('id', '').lower()
            control_label = ''
            
            # Find associated label
            if control_id:
                label = self.soup.find('label', attrs={'for': control_id})
                if label:
                    control_label = label.get_text().strip().lower()
            
            # Check if error text mentions any of these identifiers
            if (control_name in error_text or 
                control_id in error_text or 
                control_label in error_text or
                any(word in error_text for word in control_label.split())):
                return closest_control
        
        # If no close control was found or it wasn't associated, try pattern matching
        field_keywords = set()
        field_patterns = [
            r'enter.{1,20}([a-z]+)',
            r'([a-z]+).{1,20}required',
            r'([a-z]+).{1,20}field',
            r'invalid.{1,20}([a-z]+)'
        ]
        
        for pattern in field_patterns:
            matches = re.findall(pattern, error_text)
            for match in matches:
                field_keywords.add(match)
        
        # Look for inputs with matching names, ids, or labels
        if field_keywords:
            for keyword in field_keywords:
                # Check for matching input name or id
                input_match = self.soup.select(f'input[name*="{keyword}"], input[id*="{keyword}"], select[name*="{keyword}"], textarea[name*="{keyword}"]')
                if input_match:
                    return input_match[0]
                
                # Check for matching label text
                label_match = self.soup.find('label', string=re.compile(f'{keyword}', re.IGNORECASE))
                if label_match and label_match.get('for'):
                    input_id = label_match['for']
                    associated_input = self.soup.find(id=input_id)
                    if associated_input:
                        return associated_input
        
        return None
    
    def _analyze_error_message(self, error_text: str) -> Dict[str, Any]:
        """
        Analyze an error message for descriptiveness using Claude API.
        
        Args:
            error_text: The error message text
            
        Returns:
            Dictionary with analysis results
        """
        if not self.api_key or not error_text:
            return {
                'is_descriptive': None,
                'recommendation': None
            }
        
        prompt = f"""
        Analyze the following error message for WCAG 2.1 compliance with Success Criterion 3.3.1 Error Identification (Level A).
        
        This criterion requires: "If an input error is automatically detected, the item that is in error is identified and the error is described to the user in text."
        
        Error message:
        ```
        {error_text}
        ```
        
        Analyze whether this error message is sufficiently descriptive by answering these questions:
        1. Does the message clearly identify what is wrong?
        2. Is the message specific enough to help the user understand the error?
        3. Does it avoid technical jargon?
        4. Does it point to a specific field or input that needs correction?
        
        Your response must be a JSON object with the following structure:
        {{
            "is_descriptive": true/false,
            "reason": "Brief explanation of why the error message is or isn't descriptive",
            "recommendation": "Specific recommendation for improving the error message if needed"
        }}
        """
        
        # Call Claude API
        response = self.call_claude_api(prompt, "3.3.1")
        
        # Check for API error
        if "error" in response:
            return {
                'is_descriptive': None,
                'recommendation': None
            }
        
        return {
            'is_descriptive': response.get('is_descriptive', None),
            'reason': response.get('reason', None),
            'recommendation': response.get('recommendation', None)
        }
    
    def _analyze_error_suggestion(self, error_text: str) -> Dict[str, Any]:
        """
        Analyze an error message for correction suggestions using Claude API.
        
        Args:
            error_text: The error message text
            
        Returns:
            Dictionary with analysis results
        """
        if not self.api_key or not error_text:
            return {
                'has_suggestion': None,
                'recommendation': None
            }
        
        prompt = f"""
        Analyze the following error message for WCAG 2.1 compliance with Success Criterion 3.3.3 Error Suggestion (Level AA).
        
        This criterion requires: "If an input error is automatically detected and suggestions for correction are known, then the suggestions are provided to the user, unless it would jeopardize the security or purpose of the content."
        
        Error message:
        ```
        {error_text}
        ```
        
        Analyze whether this error message provides suggestions for correction by answering these questions:
        1. Does the message explain how to fix the error?
        2. Does it provide examples of valid input formats?
        3. Does it suggest specific actions the user can take?
        4. Is the suggestion clear and actionable?
        
        Your response must be a JSON object with the following structure:
        {{
            "has_suggestion": true/false,
            "reason": "Brief explanation of why the error message does or doesn't provide sufficient suggestions",
            "recommendation": "Specific recommendation for improving the error message if needed"
        }}
        """
        
        # Call Claude API
        response = self.call_claude_api(prompt, "3.3.3")
        
        # Check for API error
        if "error" in response:
            return {
                'has_suggestion': None,
                'recommendation': None
            }
        
        return {
            'has_suggestion': response.get('has_suggestion', None),
            'reason': response.get('reason', None),
            'recommendation': response.get('recommendation', None)
        }

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze input assistance accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    parser.add_argument('--api-key', help='API key for Claude AI services')
    parser.add_argument('--criterion', choices=['3.3.1', '3.3.2', '3.3.3', '3.3.4', '3.3.5', '3.3.6'], 
                       help='Check a specific criterion')
    
    args = parser.parse_args()
    
    try:
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
            
        # Run specific criterion check if requested
        if args.criterion:
            criterion_methods = {
                '3.3.1': check_error_identification,
                '3.3.2': check_labels_or_instructions,
                '3.3.3': check_error_suggestion,
                '3.3.4': check_error_prevention_legal,
                '3.3.5': check_help,
                '3.3.6': check_error_prevention_all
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
            report = generate_input_assistance_compliance_report(
                source=source, 
                api_key=args.api_key, 
                level=args.level
            )
        else:
            report = generate_input_assistance_report(
                source=source, 
                api_key=args.api_key, 
                include_html=args.html
            )
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)