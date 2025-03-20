#!/usr/bin/env python3
"""
api_validator.py - Utility module for validating API keys in WCAG testing

This module provides functions to validate API keys before making external API calls
for accessibility testing features that require image analysis or other services.
It integrates with Robot Framework's logging and reporting system.
"""

import re
import logging
from typing import Optional, Dict, Any, Union, Callable
import os

# Import Robot Framework libraries if available
try:
    from robot.api import logger
    from robot.libraries.BuiltIn import BuiltIn
    ROBOT_AVAILABLE = True
except ImportError:
    ROBOT_AVAILABLE = False
    # Fallback to standard logging if Robot Framework is not available
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)

def validate_api_key(api_key: str, api_type: str = "vision") -> bool:
    """
    Validates if the provided API key is properly formatted and available for use.
    
    Args:
        api_key: The API key to validate
        api_type: The type of API ("vision", "language", etc.)
        
    Returns:
        bool: True if key appears valid, False otherwise
    """
    if not api_key:
        return False
    
    # Basic validation - can be expanded for specific API formats
    if not isinstance(api_key, str) or len(api_key) < 8:
        return False
    
    # You can add more specific validation for different API types
    if api_type == "vision":
        # Example: Check if vision API keys match expected pattern
        # For example, if they start with "vis_" and contain alphanumeric chars
        if not re.match(r'^vis_[a-zA-Z0-9]{20,}$', api_key):
            # Note: This is just an example pattern - adjust for your actual API
            # Comment out or modify based on your real key format
            pass
    
    elif api_type == "language":
        # Example: Check if language API keys match expected pattern
        if not re.match(r'^lang_[a-zA-Z0-9]{20,}$', api_key):
            # Comment out or modify based on your real key format
            pass
    
    # Add more API types as needed
    
    return True

def get_api_key(api_type: str = "vision") -> Optional[str]:
    """
    Get API key from environment variables.
    
    Args:
        api_type: Type of API key to retrieve
        
    Returns:
        API key if found, None otherwise
    """
    # Check environment variables with standardized naming
    env_var_name = f"WCAG_{api_type.upper()}_API_KEY"
    return os.environ.get(env_var_name)

def check_api_key(api_key: Optional[str], api_type: str = "vision") -> bool:
    """
    Checks if API key is valid and fails the test if it's not.
    This function is designed to work with Robot Framework.
    
    Args:
        api_key: The API key to check
        api_type: The type of API
        
    Returns:
        True if valid, never returns False (raises exception instead)
        
    Raises:
        Exception: If the API key is missing or invalid
    """
    # Try to get API key from environment if not provided
    if not api_key:
        api_key = get_api_key(api_type)
    
    # Handle missing API key
    if not api_key:
        error_msg = f"*API KEY VALIDATION FAILED*: No {api_type} API key provided."
        error_details = (
            f"This test requires a valid {api_type} API key to perform image analysis. "
            f"Please provide an API key via parameter or set the WCAG_{api_type.upper()}_API_KEY "
            f"environment variable."
        )
        
        _report_error(error_msg, error_details)
    
    # Handle invalid API key format
    if not validate_api_key(api_key, api_type):
        error_msg = f"*API KEY VALIDATION FAILED*: Invalid {api_type} API key format."
        error_details = (
            f"The provided API key appears to be invalid. "
            f"Please check your {api_type} API key and ensure it meets the required format."
        )
        
        _report_error(error_msg, error_details)
    
    # If we get here, the key is valid
    return True

def _report_error(error_msg: str, error_details: str) -> None:
    """
    Report an error using Robot Framework if available, otherwise raise an exception.
    
    Args:
        error_msg: The main error message
        error_details: Detailed error information
        
    Raises:
        ValueError: If Robot Framework is not available
    """
    if ROBOT_AVAILABLE:
        # Log with ERROR level for better visibility in reports
        logger.error(error_msg)
        logger.info(error_details)
        
        # Using Robot's built-in fail keyword for better reporting
        try:
            BuiltIn().fail(f"{error_msg}\n{error_details}")
        except:
            # Fallback if BuiltIn() fails
            raise ValueError(f"{error_msg} {error_details}")
    else:
        # Standard exception if not in Robot Framework
        raise ValueError(f"{error_msg} {error_details}")
