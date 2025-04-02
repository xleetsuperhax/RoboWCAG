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
from io import BytesIO
from PIL import Image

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
def check_use_of_color(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.1 Use of Color (Level A)
    Color is not used as the only visual means of conveying information, indicating an action,
    prompting a response, or distinguishing a visual element.
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.1', 
                'criterion_name': 'Use of Color',
                'level': 'A',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for color analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.1', 
                'criterion_name': 'Use of Color',
                'level': 'A',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.1
    prompt = """
    Analyze this screenshot for WCAG 1.4.1 Use of Color compliance.
    
    WCAG 1.4.1 requires that color is not used as the only visual means of:
    - Conveying information
    - Indicating an action
    - Prompting a response
    - Distinguishing a visual element
    
    Please identify any instances where color alone is used to:
    1. Distinguish links from surrounding text without additional cues like underlines
    2. Indicate form field errors without text or icons
    3. Differentiate data in charts or graphs without patterns or labels
    4. Show status (success/error/warning) using only color differences
    5. Provide instructions that reference colors without other identifying information
    
    For each issue found, provide:
    1. The location in the image
    2. What information is conveyed by color alone
    3. How severe the issue is
    4. How it could be fixed (e.g., adding underlines, icons, patterns, text labels)
    
    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {
        "color_issues": [
            {
                "location": "Description of where in the image",
                "issue": "Description of how color is the only means of conveying information", 
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true/false,
        "summary": "Brief summary of overall color usage compliance"
    }
    """
    
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    # Using Claude 3.7 Sonnet
    # Send raw base64 without any data URI prefix
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",  # Changed to PNG as a safer option
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                color_issues = analysis.get("color_issues", [])
                for issue in color_issues:
                    issues.append({
                        'criterion': '1.4.1',
                        'criterion_name': 'Use of Color',
                        'level': 'A',
                        'element_info': issue.get('location', 'Unknown location'),
                        'issue': issue.get('issue', 'Color is used as the only visual means of conveying information'),
                        'recommendation': issue.get('recommendation', 'Provide additional visual cues beyond color')
                    })
                
                # If no issues but analysis was performed, add a passing result
                if not issues and analysis.get("passes_criterion", False):
                    issues.append({
                        'criterion': '1.4.1',
                        'criterion_name': 'Use of Color',
                        'level': 'A',
                        'element_info': 'Full page',
                        'issue': 'No color-only information detected',
                        'recommendation': 'Continue using additional visual cues beyond color',
                        'result': 'PASS'
                    })
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.1',
                    'criterion_name': 'Use of Color',
                    'level': 'A',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.1',
                'criterion_name': 'Use of Color',
                'level': 'A',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.1',
            'criterion_name': 'Use of Color',
            'level': 'A',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Use of Color Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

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
    issues = checker.check_audio_control()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Audio Control Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check1_4_3_ContrastMinimum")
def check_contrast_minimum(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.3 Contrast (Minimum) (Level AA)
    The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for:
    - Large Text: At least 3:1
    - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.3',
                'criterion_name': 'Contrast (Minimum)',
                'level': 'AA',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for contrast analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.3',
                'criterion_name': 'Contrast (Minimum)',
                'level': 'AA',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.3
    prompt = """
    Analyze this screenshot for WCAG 1.4.3 Contrast (Minimum) compliance.
    
    For WCAG 1.4.3, the contrast requirements are:
    - Normal text must have a contrast ratio of at least 4.5:1 against its background
    - Large text (18pt or 14pt bold and larger) must have a contrast ratio of at least 3:1
    
    Exceptions:
    - Incidental text: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    - Disabled interface elements
    
    Please identify any text that fails to meet these contrast requirements. For each issue:
    1. Describe where in the image the text appears (e.g., navigation, header, main content)
    2. Describe the text content if possible
    3. Estimate the actual contrast ratio if possible
    4. Indicate if it's normal or large text
    5. Provide a specific recommendation to fix the issue

    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {{
        "contrast_issues": [
            {
                "location": "Description of where in the image",
                "text_content": "The text content if readable",
                "estimated_ratio": "2.5:1",
                "text_size": "normal/large", 
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true,
        "summary": "Brief summary of overall contrast compliance and key findings"
    }}

    """
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                contrast_issues = analysis.get("contrast_issues", [])
                for issue in contrast_issues:
                    issues.append({
                        'criterion': '1.4.3',
                        'criterion_name': 'Contrast (Minimum)',
                        'level': 'AA',
                        'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                        'issue': f"{issue.get('text_size', 'Text').capitalize()} text with estimated contrast ratio of {issue.get('estimated_ratio', 'unknown')} (below required 4.5:1 for normal text, 3:1 for large text)",
                        'recommendation': issue.get('recommendation', 'Increase contrast to meet the required ratio')
                    })
                
                # If no issues but analysis was performed, add a passing result (aka list will be empty)
                if not issues and analysis.get("passes_criterion", False):
                    issues.clear()
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.3',
                    'criterion_name': 'Contrast (Minimum)',
                    'level': 'AA',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.3',
                'criterion_name': 'Contrast (Minimum)',
                'level': 'AA',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.3',
            'criterion_name': 'Contrast (Minimum)',
            'level': 'AA',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Contrast (Minimum) Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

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
    issues = checker.check_resize_text()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Resize Text Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check1_4_5_ImagesOfText")
def check_images_of_text(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.5 Images of Text (Level AA)
    If the technologies being used can achieve the visual presentation, text is used to convey 
    information rather than images of text except for:
    - Customizable: The image of text can be visually customized to the user's requirements
    - Essential: A particular presentation of text is essential to the information being conveyed
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.5', 
                'criterion_name': 'Images of Text',
                'level': 'AA',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for images of text analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.5', 
                'criterion_name': 'Images of Text',
                'level': 'AA',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.5
    prompt = """
    Analyze this screenshot for WCAG 1.4.5 Images of Text compliance.
    
    WCAG 1.4.5 requires that if the technologies being used can achieve the visual presentation, text is used to convey information rather than images of text.
    
    Exceptions include:
    - Customizable: The image of text can be visually customized to the user's requirements
    - Essential: A particular presentation of text is essential to the information being conveyed (like logos)
    
    Please identify any instances where text appears to be embedded in images rather than using HTML text. For each issue:
    1. Describe where in the image the text-as-image appears
    2. Note what the text says if readable
    3. Determine if it appears to fall under one of the exceptions
    4. Suggest how it could be fixed
    
    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {
        "text_image_issues": [
            {
                "location": "Description of where in the image",
                "text_content": "The text content if readable",
                "appears_essential": true/false, 
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true/false,
        "summary": "Brief summary of overall images of text compliance"
    }
    """
    
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    # Using Claude 3.7 Sonnet
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                text_image_issues = analysis.get("text_image_issues", [])
                for issue in text_image_issues:
                    # Skip issues that fall under the "essential" exception
                    if issue.get("appears_essential", False):
                        continue
                        
                    issues.append({
                        'criterion': '1.4.5',
                        'criterion_name': 'Images of Text',
                        'level': 'AA',
                        'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                        'issue': "Text embedded in image rather than using HTML text",
                        'recommendation': issue.get('recommendation', 'Replace image of text with actual text styled with CSS')
                    })
                
                # If no issues but analysis was performed, add a passing result (aka make the list empty)
                if not issues and analysis.get("passes_criterion", False):
                    issues.clear()
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.5',
                    'criterion_name': 'Images of Text',
                    'level': 'AA',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.5',
                'criterion_name': 'Images of Text',
                'level': 'AA',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.5',
            'criterion_name': 'Images of Text',
            'level': 'AA',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Images of Text Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")


    return issues

@keyword("Check1_4_6_ContrastEnhanced")
def check_contrast_enhanced(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.6 Contrast (Enhanced) (Level AAA)
    The visual presentation of text and images of text has a contrast ratio of at least 7:1, except for:
    - Large Text: At least 4.5:1
    - Incidental: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.6',
                'criterion_name': 'Contrast (Enhanced)',
                'level': 'AAA',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for enhanced contrast analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.6',
                'criterion_name': 'Contrast (Enhanced)',
                'level': 'AAA',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.6
    prompt = """
    Analyze this screenshot for WCAG 1.4.6 Contrast (Enhanced) compliance.
    
    For WCAG 1.4.6, the contrast requirements are:
    - Normal text must have a contrast ratio of at least 7:1 against its background
    - Large text (18pt or 14pt bold and larger) must have a contrast ratio of at least 4.5:1
    
    Exceptions:
    - Incidental text: Text that is part of an inactive UI component, pure decoration, or not visible to anyone
    - Logotypes: Text that is part of a logo or brand name
    - Disabled interface elements
    
    Please identify any text that fails to meet these enhanced contrast requirements. For each issue:
    1. Describe where in the image the text appears (e.g., navigation, header, main content)
    2. Describe the text content if possible
    3. Estimate the actual contrast ratio if possible
    4. Indicate if it's normal or large text
    5. Provide a specific recommendation to fix the issue
    
    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {
        "contrast_issues": [
            {
                "location": "Description of where in the image",
                "text_content": "The text content if readable",
                "estimated_ratio": "5:1", 
                "text_size": "normal/large",
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true/false,
        "summary": "Brief summary of overall enhanced contrast compliance"
    }
    """
    
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                contrast_issues = analysis.get("contrast_issues", [])
                for issue in contrast_issues:
                    issues.append({
                        'criterion': '1.4.6',
                        'criterion_name': 'Contrast (Enhanced)',
                        'level': 'AAA',
                        'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                        'issue': f"{issue.get('text_size', 'Text').capitalize()} text with estimated contrast ratio of {issue.get('estimated_ratio', 'unknown')} (below required 7:1 for normal text, 4.5:1 for large text)",
                        'recommendation': issue.get('recommendation', 'Increase contrast to meet the enhanced requirements')
                    })
                
                # If no issues but analysis was performed, add a passing result
                if not issues and analysis.get("passes_criterion", False):
                    issues.clear()
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.6',
                    'criterion_name': 'Contrast (Enhanced)',
                    'level': 'AAA',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.6',
                'criterion_name': 'Contrast (Enhanced)',
                'level': 'AAA',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.6',
            'criterion_name': 'Contrast (Enhanced)',
            'level': 'AAA',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Color Contrast (Enhanced) Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")


    return issues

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
    issues = checker.check_visual_presentation()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Audio Control Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check1_4_9_ImagesOfTextNoException")
def check_images_of_text_no_exception(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.9 Images of Text (No Exception) (Level AAA)
    Images of text are only used for pure decoration or where a particular presentation 
    of text is essential to the information being conveyed.
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.9', 
                'criterion_name': 'Images of Text (No Exception)',
                'level': 'AAA',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for images of text analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.9', 
                'criterion_name': 'Images of Text (No Exception)',
                'level': 'AAA',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.9
    prompt = """
    Analyze this screenshot for WCAG 1.4.9 Images of Text (No Exception) compliance.
    
    WCAG 1.4.9 is a stricter version of 1.4.5 that requires that images of text are ONLY used for:
    - Pure decoration (not conveying information)
    - Cases where the particular presentation is essential to the information being conveyed (like logos)
    
    Unlike 1.4.5, this criterion has NO exception for text that can be visually customized.
    
    Please identify ANY instances where text appears to be embedded in images rather than using HTML text, regardless of whether it might be customizable. For each issue:
    1. Describe where in the image the text-as-image appears
    2. Note what the text says if readable
    3. Determine if it is purely decorative or if the particular presentation is essential
    4. Suggest how it could be fixed
    
    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {
        "text_image_issues": [
            {
                "location": "Description of where in the image",
                "text_content": "The text content if readable",
                "is_decorative_or_essential": true/false, 
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true/false,
        "summary": "Brief summary of overall images of text compliance"
    }
    """
    
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    # Using Claude 3.7 Sonnet
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                text_image_issues = analysis.get("text_image_issues", [])
                for issue in text_image_issues:
                    # For 1.4.9, we ONLY allow decorative or essential text
                    # So we report all issues that aren't marked as decorative or essential
                    if not issue.get("is_decorative_or_essential", False):
                        issues.append({
                            'criterion': '1.4.9',
                            'criterion_name': 'Images of Text (No Exception)',
                            'level': 'AAA',
                            'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                            'issue': "Text embedded in image that is neither purely decorative nor essential",
                            'recommendation': issue.get('recommendation', 'Replace all non-essential images of text with actual text styled with CSS')
                        })
                
                # If no issues but analysis was performed, add a passing result (aka list is passed as empty)
                if not issues and analysis.get("passes_criterion", False):
                    issues.clear()
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.9',
                    'criterion_name': 'Images of Text (No Exception)',
                    'level': 'AAA',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.9',
                'criterion_name': 'Images of Text (No Exception)',
                'level': 'AAA',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.9',
            'criterion_name': 'Images of Text (No Exception)',
            'level': 'AAA',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Images of Text (No Exception) Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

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
    issues = checker.check_reflow()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Reflow Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("Check1_4_11_NonTextContrast")
def check_non_text_contrast(source=None, api_key: str = "") -> List[Dict[str, Any]]:
    """
    Check SC 1.4.11 Non-text Contrast (Level AA)
    The visual presentation of UI components and graphical objects has a contrast ratio of at least 3:1
    against adjacent color(s).
    
    Args:
        source: URL or browser instance to analyze
        api_key: API key for Claude vision analysis
        
    Returns:
        List of issues found
    """
    issues = []
    
    # Check if we have necessary inputs
    if not api_key:
        return [{'criterion': '1.4.11',
                'criterion_name': 'Non-text Contrast',
                'level': 'AA',
                'element_info': 'Missing API key',
                'issue': 'Claude API key is required for non-text contrast analysis',
                'recommendation': 'Provide a valid Claude API key to enable visual analysis'}]
    
    # Try to capture screenshot
    screenshot = None
    
    # Check if we're in a Robot Framework context
    try:
        from robot.libraries.BuiltIn import BuiltIn
        robot_context = True
    except ImportError:
        robot_context = False
    
    if robot_context:
        try:
            # Get the current library instance
            builtin = BuiltIn()
            
            # Try Browser library first
            try:
                browser_lib = builtin.get_library_instance('Browser')
                if browser_lib:
                    # Get screenshot path
                    screenshot_path = browser_lib.take_screenshot()
                    with open(screenshot_path, "rb") as img_file:
                        screenshot = base64.b64encode(img_file.read()).decode('utf-8')
            except Exception as browser_error:
                logger.debug(f"Could not take screenshot using Browser library: {str(browser_error)}")
                
            # If Browser library failed, try SeleniumLibrary
            if not screenshot:
                try:
                    sel_lib = builtin.get_library_instance('SeleniumLibrary')
                    if sel_lib:
                        screenshot_path = sel_lib.capture_page_screenshot('temp_screenshot.png')
                        with open(screenshot_path, "rb") as img_file:
                            screenshot = base64.b64encode(img_file.read()).decode('utf-8')
                except Exception as sel_error:
                    logger.debug(f"Could not take screenshot using SeleniumLibrary: {str(sel_error)}")
        except Exception as e:
            logger.warning(f"Error capturing screenshot in Robot Framework context: {str(e)}")
    
    # If we're not in Robot Framework or the above methods failed
    if not screenshot:
        # If source is a URL, use requests to get it
        if isinstance(source, str) and (source.startswith('http://') or source.startswith('https://')):
            try:
                import selenium.webdriver as webdriver
                from selenium.webdriver.chrome.options import Options
                from selenium.webdriver.chrome.service import Service
                
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--window-size=1920,1080')
                
                driver = webdriver.Chrome(options=options)
                driver.get(source)
                screenshot = driver.get_screenshot_as_base64()
                driver.quit()
            except Exception as e:
                logger.warning(f"Error capturing screenshot with Selenium: {str(e)}")
                
        # Try to handle if source is a WebDriver instance
        elif hasattr(source, 'get_screenshot_as_base64'):
            try:
                screenshot = source.get_screenshot_as_base64()
            except Exception as e:
                logger.warning(f"Error capturing screenshot from WebDriver: {str(e)}")
    
    # If we still don't have a screenshot, return an error
    if not screenshot:
        return [{'criterion': '1.4.11',
                'criterion_name': 'Non-text Contrast',
                'level': 'AA',
                'element_info': 'Screenshot capture failed',
                'issue': 'Unable to capture screenshot for analysis',
                'recommendation': 'Provide a URL, active browser instance, or ensure a browser is open in Robot Framework'}]
    
    # Prepare the Claude API prompt specifically for WCAG 1.4.11
    prompt = """
    Analyze this screenshot for WCAG 1.4.11 Non-text Contrast compliance.
    
    For WCAG 1.4.11, the visual presentation of the following components must have a contrast ratio of at least 3:1 against adjacent colors:
    
    1. User Interface Components:
       - Visual information required to identify UI components and states (except for inactive components)
       - This includes form controls, buttons, focus indicators, and component boundaries
    
    2. Graphical Objects:
       - Parts of graphics required to understand the content
       - This includes charts, graphs, icons, and other visual elements that convey information
    
    Please identify any UI components or graphical objects that fail to meet this contrast requirement. For each issue:
    1. Describe where in the image the component or graphic appears
    2. Describe what type of UI element or graphic it is (button, icon, chart element, etc.)
    3. Estimate the actual contrast ratio if possible
    4. Provide a specific recommendation to fix the issue
    
    Return ONLY a valid JSON object with the following structure, with no additional text, no code block formatting, and no explanation:
    {
        "non_text_contrast_issues": [
            {
                "location": "Description of where in the image",
                "element_type": "Type of element (button, icon, chart, etc.)",
                "estimated_ratio": "2:1", 
                "severity": "low/medium/high",
                "recommendation": "Specific recommendation to fix the issue"
            }
        ],
        "passes_criterion": true/false,
        "summary": "Brief summary of overall non-text contrast compliance"
    }
    
    If you cannot perform the analysis properly for any reason, return a JSON with an "error" field explaining why.
    """
    
    # Set up the API request
    headers = {
        "x-api-key": api_key,
        "content-type": "application/json",
        "anthropic-version": "2023-06-01"
    }
    
    # Create the message content with both text and image
    payload = {
        "model": "claude-3-7-sonnet-20250219",
        "max_tokens": 1000,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image", 
                        "source": {
                            "type": "base64", 
                            "media_type": "image/png",
                            "data": screenshot.split("base64,")[1] if "base64," in screenshot else screenshot
                        }
                    }
                ]
            }
        ],
        "temperature": 0.0
    }
    
    # Make the API call
    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=payload
        )
        
        # Check response status
        if response.status_code == 200:
            result = response.json()
            # Extract the content from Claude's response
            content = result.get("content", [{}])[0].get("text", "{}")
            
            try:
                # Parse the JSON response
                analysis = json.loads(content)
                
                # Convert Claude's findings to our standard format
                non_text_contrast_issues = analysis.get("non_text_contrast_issues", [])
                for issue in non_text_contrast_issues:
                    issues.append({
                        'criterion': '1.4.11',
                        'criterion_name': 'Non-text Contrast',
                        'level': 'AA',
                        'element_info': f"Location: {issue.get('location', 'Unknown')}, Element: {issue.get('element_type', 'Unknown')}",
                        'issue': f"UI component or graphical object with estimated contrast ratio of {issue.get('estimated_ratio', 'unknown')} (below required 3:1)",
                        'recommendation': issue.get('recommendation', 'Increase contrast to at least 3:1 against adjacent colors')
                    })
                
                # If no issues but analysis was performed, add a passing result (aka empty list is passed)
                if not issues and analysis.get("passes_criterion", False):
                    issues.clear()
            except json.JSONDecodeError:
                issues.append({
                    'criterion': '1.4.11',
                    'criterion_name': 'Non-text Contrast',
                    'level': 'AA',
                    'element_info': 'API Response',
                    'issue': 'Failed to parse Claude API response',
                    'recommendation': 'Check API response format and try again'
                })
        else:
            issues.append({
                'criterion': '1.4.11',
                'criterion_name': 'Non-text Contrast',
                'level': 'AA',
                'element_info': f'API Status: {response.status_code}',
                'issue': f'Claude API request failed: {response.text}',
                'recommendation': 'Check API key and request format'
            })
    except Exception as e:
        issues.append({
            'criterion': '1.4.11',
            'criterion_name': 'Non-text Contrast',
            'level': 'AA',
            'element_info': 'API Request',
            'issue': f'Error calling Claude API: {str(e)}',
            'recommendation': 'Check network connection and API configuration'
        })
    
    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Non Text Contrast Issues Found")
        print("=============================\n")
        print(f"Total issues found: {len(issues)}\n")
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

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
    issues = checker.check_content_on_hover_or_focus()

    # Print formatted results if there are any issues
    if issues:
        print("\nWCAG 2.1 Reflow Issues Found")
        print("=============================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {len(issues)}\n")
        for idx, issue in enumerate(issues, 1):
            print(f"{idx}. Issue: {issue['issue']}")
            print(f"   Element: {issue['element_info']}")
            print(f"   Recommendation: {issue['recommendation']}\n")

    return issues

