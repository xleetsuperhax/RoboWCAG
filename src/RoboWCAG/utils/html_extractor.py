#!/usr/bin/env python3
"""
html_extractor.py - Utility module for extracting HTML content from various sources

This module provides functions to extract HTML content from URLs, files, or browser
sessions for WCAG testing. It's designed to be used by all WCAG checker modules to
ensure consistent HTML extraction across the accessibility testing framework.
"""

import logging
import requests
import os
from typing import Dict, Optional, Union, Any
from urllib.parse import urlparse
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Optional imports for Selenium support
try:
    from selenium import webdriver
    from selenium.webdriver.remote.webdriver import WebDriver
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logger.warning("Selenium not available. Browser-based HTML extraction will not work.")

# Optional imports for Robot Framework support
try:
    from robot.libraries.BuiltIn import BuiltIn
    from robot.api import logger as robot_logger
    ROBOT_AVAILABLE = True
except ImportError:
    ROBOT_AVAILABLE = False
    logger.debug("Robot Framework not available. RobotFramework integration will not work.")

def extract_html(source: Union[str, Any], **kwargs) -> Dict[str, str]:
    """
    Extract HTML content from a source, which can be a URL, file path, or browser instance.
    
    Args:
        source: The source to extract HTML from. Can be:
               - URL string (http://example.com)
               - File path string (file:///path/to/file.html or /path/to/file.html)
               - Selenium WebDriver instance
               - Browser alias in Robot Framework
        **kwargs: Additional arguments for specific extraction methods
               - headers: Dict of HTTP headers for URL requests
               - timeout: Timeout for HTTP requests in seconds
               - encoding: Character encoding for HTML content
    
    Returns:
        Dictionary containing:
        - 'html': The extracted HTML content
        - 'url': The URL of the page (if available)
        - 'status': 'success' or 'error'
        - 'message': Error message (if status is 'error')
    """
    # Default return structure
    result = {
        'html': '',
        'url': '',
        'status': 'success',
        'message': ''
    }
    
    try:
        # Determine the type of source
        if isinstance(source, str):
            # Check if it's a URL
            if source.startswith(('http://', 'https://')):
                return extract_from_url(source, **kwargs)
            
            # Check if it's a file URI
            elif source.startswith('file:///'):
                file_path = source[8:]  # Remove 'file:///' prefix
                return extract_from_file(file_path, **kwargs)
            
            # Check if it's a file path
            elif source.startswith('/') or '\\' in source or ':' in source or os.path.exists(source):
                return extract_from_file(source, **kwargs)
            
            # Assume it's a browser alias in Robot Framework
            elif ROBOT_AVAILABLE:
                return extract_from_robot_browser(source, **kwargs)
            
            else:
                result['status'] = 'error'
                result['message'] = f"Unrecognized source type: {source}"
                return result
        
        # Check if it's a Selenium WebDriver instance
        elif SELENIUM_AVAILABLE and isinstance(source, WebDriver):
            return extract_from_selenium(source, **kwargs)
        
        else:
            result['status'] = 'error'
            result['message'] = f"Unsupported source type: {type(source)}"
            return result
            
    except Exception as e:
        result['status'] = 'error'
        result['message'] = f"Error extracting HTML: {str(e)}"
        logger.error(result['message'], exc_info=True)
        return result

