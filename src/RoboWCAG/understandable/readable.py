#!/usr/bin/env python3
"""
readable.py - Module for analyzing readable content requirements in WCAG 2.1

This module provides functionality to evaluate web content against the readability
success criteria defined in WCAG 2.1 Guideline 3.1, including:
- 3.1.1: Language of Page (Level A)
- 3.1.2: Language of Parts (Level AA)
- 3.1.3: Unusual Words (Level AAA)
- 3.1.4: Abbreviations (Level AAA)
- 3.1.5: Reading Level (Level AAA)
- 3.1.6: Pronunciation (Level AAA)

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

# Try importing the utility modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from RoboWCAG.utils.attribute_validator import validate_lang_attribute
    from RoboWCAG.utils.wcag_logger import get_wcag_logger, WCAGCriteria
    from RoboWCAG.utils.api_validator import validate_api_key, get_api_key, check_api_key
    
    # Set up WCAG logger
    logger = get_wcag_logger("readable", console_output=True)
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

@keyword("Check3_1_1_LanguageOfPage")
def check_language_of_page(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.1.1 Language of Page (Level A)
    The default human language of each web page can be programmatically determined.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_language_of_page()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Language of Page Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")
    
    return issues

@keyword("Check3_1_2_LanguageOfParts")
def check_language_of_parts(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 3.1.2 Language of Parts (Level AA)
    The human language of each passage or phrase in the content can be programmatically determined.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_language_of_parts()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Language of Parts Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check3_1_3_UnusualWords")
def check_unusual_words(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#

    Check SC 3.1.3 Unusual Words (Level AAA)
    A mechanism is available for identifying specific definitions of words or phrases 
    used in an unusual or restricted way, including idioms and jargon.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_unusual_words()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Unusual Words Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check3_1_4_Abbreviations")
def check_abbreviations(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#

    Check SC 3.1.4 Abbreviations (Level AAA)
    A mechanism is available for identifying the expanded form or meaning of abbreviations.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_abbreviations()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Abbreviations Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check3_1_5_ReadingLevel")
def check_reading_level(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#

    Check SC 3.1.5 Reading Level (Level AAA)
    When text requires reading ability more advanced than the lower secondary education level,
    supplemental content or an alternative version is available.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_reading_level()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Reading Level Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check3_1_6_Pronunciation")
def check_pronunciation(source=None, html_content: str = "", url: str = "", api_key: str = "") -> List[Dict[str, Any]]:
    """
    #API-KEY REQUIRED FOR FULL FUNCTIONALITY#

    Check SC 3.1.6 Pronunciation (Level AAA)
    A mechanism is available for identifying specific pronunciation of words where
    meaning is ambiguous without knowing the pronunciation.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: API key for Claude AI services
        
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
    
    checker = ReadableChecker(html_content, url, api_key)
    issues = checker.check_pronunciation()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Pronounciation Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("VerifyGuideline3_1_ComplianceA")
