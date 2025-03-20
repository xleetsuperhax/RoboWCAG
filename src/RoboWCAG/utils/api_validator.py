"""
API Validator utility module for validating API keys before making API requests.

This module provides core functionality for validating API keys and configuration
before allowing API-dependent operations to proceed.
"""

import os
import logging

logger = logging.getLogger(__name__)

class APIValidator:
    """Utility class for validating API credentials before making requests."""
    
    def __init__(self):
        """Initialize the API validator with default empty values."""
        self.api_key = None
        self.api_base_url = None
    
    def set_api_key(self, api_key):
        """
        Set the API key to use for authentication.
        
        Args:
            api_key (str): The API key to use
        """
        self.api_key = api_key
        logger.debug("API key has been set")
        return self.api_key
    
    def set_api_base_url(self, base_url):
        """
        Set the base URL for the API.
        
        Args:
            base_url (str): The base URL for the API
        """
        self.api_base_url = base_url
        logger.debug(f"API base URL has been set to: {base_url}")
        return self.api_base_url
    
    def get_api_key(self):
        """
        Get the API key from instance or environment variable.
        
        Returns:
            str or None: The API key if available, None otherwise
        """
        # First check if key was set directly
        api_key = self.api_key
        
        # If not set directly, check environment variables
        if not api_key:
            api_key = os.environ.get('API_KEY', None)
            
        return api_key
    
    def get_api_base_url(self):
        """
        Get the API base URL from instance or environment variable.
        
        Returns:
            str or None: The API base URL if available, None otherwise
        """
        # First check if URL was set directly
        base_url = self.api_base_url
        
        # If not set directly, check environment variables
        if not base_url:
            base_url = os.environ.get('API_BASE_URL', None)
            
        return base_url
    
    def validate_api_key(self, fail_handler=None):
        """
        Validate that an API key is available and properly formatted.
        
        Args:
            fail_handler (callable, optional): Function to call if validation fails.
                This function should accept a message string.
                
        Returns:
            bool: True if API key is valid, False otherwise
        """
        api_key = self.get_api_key()
            
        if not api_key:
            message = "No API key found. API key must be set via set_api_key() method or 'API_KEY' environment variable."
            if fail_handler:
                fail_handler(message)
            else:
                logger.warning(message)
            return False
            
        # Basic validation that the API key is not empty and has a reasonable format
        # This can be extended with more specific validation rules
        if not isinstance(api_key, str) or len(api_key) < 8:
            message = "API key validation failed: Key format appears invalid"
            if fail_handler:
                fail_handler(message)
            else:
                logger.warning(message)
            return False
            
        return True
    
    def validate_api_configuration(self, fail_handler=None):
        """
        Validate that both API key and base URL are available.
        
        Args:
            fail_handler (callable, optional): Function to call if validation fails.
                This function should accept a message string.
                
        Returns:
            bool: True if both API key and base URL are valid, False otherwise
        """
        # First validate the API key
        if not self.validate_api_key(fail_handler):
            return False
            
        # Then validate the base URL
        base_url = self.get_api_base_url()
        if not base_url:
            message = "No API base URL found. URL must be set via set_api_base_url() method or 'API_BASE_URL' environment variable."
            if fail_handler:
                fail_handler(message)
            else:
                logger.warning(message)
            return False
            
        return True