def extract_from_url(url: str, **kwargs) -> Dict[str, str]:
    """
    Extract HTML content from a URL.
    
    Args:
        url: URL to extract HTML from
        **kwargs: Additional arguments
               - headers: Dict of HTTP headers
               - timeout: Timeout in seconds
               - encoding: Character encoding
    
    Returns:
        Dictionary with HTML content and metadata
    """
    result = {
        'html': '',
        'url': url,
        'status': 'success',
        'message': ''
    }
    
    headers = kwargs.get('headers', {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    timeout = kwargs.get('timeout', 30)
    encoding = kwargs.get('encoding', None)
    
    try:
        logger.info(f"Extracting HTML from URL: {url}")
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # Set encoding if provided, otherwise use response's detected encoding
        if encoding:
            response.encoding = encoding
        
        result['html'] = response.text
        logger.info(f"Successfully extracted HTML from URL: {url} ({len(result['html'])} bytes)")
        return result
        
    except requests.RequestException as e:
        result['status'] = 'error'
        result['message'] = f"Error fetching URL: {str(e)}"
        logger.error(result['message'])
        return result

def extract_from_file(file_path: str, **kwargs) -> Dict[str, str]:
    """
    Extract HTML content from a file.
    
    Args:
        file_path: Path to the HTML file
        **kwargs: Additional arguments
               - encoding: Character encoding
    
    Returns:
        Dictionary with HTML content and metadata
    """
    result = {
        'html': '',
        'url': f"file://{file_path}",
        'status': 'success',
        'message': ''
    }
    
    encoding = kwargs.get('encoding', 'utf-8')
    
    try:
        logger.info(f"Extracting HTML from file: {file_path}")
        with open(file_path, 'r', encoding=encoding) as f:
            result['html'] = f.read()
        logger.info(f"Successfully extracted HTML from file: {file_path} ({len(result['html'])} bytes)")
        return result
        
    except (IOError, UnicodeDecodeError) as e:
        result['status'] = 'error'
        result['message'] = f"Error reading file: {str(e)}"
        logger.error(result['message'])
        return result

def extract_from_selenium(driver: 'WebDriver', **kwargs) -> Dict[str, str]:
    """
    Extract HTML content from a Selenium WebDriver instance.
    
    Args:
        driver: Selenium WebDriver instance
        **kwargs: Additional arguments (not used currently)
    
    Returns:
        Dictionary with HTML content and metadata
    """
    if not SELENIUM_AVAILABLE:
        return {
            'html': '',
            'url': '',
            'status': 'error',
            'message': 'Selenium is not available. Install selenium package.'
        }
    
    result = {
        'html': '',
        'url': '',
        'status': 'success',
        'message': ''
    }
    
    try:
        logger.info("Extracting HTML from Selenium WebDriver")
        result['html'] = driver.page_source
        result['url'] = driver.current_url
        logger.info(f"Successfully extracted HTML from Selenium WebDriver ({len(result['html'])} bytes)")
        return result
        
    except Exception as e:
        result['status'] = 'error'
        result['message'] = f"Error extracting HTML from Selenium: {str(e)}"
        logger.error(result['message'])
        return result

def extract_from_robot_browser(browser_alias: str, **kwargs) -> Dict[str, str]:
    """
    Extract HTML content from a browser controlled by Robot Framework.
    
    Args:
        browser_alias: Browser alias in Robot Framework
        **kwargs: Additional arguments (not used currently)
    
    Returns:
        Dictionary with HTML content and metadata
    """
    if not ROBOT_AVAILABLE:
        return {
            'html': '',
            'url': '',
            'status': 'error',
            'message': 'Robot Framework is not available.'
        }
    
    result = {
        'html': '',
        'url': '',
        'status': 'success',
        'message': ''
    }
    
    try:
        logger.info(f"Extracting HTML from Robot Framework browser: {browser_alias}")
        robot_logger.info(f"Extracting HTML from browser: {browser_alias}", also_console=True)
        
        # Get the current library instance
        builtin = BuiltIn()
        
        # Determine if Browser library or SeleniumLibrary is being used
        browser_lib = None
        
        try:
            # Try Browser library first (newer)
            browser_lib = builtin.get_library_instance('Browser')
            if browser_lib:
                # Get page content using Browser library
                result['html'] = browser_lib.get_page_source()
                result['url'] = browser_lib.get_url()
                logger.info(f"Successfully extracted HTML using Browser library ({len(result['html'])} bytes)")
                return result
        except Exception as browser_error:
            logger.debug(f"Could not extract using Browser library: {str(browser_error)}")
            
        try:
            # Try SeleniumLibrary (older)
            sel_lib = builtin.get_library_instance('SeleniumLibrary')
            if sel_lib:
                result['html'] = sel_lib.get_source()
                result['url'] = sel_lib.get_location()
                logger.info(f"Successfully extracted HTML using SeleniumLibrary ({len(result['html'])} bytes)")
                return result
        except Exception as sel_error:
            logger.debug(f"Could not extract using SeleniumLibrary: {str(sel_error)}")
        
        # If we get here, neither library worked
        result['status'] = 'error'
        result['message'] = f"Could not find Browser or SeleniumLibrary in Robot Framework"
        return result
        
    except Exception as e:
        result['status'] = 'error'
        result['message'] = f"Error extracting HTML from Robot Framework browser: {str(e)}"
        logger.error(result['message'])
        return result

def get_current_page_html() -> Dict[str, str]:
    """
    Get HTML content from the current active browser in Robot Framework.
    This is a convenience function for Robot Framework keywords.
    
    Returns:
        Dictionary with HTML content and metadata
    """
    if not ROBOT_AVAILABLE:
        return {
            'html': '',
            'url': '',
            'status': 'error',
            'message': 'Robot Framework is not available.'
        }
    
    try:
        logger.info("Getting HTML from current active Robot Framework browser")
        
        # Get the current library instance
        builtin = BuiltIn()
        
        # Try to get the current browser alias
        current_browser = None
        
        # Try Browser library's way
        try:
            browser_lib = builtin.get_library_instance('Browser')
            if browser_lib:
                return {
                    'html': browser_lib.get_page_source(),
                    'url': browser_lib.get_url(),
                    'status': 'success',
                    'message': ''
                }
        except Exception as browser_error:
            logger.debug(f"Could not get HTML using Browser library: {str(browser_error)}")
        
        # Try SeleniumLibrary's way
        try:
            sel_lib = builtin.get_library_instance('SeleniumLibrary')
            if sel_lib:
                return {
                    'html': sel_lib.get_source(),
                    'url': sel_lib.get_location(),
                    'status': 'success',
                    'message': ''
                }
        except Exception as sel_error:
            logger.debug(f"Could not get HTML using SeleniumLibrary: {str(sel_error)}")
        
        # If we get here, neither library worked
        return {
            'html': '',
            'url': '',
            'status': 'error',
            'message': 'No active browser found in Robot Framework'
        }
            
    except Exception as e:
        return {
            'html': '',
            'url': '',
            'status': 'error',
            'message': f"Error getting current page HTML: {str(e)}"
        }

def create_soup(html: str) -> BeautifulSoup:
    """
    Create a BeautifulSoup object from HTML content.
    
    Args:
        html: HTML content as string
        
    Returns:
        BeautifulSoup object
    """
    return BeautifulSoup(html, 'html.parser')

def extract_and_parse(source: Union[str, Any], **kwargs) -> Dict[str, Any]:
    """
    Extract HTML and return both the raw HTML and a parsed BeautifulSoup object.
    
    Args:
        source: The source to extract HTML from
        **kwargs: Additional arguments for extraction
        
    Returns:
        Dictionary containing:
        - 'html': The extracted HTML content
        - 'soup': BeautifulSoup object of the HTML
        - 'url': The URL of the page (if available)
        - 'status': 'success' or 'error'
        - 'message': Error message (if status is 'error')
    """
    # Extract the HTML
    result = extract_html(source, **kwargs)
    
    # If successful, add the BeautifulSoup object
    if result['status'] == 'success' and result['html']:
        try:
            result['soup'] = create_soup(result['html'])
        except Exception as e:
            result['status'] = 'error'
            result['message'] = f"Error parsing HTML: {str(e)}"
            logger.error(result['message'])
    else:
        result['soup'] = None
        
    return result