def check_readable_accessibility_level_a(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level A readable accessibility requirements.
    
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
    
    checker = ReadableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('A')
    results = checker.run_all_checks()
    
    # Filter results to only include Level A criteria
    level_a_criteria = ['3.1.1_Language_of_Page']
    filtered_results = {k: v for k, v in results.items() if k in level_a_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Readable Accessibility Issues Found (Level A)")
        print("=================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.1.1_Language_of_Page': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-page.html"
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
        print("\nNo WCAG 2.1 Level A readable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('A')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline3_1_ComplianceAA")
def check_readable_accessibility_level_aa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA readable accessibility requirements.
    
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
    
    checker = ReadableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AA')
    results = checker.run_all_checks()
    
    # Filter results to include Level A and AA criteria
    level_aa_criteria = ['3.1.1_Language_of_Page', '3.1.2_Language_of_Parts']
    filtered_results = {k: v for k, v in results.items() if k in level_aa_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Readable Accessibility Issues Found (Level AA)")
        print("==================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.1.1_Language_of_Page': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-page.html",
            '3.1.2_Language_of_Parts': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-parts.html"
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
        print("\nNo WCAG 2.1 Level AA readable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AA')
    return {**compliance, 'report': report}

@keyword("VerifyGuideline3_1_ComplianceAAA")
def check_readable_accessibility_level_aaa(source=None, html_content: str = "", url: str = "", api_key: str = "") -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA readable accessibility requirements.
    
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
    
    checker = ReadableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AAA')
    results = checker.run_all_checks()
    
    # Count total issues
    total_issues = sum(len(issues) for issues in results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Readable Accessibility Issues Found (Level AAA)")
        print("===================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '3.1.1_Language_of_Page': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-page.html",
            '3.1.2_Language_of_Parts': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-parts.html",
            '3.1.3_Unusual_Words': "https://www.w3.org/WAI/WCAG21/Understanding/unusual-words.html",
            '3.1.4_Abbreviations': "https://www.w3.org/WAI/WCAG21/Understanding/abbreviations.html",
            '3.1.5_Reading_Level': "https://www.w3.org/WAI/WCAG21/Understanding/reading-level.html",
            '3.1.6_Pronunciation': "https://www.w3.org/WAI/WCAG21/Understanding/pronunciation.html"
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
        print("\nNo WCAG 2.1 Level AAA readable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AAA')
    return {**compliance, 'report': report}

class ReadableChecker:
    """Analyzes web content for compliance with WCAG 2.1 readable requirements."""
    
    def __init__(self, html_content: str = "", url: str = "", api_key: str = ""):
        """
        Initialize the ReadableChecker.
        
        Args:
            html_content: HTML content to analyze
            url: URL of the web page (for reference)
            api_key: Optional API key for Claude AI services
        """
        self.html_content = html_content
        self.url = url
        self.soup = BeautifulSoup(html_content, 'html.parser') if html_content else None
        self.issues = []
        self.api_key = api_key
        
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
        Call Claude API to analyze text content for accessibility issues.
        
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
            # Set up the request headers - update to use the latest API version
            headers = {
                "x-api-key": self.api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"  # You may need to update this
            }
            
            # Set up the request payload - simplified to avoid potential formatting issues
            payload = {
                "model": "claude-3-7-sonnet-20250219",
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                "temperature": 0.0
            }
            
            # DEBUG: Print the payload for troubleshooting
            # import json
            # print(json.dumps(payload, indent=2))
            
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
                
                # Parse the JSON response or handle as text
                try:
                    json_response = json.loads(content)
                    response_data = json_response
                except json.JSONDecodeError:
                    # Handle as text if JSON parsing fails
                    response_data = {"text_response": content}
                
                # Cache the response
                self.api_response_cache[cache_key] = response_data
                return response_data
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

    def prepare_text_for_analysis(self) -> str:
        """
        Extract and prepare text content from HTML for analysis.
        
        Returns:
            Preprocessed text content
        """
        if not self.soup:
            return ""
            
        # Extract text nodes from content-focused elements
        paragraphs = [p.get_text().strip() for p in self.soup.find_all('p') if p.get_text().strip()]
        headings = [h.get_text().strip() for h in self.soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6']) if h.get_text().strip()]
        list_items = [li.get_text().strip() for li in self.soup.find_all('li') if li.get_text().strip()]
        
        # Combine text content
        content = "\n\n".join(headings + paragraphs + list_items)
        
        # If content is too long, trim it to a reasonable size for API analysis
        if len(content) > 10000:
            content = content[:10000] + "...[content truncated due to length]"
            
        return content

    def check_language_of_page(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.1 Language of Page (Level A)
        The default human language of each web page can be programmatically determined.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # Check for html element with lang attribute
        html_element = self.soup.find('html')
        if not html_element:
            issues.append({
                'criterion': '3.1.1',
                'criterion_name': 'Language of Page',
                'level': 'A',
                'element_info': 'Missing html element',
                'issue': 'HTML element not found in document',
                'recommendation': 'Ensure the document has a proper HTML structure with an html element'
            })
            return issues
            
        # Check if lang attribute exists
        if not html_element.has_attr('lang'):
            issues.append({
                'criterion': '3.1.1',
                'criterion_name': 'Language of Page',
                'level': 'A',
                'element_info': str(html_element)[:100] + ('...' if len(str(html_element)) > 100 else ''),
                'issue': 'HTML element missing lang attribute',
                'recommendation': 'Add a lang attribute to the html element (e.g., lang="en" for English)'
            })
            return issues
            
        # Check if lang attribute is valid
        lang_code = html_element.get('lang', '')
        
        # Use the utility function if available, otherwise do basic validation
        if 'validate_lang_attribute' in globals():
            validation_result = validate_lang_attribute(lang_code)
            if not validation_result['is_valid']:
                issues.append({
                    'criterion': '3.1.1',
                    'criterion_name': 'Language of Page',
                    'level': 'A',
                    'element_info': f'<html lang="{lang_code}">',
                    'issue': f'Invalid language code: "{lang_code}"',
                    'recommendation': validation_result.get('recommendations', ['Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")'])[0]
                })
        else:
            # Simplified validation if utility function not available
            # Check for empty lang attribute
            if not lang_code.strip():
                issues.append({
                    'criterion': '3.1.1',
                    'criterion_name': 'Language of Page',
                    'level': 'A',
                    'element_info': f'<html lang="{lang_code}">',
                    'issue': 'Empty lang attribute',
                    'recommendation': 'Add a valid language code to the lang attribute (e.g., "en" for English)'
                })
            # Basic format check for BCP 47
            elif not re.match(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?(-[a-zA-Z0-9]{1,8})*$', lang_code):
                issues.append({
                    'criterion': '3.1.1',
                    'criterion_name': 'Language of Page',
                    'level': 'A',
                    'element_info': f'<html lang="{lang_code}">',
                    'issue': f'Potentially invalid language code format: "{lang_code}"',
                    'recommendation': 'Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")'
                })
                
        return issues
        
    def check_language_of_parts(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.2 Language of Parts (Level AA)
        The human language of each passage or phrase in the content can be programmatically 
        determined except for proper names, technical terms, words of indeterminate language, 
        and words or phrases that have become part of the vernacular of the immediately 
        surrounding text.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
            
        # First check if the page has a default language
        html_element = self.soup.find('html')
        if not html_element or not html_element.has_attr('lang') or not html_element['lang'].strip():
            issues.append({
                'criterion': '3.1.2',
                'criterion_name': 'Language of Parts',
                'level': 'AA',
                'element_info': 'Entire page',
                'issue': 'Page does not have a default language specified',
                'recommendation': 'Add a lang attribute to the html element before checking language of parts'
            })
            
        # Get the default language of the page
        default_lang = html_element['lang'].lower().split('-')[0] if html_element and html_element.has_attr('lang') else None
        
        # Find all elements with lang attribute
        elements_with_lang = self.soup.select('[lang]')
        
        # Check each element with a lang attribute
        for element in elements_with_lang:
            # Skip the html element as it was already checked
            if element.name == 'html':
                continue
                
            lang_code = element.get('lang', '')
            
            # Use the utility function if available, otherwise do basic validation
            if 'validate_lang_attribute' in globals():
                validation_result = validate_lang_attribute(lang_code)
                if not validation_result['is_valid']:
                    issues.append({
                        'criterion': '3.1.2',
                        'criterion_name': 'Language of Parts',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Invalid language code in lang attribute: "{lang_code}"',
                        'recommendation': validation_result.get('recommendations', ['Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")'])[0]
                    })
            else:
                # Simplified validation if utility function not available
                # Check for empty lang attribute
                if not lang_code.strip():
                    issues.append({
                        'criterion': '3.1.2',
                        'criterion_name': 'Language of Parts',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': 'Empty lang attribute',
                        'recommendation': 'Add a valid language code to the lang attribute (e.g., "en" for English)'
                    })
                # Basic format check for BCP 47
                elif not re.match(r'^[a-zA-Z]{2,3}(-[a-zA-Z]{2,3})?(-[a-zA-Z0-9]{1,8})*$', lang_code):
                    issues.append({
                        'criterion': '3.1.2',
                        'criterion_name': 'Language of Parts',
                        'level': 'AA',
                        'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                        'issue': f'Potentially invalid language code format: "{lang_code}"',
                        'recommendation': 'Use a valid BCP 47 language tag (e.g., "en", "en-US", "fr")'
                    })

            # Check if the lang attribute is redundant (same as default language)
            element_lang_base = lang_code.lower().split('-')[0] if lang_code else None
            if element_lang_base and default_lang and element_lang_base == default_lang:
                issues.append({
                    'criterion': '3.1.2',
                    'criterion_name': 'Language of Parts',
                    'level': 'AA',
                    'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                    'issue': f'Redundant lang attribute: Element specifies the same base language as the page ({default_lang})',
                    'recommendation': 'Remove redundant lang attributes when they match the page language'
                })
        
        # Find multilingual content without language specification
        # This is a heuristic check that looks for text that might be in a different language
        
        # Some examples of language-specific characters or patterns
        language_patterns = {
            'Spanish': r'[áéíóúüñ¿¡]',
            'French': r'[àâæçéèêëîïôœùûüÿ]',
            'German': r'[äöüßÄÖÜ]',
            'Russian': r'[а-яА-Я]',
            'Chinese': r'[\u4e00-\u9fff]',
            'Japanese': r'[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9faf]',
            'Arabic': r'[\u0600-\u06FF]',
            'Hebrew': r'[\u0590-\u05FF]'
        }
        
        text_nodes = [element for element in self.soup.find_all(text=True) 
                     if element.parent and element.parent.name not in ['script', 'style', 'meta']]
        
        for text_node in text_nodes:
            # Skip very short text (less likely to be meaningful foreign language content)
            if len(text_node.strip()) < 20:
                continue
                
            # Check if the text node or its ancestors have a lang attribute
            has_lang = False
            element = text_node.parent
            while element:
                if element.has_attr('lang'):
                    has_lang = True
                    break
                element = element.parent
            
            if not has_lang:
                # Check for characteristics of different languages
                for language, pattern in language_patterns.items():
                    if re.search(pattern, text_node):
                        # Found text that might be in a different language
                        issues.append({
                            'criterion': '3.1.2',
                            'criterion_name': 'Language of Parts',
                            'level': 'AA',
                            'element_info': text_node.parent.name + ': ' + text_node[:50] + ('...' if len(text_node) > 50 else ''),
                            'issue': f'Possible {language} text without language specification',
                            'recommendation': f'Add lang attribute to text that appears to be in {language}'
                        })
                        break
        
        return issues

    def check_unusual_words(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.3 Unusual Words (Level AAA)
        A mechanism is available for identifying specific definitions of words or phrases 
        used in an unusual or restricted way, including idioms and jargon.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for API key for Claude analysis
        if not self.api_key:
            issues.append({
                'criterion': '3.1.3',
                'criterion_name': 'Unusual Words',
                'level': 'AAA',
                'element_info': 'API Key Validation',
                'issue': 'Missing API key for checking unusual words',
                'recommendation': 'Set a valid API key for Claude'
            })
            return issues
        
        # First, do basic checks for glossary, definition list, etc.
        has_glossary = bool(self.soup.select('dl, [role="definition"], .glossary, #glossary, [aria-label*="glossary"]'))
        has_glossary_link = bool(self.soup.select('a[href*="glossary"], a:contains("glossary"), a:contains("definitions")'))
        has_tooltips = bool(self.soup.select('[title], [aria-describedby], [data-tooltip], [class*="tooltip"]'))
        has_definition_markup = bool(self.soup.select('dfn, abbr, details'))
        
        # Extract content to send to Claude API
        content_text = self.prepare_text_for_analysis()
        
        if not content_text:
            return issues
        
        # Prepare prompt for Claude
        prompt = f"""
        Analyze the following web content for WCAG 2.1 compliance with Success Criterion 3.1.3 Unusual Words (Level AAA).
        
        This criterion requires: "A mechanism is available for identifying specific definitions of words or phrases used in an unusual or restricted way, including idioms and jargon."
        
        Webpage content:
        ```
        {content_text}
        ```
        
        Existing mechanisms found on the page:
        - Glossary or definition list: {"Yes" if has_glossary else "No"}
        - Link to glossary: {"Yes" if has_glossary_link else "No"}
        - Tooltips or hover definitions: {"Yes" if has_tooltips else "No"}
        - Definition markup (dfn, abbr, details): {"Yes" if has_definition_markup else "No"}
        
        Analyze the content and determine if:
        1. The content contains unusual words, technical jargon, idioms, or phrases used in a restricted way
        2. There is a proper mechanism for explaining these terms
        
        Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
        {{
            "contains_unusual_words": true/false,
            "unusual_terms_found": ["term1", "term2", ...],
            "has_definition_mechanism": true/false, 
            "existing_mechanisms": ["mechanism1", "mechanism2", ...],
            "missing_mechanisms": ["needed_mechanism1", "needed_mechanism2", ...],
            "passes_criterion": true/false,
            "issues": ["issue1", "issue2", ...],
            "recommendations": ["recommendation1", "recommendation2", ...]
        }}
        """
        # Call Claude API
        result = self.call_claude_api(prompt, "3.1.3")
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': '3.1.3',
                'criterion_name': 'Unusual Words',
                'level': 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing unusual words: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again'
            })
            return issues
        
        # Process API response
        try:
            # Check if the criterion passes
            if not result.get("passes_criterion", False):
                # Get unusual terms
                unusual_terms = result.get("unusual_terms_found", [])
                unusual_terms_str = ", ".join(unusual_terms[:5]) + ("..." if len(unusual_terms) > 5 else "")
                
                # Get missing mechanisms
                missing_mechanisms = result.get("missing_mechanisms", [])
                missing_mechanisms_str = ", ".join(missing_mechanisms)
                
                # Convert API issues to our issue format
                for api_issue in result.get("issues", []):
                    issues.append({
                        'criterion': '3.1.3',
                        'criterion_name': 'Unusual Words',
                        'level': 'AAA',
                        'element_info': f'Unusual terms found: {unusual_terms_str}',
                        'issue': api_issue,
                        'recommendation': missing_mechanisms_str or 'Add a glossary, tooltips, or links to definitions for unusual terms'
                    })
                
                # If no specific issues were returned, add a general one
                if not issues:
                    issues.append({
                        'criterion': '3.1.3',
                        'criterion_name': 'Unusual Words',
                        'level': 'AAA',
                        'element_info': f'Unusual terms found: {unusual_terms_str}',
                        'issue': 'No mechanism found for identifying definitions of unusual words or phrases',
                        'recommendation': 'Add a glossary, tooltips, <dfn> elements, or links to definitions for unusual terms'
                    })
                    
        except Exception as e:
            logger.error(f"Error processing API response for unusual words: {e}")
            issues.append({
                'criterion': '3.1.3',
                'criterion_name': 'Unusual Words',
                'level': 'AAA',
                'element_info': 'API Response Error',
                'issue': f'Error processing API response: {str(e)}',
                'recommendation': 'Check API integration and try again'
            })
        
        return issues

    def check_abbreviations(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.4 Abbreviations (Level AAA)
        A mechanism for identifying the expanded form or meaning of abbreviations is available.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for API key for Claude analysis
        if not self.api_key:
            issues.append({
                'criterion': '3.1.4',
                'criterion_name': 'Abbreviations',
                'level': 'AAA',
                'element_info': 'API Key Validation',
                'issue': 'Missing API key for checking abbreviations',
                'recommendation': 'Set a valid API key for Claude'
            })
            return issues
        
        # First, do basic checks for abbreviation markup
        abbr_elements = self.soup.select('abbr[title]')
        has_abbr_elements = bool(abbr_elements)
        
        has_abbr_list = bool(self.soup.select(
            'dl:contains("Abbreviations"), dl:contains("Acronyms"), ' +
            '[id*="abbreviations"], [id*="acronyms"], ' +
            '[class*="abbreviations"], [class*="acronyms"]'
        ))
        
        has_abbr_links = bool(self.soup.select(
            'a[href*="abbreviations"], a[href*="acronyms"], ' +
            'a:contains("abbreviations"), a:contains("acronyms")'
        ))
        
        has_tooltips = bool(self.soup.select('[title], [aria-describedby], [data-tooltip], [class*="tooltip"]'))
        
        # Extract content to send to Claude API
        content_text = self.prepare_text_for_analysis()
        
        if not content_text:
            return issues
        
        # Prepare prompt for Claude
        prompt = f"""
        Analyze the following web content for WCAG 2.1 compliance with Success Criterion 3.1.4 Abbreviations (Level AAA).
        
        This criterion requires: "A mechanism for identifying the expanded form or meaning of abbreviations is available."
        
        Webpage content:
        ```
        {content_text}
        ```
        
        Existing mechanisms found on the page:
        - <abbr> elements with titles: {"Yes" if has_abbr_elements else "No"}
        - List of abbreviations: {"Yes" if has_abbr_list else "No"}
        - Links to abbreviation list: {"Yes" if has_abbr_links else "No"}
        - Tooltips or descriptive elements: {"Yes" if has_tooltips else "No"}
        
        Analyze the content and determine if:
        1. The content contains abbreviations or acronyms
        2. There is a proper mechanism for explaining these abbreviations
        
        Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
        {{
            "contains_abbreviations": true/false,
            "abbreviations_found": ["abbr1", "abbr2", ...],
            "has_expansion_mechanism": true/false, 
            "existing_mechanisms": ["mechanism1", "mechanism2", ...],
            "missing_mechanisms": ["needed_mechanism1", "needed_mechanism2", ...],
            "passes_criterion": true/false,
            "issues": ["issue1", "issue2", ...],
            "recommendations": ["recommendation1", "recommendation2", ...]
        }}
        """
        
        # Call Claude API
        result = self.call_claude_api(prompt, "3.1.4")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': '3.1.4',
                'criterion_name': 'Abbreviations',
                'level': 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing abbreviations: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again'
            })
            return issues
        
        # Process API response
        try:
            # Check if the criterion passes
            if not result.get("passes_criterion", False):
                # Get abbreviations
                abbreviations = result.get("abbreviations_found", [])
                abbreviations_str = ", ".join(abbreviations[:5]) + ("..." if len(abbreviations) > 5 else "")
                
                # Get missing mechanisms
                missing_mechanisms = result.get("missing_mechanisms", [])
                missing_mechanisms_str = ", ".join(missing_mechanisms)
                
                # Convert API issues to our issue format
                for api_issue in result.get("issues", []):
                    issues.append({
                        'criterion': '3.1.4',
                        'criterion_name': 'Abbreviations',
                        'level': 'AAA',
                        'element_info': f'Abbreviations found: {abbreviations_str}',
                        'issue': api_issue,
                        'recommendation': missing_mechanisms_str or 'Use <abbr> elements with title attributes, provide a list of abbreviations, or use tooltips'
                    })
                
                # If no specific issues were returned, add a general one
                if not issues:
                    issues.append({
                        'criterion': '3.1.4',
                        'criterion_name': 'Abbreviations',
                        'level': 'AAA',
                        'element_info': f'Abbreviations found: {abbreviations_str}',
                        'issue': 'No mechanism found for identifying the expanded form of abbreviations',
                        'recommendation': 'Use <abbr> elements with title attributes, provide a list of abbreviations, or use tooltips'
                    })
                    
        except Exception as e:
            logger.error(f"Error processing API response for abbreviations: {e}")
            issues.append({
                'criterion': '3.1.4',
                'criterion_name': 'Abbreviations',
                'level': 'AAA',
                'element_info': 'API Response Error',
                'issue': f'Error processing API response: {str(e)}',
                'recommendation': 'Check API integration and try again'
            })
        
        return issues

    def check_reading_level(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.5 Reading Level (Level AAA)
        When text requires reading ability more advanced than the lower secondary education level,
        supplemental content or an alternative version is available that does not require reading 
        ability more advanced than the lower secondary education level.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for API key for Claude analysis
        if not self.api_key:
            issues.append({
                'criterion': '3.1.5',
                'criterion_name': 'Reading Level',
                'level': 'AAA',
                'element_info': 'API Key Validation',
                'issue': 'Missing API key for checking reading level',
                'recommendation': 'Set a valid API key for Claude'
            })
            return issues
        
        # Check for alternative versions or simplified content
        alt_version_indicators = [
            'simple version', 'simplified version', 'easy read', 'easy-read',
            'simple summary', 'summary', 'plain language', 'plain english'
        ]
        
        has_alt_version = False
        for indicator in alt_version_indicators:
            if self.soup.find(string=re.compile(indicator, re.IGNORECASE)):
                has_alt_version = True
                break
        
        # Check for links to alternative versions
        alt_links = []
        for indicator in alt_version_indicators:
            alt_links.extend(self.soup.select(f'a:contains("{indicator}")'))
        has_alt_links = bool(alt_links)
        
        # Extract content to send to Claude API
        content_text = self.prepare_text_for_analysis()
        
        if not content_text:
            return issues
        
        # Prepare prompt for Claude
        prompt = f"""
        Analyze the following web content for WCAG 2.1 compliance with Success Criterion 3.1.5 Reading Level (Level AAA).
        
        This criterion requires: "When text requires reading ability more advanced than the lower secondary education level, supplemental content or an alternative version is available that does not require reading ability more advanced than the lower secondary education level."
        
        Lower secondary education level is generally understood to be around 7th-9th grade reading level (age 12-14).
        
        Webpage content:
        ```
        {content_text}
        ```
        
        Existing alternative version indicators found on the page:
        - Simple version/summary: {"Yes" if has_alt_version else "No"}
        - Link to alternative version: {"Yes" if has_alt_links else "No"}
        
        Analyze the content and determine if:
        1. The reading level exceeds lower secondary education level (above 9th grade)
        2. If it does, whether supplemental content or an alternative version is available
        
        Include specific metrics in your analysis, like:
        - Estimated grade level (Flesch-Kincaid or equivalent)
        - Sentence complexity assessment
        - Vocabulary difficulty assessment
        
        Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
        {{
            "exceeds_lower_secondary_level": true/false,
            "estimated_grade_level": number,
            "reading_metrics": {{
                "sentence_complexity": "low/medium/high",
                "vocabulary_difficulty": "low/medium/high",
                "text_structure_complexity": "low/medium/high"
            }},
            "has_alternative_version": true/false,
            "alternative_versions_found": ["version1", "version2", ...],
            "passes_criterion": true/false,
            "issues": ["issue1", "issue2", ...],
            "recommendations": ["recommendation1", "recommendation2", ...]
        }}
        """
        
        # Call Claude API
        result = self.call_claude_api(prompt, "3.1.5")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': '3.1.5',
                'criterion_name': 'Reading Level',
                'level': 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing reading level: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again'
            })
            return issues
        
        # Process API response
        try:
            # Check if the criterion passes
            if not result.get("passes_criterion", False):
                # Get reading level metrics
                grade_level = result.get("estimated_grade_level", "unknown")
                reading_metrics = result.get("reading_metrics", {})
                sentence_complexity = reading_metrics.get("sentence_complexity", "unknown")
                vocabulary_difficulty = reading_metrics.get("vocabulary_difficulty", "unknown")
                
                # Element info with reading metrics
                element_info = f'Reading level: ~{grade_level} grade, Sentence complexity: {sentence_complexity}, Vocabulary: {vocabulary_difficulty}'
                
                # Convert API issues to our issue format
                for api_issue in result.get("issues", []):
                    issues.append({
                        'criterion': '3.1.5',
                        'criterion_name': 'Reading Level',
                        'level': 'AAA',
                        'element_info': element_info,
                        'issue': api_issue,
                        'recommendation': 'Provide a simplified version or supplementary content for complex text'
                    })
                
                # If no specific issues were returned, add a general one
                if not issues:
                    issues.append({
                        'criterion': '3.1.5',
                        'criterion_name': 'Reading Level',
                        'level': 'AAA',
                        'element_info': element_info,
                        'issue': 'Content requires advanced reading ability without alternative version',
                        'recommendation': 'Provide a simplified version or supplementary content for complex text'
                    })
                    
        except Exception as e:
            logger.error(f"Error processing API response for reading level: {e}")
            issues.append({
                'criterion': '3.1.5',
                'criterion_name': 'Reading Level',
                'level': 'AAA',
                'element_info': 'API Response Error',
                'issue': f'Error processing API response: {str(e)}',
                'recommendation': 'Check API integration and try again'
            })
        
        return issues

    def check_pronunciation(self) -> List[Dict[str, Any]]:
        """
        Check SC 3.1.6 Pronunciation (Level AAA)
        A mechanism is available for identifying specific pronunciation of words where
        meaning is ambiguous without knowing the pronunciation.
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # Check for API key for Claude analysis
        if not self.api_key:
            issues.append({
                'criterion': '3.1.6',
                'criterion_name': 'Pronunciation',
                'level': 'AAA',
                'element_info': 'API Key Validation',
                'issue': 'Missing API key for checking pronunciation',
                'recommendation': 'Set a valid API key for Claude'
            })
            return issues
        
        # Check for pronunciation mechanisms
        has_ruby = bool(self.soup.find_all('ruby'))  # Ruby annotations for East Asian languages
        has_audio = bool(self.soup.find_all(['audio', 'a[href$=".mp3"]', 'a[href$=".wav"]', 'a[href$=".ogg"]']))
        has_pronunciation_guide = bool(self.soup.find(string=re.compile(r'pronounced|pronunciation', re.IGNORECASE)))
        
        # Check for tooltips with pronunciation
        tooltip_elements = self.soup.select('[title], [aria-describedby]')
        has_pronunciation_tooltips = False
        for elem in tooltip_elements:
            title_text = elem.get('title', '')
            if re.search(r'pronounced|pronunciation', title_text, re.IGNORECASE):
                has_pronunciation_tooltips = True
                break
        
        # Extract content to send to Claude API
        content_text = self.prepare_text_for_analysis()
        
        if not content_text:
            return issues
        
        # Prepare prompt for Claude
        prompt = f"""
        Analyze the following web content for WCAG 2.1 compliance with Success Criterion 3.1.6 Pronunciation (Level AAA).
        
        This criterion requires: "A mechanism is available for identifying specific pronunciation of words where meaning is ambiguous without knowing the pronunciation."
        
        This typically applies to:
        - Homographs (words spelled the same but pronounced differently with different meanings)
        - Words with unusual or non-intuitive pronunciation
        - Proper names with non-standard pronunciation
        - Technical terms with specific pronunciations
        
        Webpage content:
        ```
        {content_text}
        ```
        
        Existing pronunciation mechanisms found on the page:
        - Ruby annotations: {"Yes" if has_ruby else "No"}
        - Audio elements or links: {"Yes" if has_audio else "No"}
        - Pronunciation guide text: {"Yes" if has_pronunciation_guide else "No"}
        - Tooltips with pronunciation: {"Yes" if has_pronunciation_tooltips else "No"}
        
        Analyze the content and determine if:
        1. The content contains words where meaning is ambiguous without knowing the pronunciation
        2. If it does, whether a mechanism is available for identifying the pronunciation
        
        Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
        {{
            "contains_ambiguous_words": true/false,
            "ambiguous_words_found": ["word1", "word2", ...],
            "has_pronunciation_mechanism": true/false,
            "existing_mechanisms": ["mechanism1", "mechanism2", ...],
            "missing_mechanisms": ["needed_mechanism1", "needed_mechanism2", ...],
            "passes_criterion": true/false,
            "issues": ["issue1", "issue2", ...],
            "recommendations": ["recommendation1", "recommendation2", ...]
        }}
        """
        
        # Call Claude API
        result = self.call_claude_api(prompt, "3.1.6")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': '3.1.6',
                'criterion_name': 'Pronunciation',
                'level': 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing pronunciation needs: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again'
            })
            return issues
        
        # Process API response
        try:
            # Check if the criterion passes
            if not result.get("passes_criterion", False):
                # Get ambiguous words
                ambiguous_words = result.get("ambiguous_words_found", [])
                ambiguous_words_str = ", ".join(ambiguous_words[:5]) + ("..." if len(ambiguous_words) > 5 else "")
                
                # Get missing mechanisms
                missing_mechanisms = result.get("missing_mechanisms", [])
                missing_mechanisms_str = ", ".join(missing_mechanisms)
                
                # Convert API issues to our issue format
                for api_issue in result.get("issues", []):
                    issues.append({
                        'criterion': '3.1.6',
                        'criterion_name': 'Pronunciation',
                        'level': 'AAA',
                        'element_info': f'Words with ambiguous pronunciation: {ambiguous_words_str}',
                        'issue': api_issue,
                        'recommendation': missing_mechanisms_str or 'Provide pronunciation guides, audio files, ruby annotations, or tooltips for words with ambiguous pronunciation'
                    })
                
                # If no specific issues were returned, add a general one
                if not issues:
                    issues.append({
                        'criterion': '3.1.6',
                        'criterion_name': 'Pronunciation',
                        'level': 'AAA',
                        'element_info': f'Words with ambiguous pronunciation: {ambiguous_words_str}',
                        'issue': 'No mechanism found for identifying specific pronunciation of potentially ambiguous words',
                        'recommendation': 'Provide pronunciation guides, audio files, ruby annotations, or tooltips for words with ambiguous pronunciation'
                    })
                    
        except Exception as e:
            logger.error(f"Error processing API response for pronunciation: {e}")
            issues.append({
                'criterion': '3.1.6',
                'criterion_name': 'Pronunciation',
                'level': 'AAA',
                'element_info': 'API Response Error',
                'issue': f'Error processing API response: {str(e)}',
                'recommendation': 'Check API integration and try again'
            })
        
        return issues
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all readable accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '3.1.1_Language_of_Page': self.check_language_of_page(),
            '3.1.2_Language_of_Parts': self.check_language_of_parts(),
            '3.1.3_Unusual_Words': self.check_unusual_words(),
            '3.1.4_Abbreviations': self.check_abbreviations(),
            '3.1.5_Reading_Level': self.check_reading_level(),
            '3.1.6_Pronunciation': self.check_pronunciation()
        }
        return results
    
    def check_compliance_level(self, level: str) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG readable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks()
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['3.1.1_Language_of_Page'],
            'AA': ['3.1.1_Language_of_Page', '3.1.2_Language_of_Parts'],
            'AAA': ['3.1.1_Language_of_Page', '3.1.2_Language_of_Parts', 
                   '3.1.3_Unusual_Words', '3.1.4_Abbreviations', 
                   '3.1.5_Reading_Level', '3.1.6_Pronunciation']
        }
        
        # Check compliance for each criterion at the specified level
        for criterion in level_criteria.get(level, []):
            compliance[criterion] = len(results[criterion]) == 0
            
        # Add overall pass/fail status
        compliance['overall_pass'] = all(compliance.values())
        
        return compliance
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all readable accessibility issues.
        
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
            report = f"<h1>Readable Accessibility Report</h1>\n"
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
            report = "Readable Accessibility Report\n"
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
        Generate a report of compliance with WCAG readable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level)
        results = self.run_all_checks()
        
        report = f"WCAG 2.1 Readable Accessibility Level {level} Compliance Report\n"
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
            '3.1.1_Language_of_Page': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-page.html",
            '3.1.2_Language_of_Parts': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-parts.html",
            '3.1.3_Unusual_Words': "https://www.w3.org/WAI/WCAG21/Understanding/unusual-words.html",
            '3.1.4_Abbreviations': "https://www.w3.org/WAI/WCAG21/Understanding/abbreviations.html",
            '3.1.5_Reading_Level': "https://www.w3.org/WAI/WCAG21/Understanding/reading-level.html",
            '3.1.6_Pronunciation': "https://www.w3.org/WAI/WCAG21/Understanding/pronunciation.html"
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

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze readable accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    parser.add_argument('--api-key', help='API key for Claude AI services')
    parser.add_argument('--criterion', choices=['3.1.1', '3.1.2', '3.1.3', '3.1.4', '3.1.5', '3.1.6'], 
                       help='Check a specific criterion')
    
    args = parser.parse_args()
    
    try:
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
        
        # Run specific criterion check if requested
        if args.criterion:
            criterion_methods = {
                '3.1.1': check_language_of_page,
                '3.1.2': check_language_of_parts,
                '3.1.3': check_unusual_words,
                '3.1.4': check_abbreviations,
                '3.1.5': check_reading_level,
                '3.1.6': check_pronunciation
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
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)