@keyword("VerifyGuideline1_4_ComplianceA")
def check_distinguishable_level_a(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level A distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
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
    
    checker = DistinguishableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('A', screenshot)
    results = checker.run_all_checks(screenshot)
    
    # Filter results to only include Level A criteria
    level_a_criteria = ['1.4.1_Use_of_Color', '1.4.2_Audio_Control']
    filtered_results = {k: v for k, v in results.items() if k in level_a_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Distinguishable Accessibility Issues Found (Level A)")
        print("====================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.4.1_Use_of_Color': "https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html",
            '1.4.2_Audio_Control': "https://www.w3.org/WAI/WCAG21/Understanding/audio-control.html"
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
        print("\nNo WCAG 2.1 Level A distinguishable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('A', screenshot)
    return {**compliance, 'report': report}


@keyword("VerifyGuideline1_4_ComplianceAA")
def check_distinguishable_level_aa(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AA distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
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
    
    checker = DistinguishableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AA', screenshot)
    results = checker.run_all_checks(screenshot)
    
    # Filter results to include Level A and AA criteria
    level_aa_criteria = [
        '1.4.1_Use_of_Color', '1.4.2_Audio_Control', '1.4.3_Contrast_Minimum', 
        '1.4.4_Resize_Text', '1.4.5_Images_of_Text', '1.4.10_Reflow',
        '1.4.11_Non_Text_Contrast', '1.4.12_Text_Spacing', '1.4.13_Content_on_Hover_or_Focus'
    ]
    filtered_results = {k: v for k, v in results.items() if k in level_aa_criteria}
    
    # Count total issues
    total_issues = sum(len(issues) for issues in filtered_results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Distinguishable Accessibility Issues Found (Level AA)")
        print("=====================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.4.1_Use_of_Color': "https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html",
            '1.4.2_Audio_Control': "https://www.w3.org/WAI/WCAG21/Understanding/audio-control.html",
            '1.4.3_Contrast_Minimum': "https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html",
            '1.4.4_Resize_Text': "https://www.w3.org/WAI/WCAG21/Understanding/resize-text.html",
            '1.4.5_Images_of_Text': "https://www.w3.org/WAI/WCAG21/Understanding/images-of-text.html",
            '1.4.10_Reflow': "https://www.w3.org/WAI/WCAG21/Understanding/reflow.html",
            '1.4.11_Non_Text_Contrast': "https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html",
            '1.4.12_Text_Spacing': "https://www.w3.org/WAI/WCAG21/Understanding/text-spacing.html",
            '1.4.13_Content_on_Hover_or_Focus': "https://www.w3.org/WAI/WCAG21/Understanding/content-on-hover-or-focus.html"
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
        print("\nNo WCAG 2.1 Level AA distinguishable accessibility issues found.")
        print(f"URL: {url}")
        print("All checks passed!\n")
    
    report = checker.generate_compliance_report('AA', screenshot)
    return {**compliance, 'report': report}

@keyword("VerifyGuideline1_4_ComplianceAAA")
def check_distinguishable_level_aaa(source=None, html_content: str = "", url: str = "", api_key: str = "", screenshot: str = None) -> Dict[str, Union[bool, str]]:
    """
    Check if the HTML content passes WCAG 2.1 Level AAA distinguishable accessibility requirements.
    
    Args:
        source: Source to extract HTML from (URL, file path, or browser instance)
        html_content: HTML content to analyze (used if source is not provided)
        url: URL of the web page (for reference, used if source is not provided)
        api_key: Optional API key for Claude vision analysis
        screenshot: Base64-encoded screenshot of the page (optional)
        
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
    
    checker = DistinguishableChecker(html_content, url, api_key)
    compliance = checker.check_compliance_level('AAA', screenshot)
    results = checker.run_all_checks(screenshot)
    
    # Count total issues
    total_issues = sum(len(issues) for issues in results.values())
    
    # Print formatted results if there are any issues
    if total_issues > 0:
        print("\nWCAG 2.1 Distinguishable Accessibility Issues Found (Level AAA)")
        print("======================================================\n")
        print(f"URL: {url}")
        print(f"Total issues found: {total_issues}\n")
        
        # Define WCAG references for each criterion
        wcag_refs = {
            '1.4.1_Use_of_Color': "https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html",
            '1.4.2_Audio_Control': "https://www.w3.org/WAI/WCAG21/Understanding/audio-control.html",
            '1.4.3_Contrast_Minimum': "https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html",
            '1.4.4_Resize_Text': "https://www.w3.org/WAI/WCAG21/Understanding/resize-text.html",
            '1.4.5_Images_of_Text': "https://www.w3.org/WAI/WCAG21/Understanding/images-of-text.html",
            '1.4.6_Contrast_Enhanced': "https://www.w3.org/WAI/WCAG21/Understanding/contrast-enhanced.html",
            '1.4.8_Visual_Presentation': "https://www.w3.org/WAI/WCAG21/Understanding/visual-presentation.html",
            '1.4.9_Images_of_Text_No_Exception': "https://www.w3.org/WAI/WCAG21/Understanding/images-of-text-no-exception.html",
            '1.4.10_Reflow': "https://www.w3.org/WAI/WCAG21/Understanding/reflow.html",
            '1.4.11_Non_Text_Contrast': "https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html",
            '1.4.12_Text_Spacing': "https://www.w3.org/WAI/WCAG21/Understanding/text-spacing.html",
            '1.4.13_Content_on_Hover_or_Focus': "https://www.w3.org/WAI/WCAG21/Understanding/content-on-hover-or-focus.html"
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
        print("\nNo WCAG 2.1 Level AAA distinguishable accessibility issues found.")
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
    
    report = checker.generate_compliance_report('AAA', screenshot)
    return {**compliance, 'report': report}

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
        
    def check_use_of_color(self, screenshot: str = None) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.1 Use of Color (Level A)
        Color is not used as the only visual means of conveying information, indicating an action,
        prompting a response, or distinguishing a visual element.
        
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
            vision_issues = self._analyze_color_usage_with_vision(screenshot)
            if vision_issues:
                return vision_issues
        
        # Standard HTML analysis (original implementation)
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
        
        # Continue with other checks from the original implementation...
        # 2. Check for form elements with color-based indication
        # 3. Check for charts and graphs
        # 4. Check for status indicators
        
        return issues

    def _analyze_color_usage_with_vision(self, screenshot: str) -> List[Dict[str, Any]]:
        """
        Use Claude vision to analyze color usage in a screenshot.
        
        Args:
            screenshot: Base64-encoded screenshot of the page
            
        Returns:
            List of issues found
        """
        issues = []
        
        # Prepare prompt for Claude
        if not screenshot:
            return issues
            
        prompt = """
        Analyze this screenshot for WCAG 1.4.1 Use of Color compliance.
        
        For WCAG 1.4.1, color should not be used as the only visual means of conveying information, 
        indicating an action, prompting a response, or distinguishing a visual element.
        
        Look for:
        1. Links that are only distinguished by color (no underline, icon, etc.)
        2. Form fields that show errors only through red color
        3. Charts or graphs that rely solely on color for data differentiation
        4. Status indicators that only use color (green/red/yellow) without text or icons
        5. Instructions that refer to color without additional cues ("click the red button")
        
        For each issue:
        1. Describe where in the image the problem appears
        2. Explain what information is conveyed only through color
        3. Suggest how it could be fixed
        
        Return your findings as a JSON object with the following structure:
        {
            "color_issues": [
                {
                    "location": "Description of where in the image",
                    "element_type": "link/form/chart/status/instruction",
                    "issue": "Description of how color is the only means of conveying information", 
                    "severity": "low/medium/high",
                    "recommendation": "Specific recommendation to fix the issue"
                }
            ],
            "passes_criterion": true/false,
            "summary": "Brief summary of overall color usage compliance"
        }
        
        If you cannot perform the analysis properly for any reason, return a JSON with an "error" field explaining why.
        """
        
        # For vision API, we need the base64 image data
        if 'data:image/' in screenshot:
            image_data = screenshot
        else:
            image_data = f"data:image/jpeg;base64,{screenshot}"
        
        # Call Claude API with image
        result = self.call_claude_api(image_data, "1.4.1", "vision")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': '1.4.1',
                'criterion_name': 'Use of Color',
                'level': 'A',
                'element_info': 'API Error',
                'issue': f"Error analyzing color usage: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again, or perform manual color analysis'
            })
            return issues
        
        # Process API response for color issues
        color_issues = result.get("color_issues", [])
        
        for issue in color_issues:
            issues.append({
                'criterion': '1.4.1',
                'criterion_name': 'Use of Color',
                'level': 'A',
                'element_info': f"Location: {issue.get('location', 'Unknown')}, Element: {issue.get('element_type', 'Unknown')}",
                'issue': issue.get('issue', 'Color is used as the only visual means of conveying information'),
                'recommendation': issue.get('recommendation', 'Provide additional visual cues beyond color')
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
        
        return issues

    def check_text_spacing(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.12 Text Spacing (Level AA)
        In content implemented using markup languages that support the following text style properties, no loss
        of content or functionality occurs by setting all of the following and by changing
        no other style property:
        - Line height (line spacing) to at least 1.5 times the font size
        - Spacing following paragraphs to at least 2 times the font size
        - Letter spacing (tracking) to at least 0.12 times the font size
        - Word spacing to at least 0.16 times the font size
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # 1. Check for CSS that overrides text spacing properties with !important
        style_elements = self.soup.find_all('style')
        for style in style_elements:
            if not style.string:
                continue
                
            css = style.string.lower()
            
            # Check for !important declarations that might interfere with text spacing
            if ('line-height' in css and '!important' in css) or \
               ('letter-spacing' in css and '!important' in css) or \
               ('word-spacing' in css and '!important' in css) or \
               ('margin-bottom' in css and '!important' in css):
                issues.append({
                    'criterion': '1.4.12',
                    'criterion_name': 'Text Spacing',
                    'level': 'AA',
                    'element_info': str(style)[:100] + ('...' if len(str(style)) > 100 else ''),
                    'issue': 'CSS contains !important declarations that may prevent text spacing adjustments',
                    'recommendation': 'Remove !important from text spacing properties to allow user stylesheets to override them'
                })
        
        # 2. Check for inline styles that might interfere with text spacing
        elements_with_spacing_styles = []
        
        # Find elements with specific inline style properties
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and any(prop in tag['style'].lower() for prop in ['line-height', 'letter-spacing', 'word-spacing', 'margin'])):
            style = element['style'].lower()
            
            # Check for explicit fixed or restricted values with !important
            has_spacing_override = False
            
            if 'line-height:' in style and '!important' in style:
                has_spacing_override = True
            elif 'letter-spacing:' in style and '!important' in style:
                has_spacing_override = True
            elif 'word-spacing:' in style and '!important' in style:
                has_spacing_override = True
            elif 'margin-bottom:' in style and '!important' in style:
                has_spacing_override = True
                
            if has_spacing_override:
                elements_with_spacing_styles.append(element)
        
        for element in elements_with_spacing_styles:
            issues.append({
                'criterion': '1.4.12',
                'criterion_name': 'Text Spacing',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element has inline styles with !important that may prevent text spacing adjustments',
                'recommendation': 'Remove !important from text spacing properties in inline styles'
            })
        
        # 3. Check for text containers with fixed height and overflow: hidden
        fixed_height_elements = []
        
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and 'height:' in tag['style'].lower()):
            style = element['style'].lower()
            
            # Check for fixed height with overflow hidden
            if 'height:' in style and 'px' in style and ('overflow: hidden' in style or 'overflow:hidden' in style):
                # Only include elements that might contain text
                if element.name in ['p', 'div', 'span', 'article', 'section', 'li', 'td', 'th', 'blockquote'] or element.get_text().strip():
                    fixed_height_elements.append(element)
        
        for element in fixed_height_elements:
            issues.append({
                'criterion': '1.4.12',
                'criterion_name': 'Text Spacing',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element has fixed height with overflow:hidden which may clip text when spacing is increased',
                'recommendation': 'Use min-height instead of height, or remove overflow:hidden to allow content to expand'
            })
        
        # 4. Check for text containers with fixed width and no wrap
        fixed_width_nowrap_elements = []
        
        for element in self.soup.find_all(lambda tag: tag.has_attr('style') and 'width:' in tag['style'].lower()):
            style = element['style'].lower()
            
            # Check for fixed width with white-space: nowrap
            if 'width:' in style and 'px' in style and ('white-space: nowrap' in style or 'white-space:nowrap' in style):
                # Only include elements that might contain text
                if element.name in ['p', 'div', 'span', 'article', 'section', 'li', 'td', 'th', 'blockquote'] or element.get_text().strip():
                    fixed_width_nowrap_elements.append(element)
        
        for element in fixed_width_nowrap_elements:
            issues.append({
                'criterion': '1.4.12',
                'criterion_name': 'Text Spacing',
                'level': 'AA',
                'element_info': str(element)[:100] + ('...' if len(str(element)) > 100 else ''),
                'issue': 'Element has fixed width with white-space:nowrap which may cause horizontal overflow when letter/word spacing is increased',
                'recommendation': 'Remove white-space:nowrap or use min-width instead of width'
            })
        
        return issues

    def check_content_on_hover_or_focus(self) -> List[Dict[str, Any]]:
        """
        Check SC 1.4.13 Content on Hover or Focus (Level AA)
        Where receiving and then removing pointer hover or keyboard focus triggers additional content
        to become visible and then hidden, the following are true:
        - Dismissible: A mechanism is available to dismiss the additional content without moving pointer hover or keyboard focus
        - Hoverable: If pointer hover can trigger the additional content, then the pointer can be moved over the additional content without the additional content disappearing
        - Persistent: The additional content remains visible until the hover or focus trigger is removed, the user dismisses it, or its information is no longer valid
        
        Returns:
            List of issues found
        """
        issues = []
        
        if not self.soup:
            logger.warning("No HTML content provided to analyze")
            return issues
        
        # 1. Look for tooltip-like elements
        tooltips = self.soup.select('[class*="tooltip"], [class*="popover"], [role="tooltip"], [data-toggle="tooltip"], [data-toggle="popover"]')
        
        for tooltip in tooltips:
            # Check for dismissible mechanism
            has_dismiss_button = bool(tooltip.select('button, [role="button"], .close, .dismiss, [class*="close"], [class*="dismiss"]'))
            
            # Check for hover persistence
            has_hover_persistence = False
            if tooltip.has_attr('class'):
                classes = tooltip['class'] if isinstance(tooltip['class'], list) else tooltip['class'].split()
                persistence_indicators = ['persistent', 'hover', 'focus-within', 'focus']
                has_hover_persistence = any(indicator in class_name.lower() for class_name in classes for indicator in persistence_indicators)
            
            if not (has_dismiss_button or has_hover_persistence):
                issues.append({
                    'criterion': '1.4.13',
                    'criterion_name': 'Content on Hover or Focus',
                    'level': 'AA',
                    'element_info': str(tooltip)[:100] + ('...' if len(str(tooltip)) > 100 else ''),
                    'issue': 'Tooltip-like element may lack dismissal mechanism or hover persistence',
                    'recommendation': 'Ensure tooltips can be dismissed without moving focus and can be hovered without disappearing'
                })
        
        # 2. Look for dropdown menus
        dropdowns = self.soup.select('.dropdown, .dropdown-menu, [aria-haspopup="true"], [class*="dropdown"], [role="menu"]')
        
        for dropdown in dropdowns:
            # Check for dismissible mechanism
            has_dismiss_button = bool(dropdown.select('button, [role="button"], .close, .dismiss, [class*="close"], [class*="dismiss"]'))
            
            # Check for ESC key handling (common for dismissable dropdowns)
            has_keydown_handler = dropdown.has_attr('onkeydown') or dropdown.has_attr('onkeyup') or dropdown.find_parent(attrs={'onkeydown': True}) or dropdown.find_parent(attrs={'onkeyup': True})
            
            if not (has_dismiss_button or has_keydown_handler):
                issues.append({
                    'criterion': '1.4.13',
                    'criterion_name': 'Content on Hover or Focus',
                    'level': 'AA',
                    'element_info': str(dropdown)[:100] + ('...' if len(str(dropdown)) > 100 else ''),
                    'issue': 'Dropdown menu may lack dismissal mechanism',
                    'recommendation': 'Ensure dropdown menus can be dismissed with ESC key or by clicking a close button'
                })
        
        # 3. Check for modal dialogs that might be triggered by hover/focus
        modals = self.soup.select('.modal, [role="dialog"], [aria-modal="true"], [class*="modal"], [class*="popup"], [class*="lightbox"]')
        
        for modal in modals:
            # Check for dismissible mechanism
            has_dismiss_button = bool(modal.select('button, [role="button"], .close, .dismiss, [class*="close"], [class*="dismiss"]'))
            
            if not has_dismiss_button:
                issues.append({
                    'criterion': '1.4.13',
                    'criterion_name': 'Content on Hover or Focus',
                    'level': 'AA',
                    'element_info': str(modal)[:100] + ('...' if len(str(modal)) > 100 else ''),
                    'issue': 'Modal dialog may lack dismissal mechanism',
                    'recommendation': 'Ensure modal dialogs have a close button and can be dismissed with ESC key'
                })
        
        # 4. Look for elements with hover effects in CSS
        elements_with_hover = []
        
        # Check style elements for hover pseudoclasses
        for style in self.soup.find_all('style'):
            if not style.string:
                continue
                
            css = style.string.lower()
            
            # Check for hover effects that might show/hide content
            if ':hover' in css and ('display:' in css or 'visibility:' in css or 'opacity:' in css):
                # This is a very basic check; in a real implementation, we'd need CSS parsing
                issues.append({
                    'criterion': '1.4.13',
                    'criterion_name': 'Content on Hover or Focus',
                    'level': 'AA',
                    'element_info': str(style)[:100] + ('...' if len(str(style)) > 100 else ''),
                    'issue': 'CSS contains hover effects that may show/hide content',
                    'recommendation': 'Ensure hover-revealed content is dismissible, hoverable, and persistent'
                })
        
        return issues

    def _analyze_contrast_with_vision(self, screenshot: str, criterion: str, normal_text_ratio: str, large_text_ratio: str) -> List[Dict[str, Any]]:
        """
        Use Claude vision to analyze contrast in a screenshot.
        
        Args:
            screenshot: Base64-encoded screenshot of the page
            criterion: The WCAG criterion being checked
            normal_text_ratio: Required contrast ratio for normal text
            large_text_ratio: Required contrast ratio for large text
            
        Returns:
            List of issues found
        """
        issues = []
        
        # Prepare prompt for Claude
        if not screenshot:
            return issues
            
        prompt = f"""
        Analyze this screenshot for WCAG {criterion} compliance regarding contrast.
        
        For {criterion}, the contrast requirements are:
        - Normal text must have a contrast ratio of at least {normal_text_ratio} against its background
        - Large text must have a contrast ratio of at least {large_text_ratio} against its background
        
        Identify any text that fails to meet these contrast requirements. For each issue:
        1. Describe where in the image the problem appears
        2. Estimate the actual contrast ratio if possible
        3. Indicate if it's normal or large text
        
        Exclude from your analysis:
        - Logos or brand names
        - Text that appears to be purely decorative or not meant to be read
        - Disabled UI elements
        
        Return your findings as a JSON object with the following structure:
        {{
            "contrast_issues": [
                {{
                    "location": "Description of where in the image (e.g., top navigation bar, footer, main content)",
                    "text_content": "The text content if readable",
                    "estimated_ratio": "2.5:1", 
                    "text_size": "normal/large",
                    "severity": "low/medium/high",
                    "recommendation": "Specific recommendation to fix the issue"
                }}
            ],
            "passes_criterion": true/false,
            "summary": "Brief summary of overall contrast compliance"
        }}
        
        If you cannot perform the analysis properly for any reason, return a JSON with an "error" field explaining why.
        """
        
        # For vision API, we need the base64 image data
        if 'data:image/' in screenshot:
            image_data = screenshot
        else:
            image_data = f"data:image/jpeg;base64,{screenshot}"
        
        # Call Claude API with image
        result = self.call_claude_api(image_data, criterion, "vision")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': criterion,
                'criterion_name': 'Contrast Analysis',
                'level': 'AA' if criterion == '1.4.3' else 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing contrast: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again, or perform manual contrast analysis'
            })
            return issues
        
        # Process API response for contrast issues
        contrast_issues = result.get("contrast_issues", [])
        
        for issue in contrast_issues:
            issues.append({
                'criterion': criterion,
                'criterion_name': 'Contrast (Minimum)' if criterion == '1.4.3' else 'Contrast (Enhanced)',
                'level': 'AA' if criterion == '1.4.3' else 'AAA',
                'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                'issue': f"{issue.get('text_size', 'Text').capitalize()} text with estimated contrast ratio of {issue.get('estimated_ratio', 'unknown')} (below required {normal_text_ratio} for normal text, {large_text_ratio} for large text)",
                'recommendation': issue.get('recommendation', 'Increase contrast to meet the required ratio')
            })
        
        return issues

    def _analyze_images_of_text_with_vision(self, screenshot: str, criterion: str) -> List[Dict[str, Any]]:
        """
        Use Claude vision to analyze images of text in a screenshot.
        
        Args:
            screenshot: Base64-encoded screenshot of the page
            criterion: The WCAG criterion being checked
            
        Returns:
            List of issues found
        """
        issues = []
        
        # Prepare prompt for Claude
        if not screenshot:
            return issues
            
        criterion_name = "Images of Text" if criterion == "1.4.5" else "Images of Text (No Exception)"
        restrictions = "" if criterion == "1.4.9" else "(exceptions for customizable images and essential presentations)"
        
        prompt = f"""
        Analyze this screenshot for WCAG {criterion} compliance regarding images of text.
        
        For {criterion} {criterion_name} {restrictions}, text should be used instead of images of text
        except for logos or cases where a particular presentation of text is essential to the information.
        
        Identify any instances where text appears to be embedded in images rather than rendered as HTML text.
        For each issue:
        1. Describe where in the image the text-as-image appears
        2. Note what the text says if readable
        3. Determine if it's likely essential or could be replaced with actual text
        
        Return your findings as a JSON object with the following structure:
        {{
            "text_image_issues": [
                {{
                    "location": "Description of where in the image",
                    "text_content": "The text content if readable",
                    "appears_essential": true/false,
                    "recommendation": "Specific recommendation to fix the issue"
                }}
            ],
            "passes_criterion": true/false,
            "summary": "Brief summary of overall compliance"
        }}
        
        If you cannot perform the analysis properly for any reason, return a JSON with an "error" field explaining why.
        """
        
        # For vision API, we need the base64 image data
        if 'data:image/' in screenshot:
            image_data = screenshot
        else:
            image_data = f"data:image/jpeg;base64,{screenshot}"
        
        # Call Claude API with image
        result = self.call_claude_api(image_data, criterion, "vision")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': criterion,
                'criterion_name': criterion_name,
                'level': 'AA' if criterion == '1.4.5' else 'AAA',
                'element_info': 'API Error',
                'issue': f"Error analyzing images of text: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again, or perform manual analysis'
            })
            return issues
        
        # Process API response for images of text issues
        text_image_issues = result.get("text_image_issues", [])
        
        for issue in text_image_issues:
            # For 1.4.9, ignore "essential" cases since there are no exceptions
            if criterion == "1.4.9" or not issue.get('appears_essential', False):
                issues.append({
                    'criterion': criterion,
                    'criterion_name': criterion_name,
                    'level': 'AA' if criterion == '1.4.5' else 'AAA',
                    'element_info': f"Location: {issue.get('location', 'Unknown')}, Text: {issue.get('text_content', 'Unknown')}",
                    'issue': f"Text appears to be embedded in an image rather than using HTML text",
                    'recommendation': issue.get('recommendation', 'Replace image of text with actual text styled with CSS')
                })
        
        return issues

    def _analyze_non_text_contrast_with_vision(self, screenshot: str, criterion: str, required_ratio: str) -> List[Dict[str, Any]]:
        """
        Use Claude vision to analyze non-text contrast in a screenshot.
        
        Args:
            screenshot: Base64-encoded screenshot of the page
            criterion: The WCAG criterion being checked
            required_ratio: Required contrast ratio for UI components and graphical objects
            
        Returns:
            List of issues found
        """
        issues = []
        
        # Prepare prompt for Claude
        if not screenshot:
            return issues
            
        prompt = f"""
        Analyze this screenshot for WCAG {criterion} compliance regarding non-text contrast.
        
        For {criterion}, UI components (like buttons, form controls, focus indicators) and graphical objects
        (like icons, charts, infographics) must have a contrast ratio of at least {required_ratio} against adjacent colors.
        
        Identify any UI components or graphical objects that fail to meet this contrast requirement. For each issue:
        1. Describe where in the image the component or graphic appears
        2. Describe what type of UI element or graphic it is
        3. Estimate the actual contrast ratio if possible
        
        Focus on:
        - Buttons, form controls, and interactive elements
        - Icons and graphical UI elements
        - Focus indicators and boundary indicators
        - Information conveyed through graphics or charts
        
        Return your findings as a JSON object with the following structure:
        {{
            "non_text_contrast_issues": [
                {{
                    "location": "Description of where in the image",
                    "element_type": "Type of element (button, icon, etc.)",
                    "estimated_ratio": "2:1", 
                    "severity": "low/medium/high",
                    "recommendation": "Specific recommendation to fix the issue"
                }}
            ],
            "passes_criterion": true/false,
            "summary": "Brief summary of overall non-text contrast compliance"
        }}
        
        If you cannot perform the analysis properly for any reason, return a JSON with an "error" field explaining why.
        """
        
        # For vision API, we need the base64 image data
        if 'data:image/' in screenshot:
            image_data = screenshot
        else:
            image_data = f"data:image/jpeg;base64,{screenshot}"
        
        # Call Claude API with image
        result = self.call_claude_api(image_data, criterion, "vision")
        
        # Check for API error
        if "error" in result:
            issues.append({
                'criterion': criterion,
                'criterion_name': 'Non-text Contrast',
                'level': 'AA',
                'element_info': 'API Error',
                'issue': f"Error analyzing non-text contrast: {result.get('message', 'API call failed')}",
                'recommendation': 'Check API key and try again, or perform manual contrast analysis'
            })
            return issues
        
        # Process API response for non-text contrast issues
        non_text_contrast_issues = result.get("non_text_contrast_issues", [])
        
        for issue in non_text_contrast_issues:
            issues.append({
                'criterion': criterion,
                'criterion_name': 'Non-text Contrast',
                'level': 'AA',
                'element_info': f"Location: {issue.get('location', 'Unknown')}, Element: {issue.get('element_type', 'Unknown')}",
                'issue': f"UI component or graphical object with estimated contrast ratio of {issue.get('estimated_ratio', 'unknown')} (below required {required_ratio})",
                'recommendation': issue.get('recommendation', f'Increase contrast to at least {required_ratio}')
            })
        
        return issues
        
    def run_all_checks(self, screenshot: str = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Run all distinguishable accessibility checks and return consolidated results.
        
        Args:
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            Dictionary with results for each criterion
        """
        results = {
            '1.4.1_Use_of_Color': self.check_use_of_color(),
            '1.4.2_Audio_Control': self.check_audio_control(),
            '1.4.3_Contrast_Minimum': self.check_contrast_minimum(screenshot),
            '1.4.4_Resize_Text': self.check_resize_text(),
            '1.4.5_Images_of_Text': self.check_images_of_text(screenshot),
            '1.4.6_Contrast_Enhanced': self.check_contrast_enhanced(screenshot),
            '1.4.8_Visual_Presentation': self.check_visual_presentation(),
            '1.4.9_Images_of_Text_No_Exception': self.check_images_of_text_no_exception(screenshot),
            '1.4.10_Reflow': self.check_reflow(),
            '1.4.11_Non_Text_Contrast': self.check_non_text_contrast(screenshot),
            '1.4.12_Text_Spacing': self.check_text_spacing(),
            '1.4.13_Content_on_Hover_or_Focus': self.check_content_on_hover_or_focus()
        }
        return results
    
    def check_compliance_level(self, level: str, screenshot: str = None) -> Dict[str, bool]:
        """
        Check if the page complies with WCAG distinguishable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            Dictionary with test results for each criterion at the specified level
        """
        results = self.run_all_checks(screenshot)
        compliance = {}
        
        # Define which criteria apply to each level
        level_criteria = {
            'A': ['1.4.1_Use_of_Color', '1.4.2_Audio_Control'],
            'AA': ['1.4.1_Use_of_Color', '1.4.2_Audio_Control', '1.4.3_Contrast_Minimum', 
                  '1.4.4_Resize_Text', '1.4.5_Images_of_Text', '1.4.10_Reflow',
                  '1.4.11_Non_Text_Contrast', '1.4.12_Text_Spacing', '1.4.13_Content_on_Hover_or_Focus'],
            'AAA': ['1.4.1_Use_of_Color', '1.4.2_Audio_Control', '1.4.3_Contrast_Minimum', 
                   '1.4.4_Resize_Text', '1.4.5_Images_of_Text', '1.4.6_Contrast_Enhanced',
                    '1.4.8_Visual_Presentation', 
                   '1.4.9_Images_of_Text_No_Exception', '1.4.10_Reflow',
                   '1.4.11_Non_Text_Contrast', '1.4.12_Text_Spacing', '1.4.13_Content_on_Hover_or_Focus']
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
    
    def generate_report(self, include_html: bool = False, screenshot: str = None) -> str:
        """
        Generate a human-readable report of all distinguishable accessibility issues.
        
        Args:
            include_html: Whether to include HTML formatting in the report
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            Formatted report as string
        """
        results = self.run_all_checks(screenshot)
        
        # Count issues by level
        issue_count = {'A': 0, 'AA': 0, 'AAA': 0}
        for criterion, issues in results.items():
            for issue in issues:
                issue_count[issue['level']] += 1
        
        # Build report
        if include_html:
            report = f"<h1>Distinguishable Accessibility Report</h1>\n"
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
            report = "Distinguishable Accessibility Report\n"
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
    
    def generate_compliance_report(self, level: str, screenshot: str = None) -> str:
        """
        Generate a report of compliance with WCAG distinguishable accessibility at the specified level.
        
        Args:
            level: Compliance level to check ('A', 'AA', or 'AAA')
            screenshot: Base64-encoded screenshot of the page (optional)
            
        Returns:
            Formatted compliance report as string
        """
        compliance = self.check_compliance_level(level, screenshot)
        results = self.run_all_checks(screenshot)
        
        report = f"WCAG 2.1 Distinguishable Accessibility Level {level} Compliance Report\n"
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
            '1.4.1_Use_of_Color': "https://www.w3.org/WAI/WCAG21/Understanding/use-of-color.html",
            '1.4.2_Audio_Control': "https://www.w3.org/WAI/WCAG21/Understanding/audio-control.html",
            '1.4.3_Contrast_Minimum': "https://www.w3.org/WAI/WCAG21/Understanding/contrast-minimum.html",
            '1.4.4_Resize_Text': "https://www.w3.org/WAI/WCAG21/Understanding/resize-text.html",
            '1.4.5_Images_of_Text': "https://www.w3.org/WAI/WCAG21/Understanding/images-of-text.html",
            '1.4.6_Contrast_Enhanced': "https://www.w3.org/WAI/WCAG21/Understanding/contrast-enhanced.html",
            '1.4.8_Visual_Presentation': "https://www.w3.org/WAI/WCAG21/Understanding/visual-presentation.html",
            '1.4.9_Images_of_Text_No_Exception': "https://www.w3.org/WAI/WCAG21/Understanding/images-of-text-no-exception.html",
            '1.4.10_Reflow': "https://www.w3.org/WAI/WCAG21/Understanding/reflow.html",
            '1.4.11_Non_Text_Contrast': "https://www.w3.org/WAI/WCAG21/Understanding/non-text-contrast.html",
            '1.4.12_Text_Spacing': "https://www.w3.org/WAI/WCAG21/Understanding/text-spacing.html",
            '1.4.13_Content_on_Hover_or_Focus': "https://www.w3.org/WAI/WCAG21/Understanding/content-on-hover-or-focus.html"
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
            report += "Some aspects of distinguishable accessibility may require manual testing for complete verification.\n"
            
        return report

if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze distinguishable accessibility of HTML content.')
    parser.add_argument('input', help='HTML file to analyze, URL, or "current" to use the current page')
    parser.add_argument('--output', help='Output file for report (defaults to stdout)')
    parser.add_argument('--html', action='store_true', help='Generate HTML-formatted report')
    parser.add_argument('--level', choices=['A', 'AA', 'AAA'], default=None, 
                        help='Check compliance with specific WCAG level')
    parser.add_argument('--api-key', help='API key for Claude AI services')
    parser.add_argument('--criterion', choices=['1.4.1', '1.4.2', '1.4.3', '1.4.4', '1.4.5', '1.4.6', 
                                              '1.4.7', '1.4.8', '1.4.9', '1.4.10', '1.4.11', '1.4.12', '1.4.13'], 
                       help='Check a specific criterion')
    parser.add_argument('--screenshot', help='Path to screenshot file for visual analysis (optional)')
    
    args = parser.parse_args()
    
    try:
        # Process source
        source = args.input
        if source.lower() == 'current':
            source = None  # Will use get_current_page_html()
        
        # Process screenshot if provided
        screenshot_data = None
        if args.screenshot:
            try:
                import base64
                with open(args.screenshot, 'rb') as f:
                    screenshot_data = base64.b64encode(f.read()).decode('utf-8')
            except Exception as e:
                logger.error(f"Error loading screenshot: {e}")
                logger.info("Continuing without visual analysis")
        
        # Run specific criterion check if requested
        if args.criterion:
            criterion_methods = {
                '1.4.1': check_use_of_color,
                '1.4.2': check_audio_control,
                '1.4.3': check_contrast_minimum,
                '1.4.4': check_resize_text,
                '1.4.5': check_images_of_text,
                '1.4.6': check_contrast_enhanced,
                '1.4.8': check_visual_presentation,
                '1.4.9': check_images_of_text_no_exception,
                '1.4.10': check_reflow,
                '1.4.11': check_non_text_contrast,
                '1.4.12': check_text_spacing,
                '1.4.13': check_content_on_hover_or_focus
            }
            
            if args.criterion in criterion_methods:
                # Determine if this criterion needs screenshot data
                needs_screenshot = args.criterion in ['1.4.3', '1.4.5', '1.4.6', '1.4.9', '1.4.11']
                
                if needs_screenshot and screenshot_data:
                    issues = criterion_methods[args.criterion](source=source, api_key=args.api_key, screenshot=screenshot_data)
                else:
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
        
        # Output report
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
        else:
            print(report)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)