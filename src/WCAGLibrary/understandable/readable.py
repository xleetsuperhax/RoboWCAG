#!/usr/bin/env python3
"""
readable.py - Module for analyzing readable content requirements in WCAG 2.1

This module provides functionality to evaluate web content against the readability
success criteria defined in WCAG 2.1 Guideline 3.1, including:
- 3.1.1: Language of Page (Level A)
- 3.1.2: Language of Parts (Level AA)

It also provides Robot Framework keywords to test compliance at A, AA, and AAA levels.
"""

import re
import logging
import sys
import os
from bs4 import BeautifulSoup
from typing import Dict, List, Tuple, Optional, Any, Union, Set
from robot.api.deco import keyword, not_keyword

# Add parent directory to sys.path to import utility modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from utils.attribute_validator import validate_lang_attribute
    from utils.wcag_logger import get_wcag_logger, WCAGCriteria
    
    # Set up WCAG logger
    logger = get_wcag_logger("readable", console_output=True)
except ImportError:
    # Fallback to basic logging if utils modules are not found
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)


class ReadableChecker:
    """Analyzes web content for compliance with WCAG 2.1 readable requirements."""
    
    def __init__(self, html_content: str = "", url: str = ""):
        """
        Initialize the ReadableChecker.
        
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
        
        # Look for blocks of text with characteristics of specific languages
        # This is very basic and prone to false positives, but might help identify areas for manual review
        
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
    
    def run_all_checks(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all readable accessibility checks and return consolidated results.
        
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '3.1.1_Language_of_Page': self.check_language_of_page(),
            '3.1.2_Language_of_Parts': self.check_language_of_parts()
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
            'AAA': ['3.1.1_Language_of_Page', '3.1.2_Language_of_Parts']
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
            '3.1.2_Language_of_Parts': "https://www.w3.org/WAI/WCAG21/Understanding/language-of-parts.html"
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


# Robot Framework keywords
@keyword
def analyze_readable_accessibility(html_content: str, url: str = "") -> Dict[str, List[Dict[str, Any]]]:
    """
    Analyze readable accessibility of provided HTML content.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        
    Returns:
        Dictionary with results for each WCAG 2.1 readable accessibility criterion
    """
    checker = ReadableChecker(html_content, url)
    return checker.run_all_checks()

@keyword
def generate_readable_accessibility_report(html_content: str, url: str = "", include_html: bool = False) -> str:
    """
    Generate a human-readable readable accessibility report.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        include_html: Whether to include HTML formatting in the report
        
    Returns:
        Formatted report as string
    """
    checker = ReadableChecker(html_content, url)
    return checker.generate_report(include_html)

@keyword
def check_readable_accessibility_level_a(html_content: str, url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level A readable accessibility requirements.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    checker = ReadableChecker(html_content, url)
    return checker.check_compliance_level('A')

@keyword
def check_readable_accessibility_level_aa(html_content: str, url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA readable accessibility requirements.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    checker = ReadableChecker(html_content, url)
    return checker.check_compliance_level('AA')

@keyword
def check_readable_accessibility_level_aaa(html_content: str, url: str = "") -> Dict[str, bool]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA readable accessibility requirements.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        
    Returns:
        Dictionary with test results for each criterion and overall pass/fail status
    """
    checker = ReadableChecker(html_content, url)
    return checker.check_compliance_level('AAA')

@keyword
def generate_readable_accessibility_compliance_report(html_content: str, url: str = "", level: str = "A") -> str:
    """
    Generate a compliance report for WCAG 2.1 readable accessibility at the specified level.
    
    Args:
        html_content: HTML content to analyze
        url: URL of the web page (for reference)
        level: Compliance level to check ('A', 'AA', or 'AAA')
        
    Returns:
        Formatted compliance report as string with:
        - Overall compliance status
        - Summary of results by criterion
        - Detailed issues with WCAG references
        - Recommendations for fixes
    """
    checker = ReadableChecker(html_content, url)
    return checker.generate_compliance_report(level)

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze readable accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze or URL (if --fetch is specified)')
    parser.add_argument('--fetch', action='store_true', help='Fetch HTML from URL instead of reading local file')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    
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
        
        checker = ReadableChecker(html_content, url)
        
        if args.level:
            report = checker.generate_compliance_report(args.level)
        else:
            report = checker.generate_report(args.html)
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)