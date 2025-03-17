#!/usr/bin/env python3
"""
wcag_logger.py - Utility module for standardized logging in WCAG testing

This module provides a customized logging system for the WCAG testing library,
ensuring consistent log formatting and levels across all modules. It offers
specialized methods for accessibility issues, warnings, and recommendations.
"""

import os
import sys
import logging
import datetime
from enum import Enum
from typing import List, Dict, Any, Optional, Union, Callable, Tuple, Set

# Define WCAG-specific log levels
class WCAGLogLevel(Enum):
    CRITICAL = 50  # Critical accessibility barrier
    ERROR = 40     # Level A violation
    WARNING = 30   # Level AA violation or potential issue
    INFO = 20      # Level AAA violation or information
    SUCCESS = 15   # Passed checks
    DEBUG = 10     # Debug information
    TRACE = 5      # Detailed tracing

# Custom logger class with WCAG-specific methods
class WCAGLogger(logging.Logger):
    """Custom logger for WCAG testing with specializations for accessibility reporting."""
    
    def __init__(self, name, level=logging.NOTSET):
        super().__init__(name, level)
        # Add custom level for SUCCESS
        logging.addLevelName(WCAGLogLevel.SUCCESS.value, 'SUCCESS')
        # Add custom level for TRACE
        logging.addLevelName(WCAGLogLevel.TRACE.value, 'TRACE')
    
    def success(self, msg, *args, **kwargs):
        """Log a successful check."""
        if self.isEnabledFor(WCAGLogLevel.SUCCESS.value):
            self._log(WCAGLogLevel.SUCCESS.value, msg, args, **kwargs)
    
    def trace(self, msg, *args, **kwargs):
        """Log detailed trace information (even more verbose than debug)."""
        if self.isEnabledFor(WCAGLogLevel.TRACE.value):
            self._log(WCAGLogLevel.TRACE.value, msg, args, **kwargs)
    
    def a_violation(self, criterion, msg, *args, **kwargs):
        """Log a WCAG Level A violation."""
        if self.isEnabledFor(logging.ERROR):
            full_msg = f"[Level A] {criterion}: {msg}"
            self._log(logging.ERROR, full_msg, args, **kwargs)
    
    def aa_violation(self, criterion, msg, *args, **kwargs):
        """Log a WCAG Level AA violation."""
        if self.isEnabledFor(logging.WARNING):
            full_msg = f"[Level AA] {criterion}: {msg}"
            self._log(logging.WARNING, full_msg, args, **kwargs)
    
    def aaa_violation(self, criterion, msg, *args, **kwargs):
        """Log a WCAG Level AAA violation."""
        if self.isEnabledFor(logging.INFO):
            full_msg = f"[Level AAA] {criterion}: {msg}"
            self._log(logging.INFO, full_msg, args, **kwargs)
    
    def recommendation(self, criterion, msg, *args, **kwargs):
        """Log a recommendation to fix an accessibility issue."""
        if self.isEnabledFor(logging.INFO):
            full_msg = f"[Recommendation] {criterion}: {msg}"
            self._log(logging.INFO, full_msg, args, **kwargs)
    
    def element_issue(self, criterion, element_info, issue, recommendation=None, *args, **kwargs):
        """Log an issue with a specific element."""
        if self.isEnabledFor(logging.WARNING):
            full_msg = f"[{criterion}] Element issue: {issue}\nElement: {element_info}"
            if recommendation:
                full_msg += f"\nRecommendation: {recommendation}"
            self._log(logging.WARNING, full_msg, args, **kwargs)

# Register our custom logger class
logging.setLoggerClass(WCAGLogger)

# Create a default formatter with colors for terminal output
class ColoredFormatter(logging.Formatter):
    """Formatter that adds color to log levels in terminal output."""
    
    # ANSI color codes
    COLORS = {
        'CRITICAL': '\033[91m',  # Bright Red
        'ERROR': '\033[31m',     # Red
        'WARNING': '\033[33m',   # Yellow
        'INFO': '\033[37m',      # White
        'SUCCESS': '\033[32m',   # Green
        'DEBUG': '\033[36m',     # Cyan
        'TRACE': '\033[35m',     # Magenta
        'RESET': '\033[0m'       # Reset
    }
    
    def format(self, record):
        # Check if output is a terminal that supports colors
        if hasattr(sys.stdout, 'isatty') and sys.stdout.isatty():
            levelname = record.levelname
            if levelname in self.COLORS:
                record.levelname = f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
        return super().format(record)

# Create a factory function to get logger instances
def get_wcag_logger(name: str, level: int = logging.INFO,
                  console_output: bool = True,
                  file_output: bool = False,
                  file_path: Optional[str] = None) -> WCAGLogger:
    """
    Get a configured instance of WCAGLogger.
    
    Args:
        name: Logger name (usually module name)
        level: Log level (default: INFO)
        console_output: Whether to output logs to console
        file_output: Whether to output logs to file
        file_path: Path to log file (defaults to logs/{name}_{date}.log)
        
    Returns:
        Configured WCAGLogger instance
    """
    # Get logger instance
    logger = logging.getLogger(name)
    
    # Only configure if this is a new logger
    if not logger.handlers:
        logger.setLevel(level)
        
        # Create formatters
        console_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        file_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        
        # Console handler with colored output
        if console_output:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(ColoredFormatter(console_format))
            logger.addHandler(console_handler)
        
        # File handler
        if file_output:
            if not file_path:
                # Create logs directory if it doesn't exist
                os.makedirs('logs', exist_ok=True)
                # Default file path with date
                date_str = datetime.datetime.now().strftime('%Y%m%d')
                file_path = f"logs/{name}_{date_str}.log"
            
            file_handler = logging.FileHandler(file_path, encoding='utf-8')
            file_handler.setFormatter(logging.Formatter(file_format))
            logger.addHandler(file_handler)
    
    return logger

# Helper class for collecting accessibility issues during testing
class AccessibilityIssueCollector:
    """
    Collects and organizes accessibility issues for reporting.
    Designed to be used alongside WCAGLogger for comprehensive testing.
    """
    
    def __init__(self, module_name: str):
        """
        Initialize an issue collector for a specific module.
        
        Args:
            module_name: Name of the module (e.g., 'keyboard_accessible')
        """
        self.module_name = module_name
        self.issues = {
            'A': [],
            'AA': [],
            'AAA': []
        }
        self.success_count = {
            'A': 0,
            'AA': 0,
            'AAA': 0
        }
        self.criteria_tested = set()
        
    def add_issue(self, level: str, criterion: str, issue: str,
                 element_info: Optional[str] = None,
                 recommendation: Optional[str] = None) -> None:
        """
        Add an accessibility issue.
        
        Args:
            level: WCAG level ('A', 'AA', or 'AAA')
            criterion: WCAG criterion (e.g., '1.1.1', '2.4.3')
            issue: Description of the issue
            element_info: Information about the problematic element
            recommendation: Suggested fix for the issue
        """
        self.issues[level].append({
            'criterion': criterion,
            'issue': issue,
            'element_info': element_info,
            'recommendation': recommendation,
            'timestamp': datetime.datetime.now().isoformat()
        })
        self.criteria_tested.add(criterion)
    
    def add_success(self, level: str, criterion: str) -> None:
        """
        Record a successful check.
        
        Args:
            level: WCAG level ('A', 'AA', or 'AAA')
            criterion: WCAG criterion that passed the check
        """
        self.success_count[level] += 1
        self.criteria_tested.add(criterion)
    
    def get_issue_count(self, level: Optional[str] = None) -> int:
        """
        Get the total count of issues, optionally filtered by level.
        
        Args:
            level: WCAG level to filter by (None for all levels)
            
        Returns:
            Number of issues
        """
        if level:
            return len(self.issues[level])
        return sum(len(issues) for issues in self.issues.values())
    
    def get_success_count(self, level: Optional[str] = None) -> int:
        """
        Get the total count of successful checks, optionally filtered by level.
        
        Args:
            level: WCAG level to filter by (None for all levels)
            
        Returns:
            Number of successful checks
        """
        if level:
            return self.success_count[level]
        return sum(self.success_count.values())
    
    def get_criteria_tested(self) -> Set[str]:
        """
        Get the set of all criteria that were tested.
        
        Returns:
            Set of criteria identifiers
        """
        return self.criteria_tested
    
    def get_issues_by_criterion(self, criterion: str) -> List[Dict[str, Any]]:
        """
        Get all issues for a specific criterion.
        
        Args:
            criterion: WCAG criterion to filter by
            
        Returns:
            List of issues for the criterion
        """
        all_issues = []
        for level_issues in self.issues.values():
            for issue in level_issues:
                if issue['criterion'] == criterion:
                    all_issues.append(issue)
        return all_issues
    
    def generate_report(self, include_html: bool = False) -> str:
        """
        Generate a human-readable report of all collected issues.
        
        Args:
            include_html: Whether to format the report in HTML
            
        Returns:
            Formatted report as a string
        """
        if include_html:
            return self._generate_html_report()
        return self._generate_text_report()
    
    def _generate_text_report(self) -> str:
        """Generate a plain text report."""
        report = f"Accessibility Report for {self.module_name}\n"
        report += "=" * len(report) + "\n\n"
        
        # Summary
        total_issues = self.get_issue_count()
        total_success = self.get_success_count()
        total_checks = total_issues + total_success
        
        report += "Summary:\n"
        report += f"- Total checks: {total_checks}\n"
        report += f"- Passed: {total_success} ({(total_success/total_checks*100) if total_checks else 0:.1f}%)\n"
        report += f"- Failed: {total_issues} ({(total_issues/total_checks*100) if total_checks else 0:.1f}%)\n"
        report += "\nIssues by Level:\n"
        report += f"- Level A: {len(self.issues['A'])} issues\n"
        report += f"- Level AA: {len(self.issues['AA'])} issues\n"
        report += f"- Level AAA: {len(self.issues['AAA'])} issues\n\n"
        
        # Issues by level
        for level in ['A', 'AA', 'AAA']:
            if self.issues[level]:
                report += f"Level {level} Issues:\n"
                report += "-" * (len(level) + 14) + "\n"
                
                # Group issues by criterion
                criteria_issues = {}
                for issue in self.issues[level]:
                    criterion = issue['criterion']
                    if criterion not in criteria_issues:
                        criteria_issues[criterion] = []
                    criteria_issues[criterion].append(issue)
                
                # Report issues by criterion
                for criterion, issues in sorted(criteria_issues.items()):
                    report += f"\nCriterion {criterion}:\n"
                    for i, issue in enumerate(issues, 1):
                        report += f"{i}. Issue: {issue['issue']}\n"
                        if issue['element_info']:
                            report += f"   Element: {issue['element_info']}\n"
                        if issue['recommendation']:
                            report += f"   Recommendation: {issue['recommendation']}\n"
                
                report += "\n"
        
        if not total_issues:
            report += "No accessibility issues found.\n"
        
        return report
    
    def _generate_html_report(self) -> str:
        """Generate an HTML-formatted report."""
        html = f"<h1>Accessibility Report for {self.module_name}</h1>\n"
        
        # Summary
        total_issues = self.get_issue_count()
        total_success = self.get_success_count()
        total_checks = total_issues + total_success
        
        html += "<h2>Summary</h2>\n"
        html += "<ul>\n"
        html += f"<li>Total checks: {total_checks}</li>\n"
        html += f"<li>Passed: {total_success} ({(total_success/total_checks*100) if total_checks else 0:.1f}%)</li>\n"
        html += f"<li>Failed: {total_issues} ({(total_issues/total_checks*100) if total_checks else 0:.1f}%)</li>\n"
        html += "</ul>\n"
        
        html += "<h3>Issues by Level</h3>\n"
        html += "<ul>\n"
        html += f"<li>Level A: {len(self.issues['A'])} issues</li>\n"
        html += f"<li>Level AA: {len(self.issues['AA'])} issues</li>\n"
        html += f"<li>Level AAA: {len(self.issues['AAA'])} issues</li>\n"
        html += "</ul>\n"
        
        # Issues by level
        for level in ['A', 'AA', 'AAA']:
            if self.issues[level]:
                html += f"<h2>Level {level} Issues</h2>\n"
                
                # Group issues by criterion
                criteria_issues = {}
                for issue in self.issues[level]:
                    criterion = issue['criterion']
                    if criterion not in criteria_issues:
                        criteria_issues[criterion] = []
                    criteria_issues[criterion].append(issue)
                
                # Report issues by criterion
                for criterion, issues in sorted(criteria_issues.items()):
                    html += f"<h3>Criterion {criterion}</h3>\n"
                    html += "<ol>\n"
                    for issue in issues:
                        html += f"<li><strong>{issue['issue']}</strong><br>\n"
                        if issue['element_info']:
                            html += f"Element: <code>{issue['element_info']}</code><br>\n"
                        if issue['recommendation']:
                            html += f"Recommendation: {issue['recommendation']}</li>\n"
                    html += "</ol>\n"
        
        if not total_issues:
            html += "<p>No accessibility issues found.</p>\n"
        
        return html
    
    def export_to_json(self, file_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Export collected issues to JSON format.
        
        Args:
            file_path: Optional path to save JSON to a file
            
        Returns:
            Dictionary with all issue data
        """
        import json
        
        data = {
            'module': self.module_name,
            'timestamp': datetime.datetime.now().isoformat(),
            'summary': {
                'total_checks': self.get_issue_count() + self.get_success_count(),
                'passed': self.get_success_count(),
                'failed': self.get_issue_count(),
                'level_A_issues': len(self.issues['A']),
                'level_AA_issues': len(self.issues['AA']),
                'level_AAA_issues': len(self.issues['AAA'])
            },
            'issues': self.issues,
            'criteria_tested': list(self.criteria_tested)
        }
        
        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
        
        return data
    
    def reset(self) -> None:
        """Reset the collector, clearing all issues and success counts."""
        self.issues = {
            'A': [],
            'AA': [],
            'AAA': []
        }
        self.success_count = {
            'A': 0,
            'AA': 0,
            'AAA': 0
        }
        self.criteria_tested = set()

# WCAG criteria information for reference
class WCAGCriteria:
    """
    Static information about WCAG criteria for reference.
    Useful for logging and reporting to include accurate criteria information.
    """
    
    # Mapping of criteria to levels and names
    CRITERIA = {
        # Perceivable
        '1.1.1': {'level': 'A', 'name': 'Non-text Content'},
        '1.2.1': {'level': 'A', 'name': 'Audio-only and Video-only (Prerecorded)'},
        '1.2.2': {'level': 'A', 'name': 'Captions (Prerecorded)'},
        '1.2.3': {'level': 'A', 'name': 'Audio Description or Media Alternative (Prerecorded)'},
        '1.2.4': {'level': 'AA', 'name': 'Captions (Live)'},
        '1.2.5': {'level': 'AA', 'name': 'Audio Description (Prerecorded)'},
        '1.2.6': {'level': 'AAA', 'name': 'Sign Language (Prerecorded)'},
        '1.2.7': {'level': 'AAA', 'name': 'Extended Audio Description (Prerecorded)'},
        '1.2.8': {'level': 'AAA', 'name': 'Media Alternative (Prerecorded)'},
        '1.2.9': {'level': 'AAA', 'name': 'Audio-only (Live)'},
        '1.3.1': {'level': 'A', 'name': 'Info and Relationships'},
        '1.3.2': {'level': 'A', 'name': 'Meaningful Sequence'},
        '1.3.3': {'level': 'A', 'name': 'Sensory Characteristics'},
        '1.3.4': {'level': 'AA', 'name': 'Orientation'},
        '1.3.5': {'level': 'AA', 'name': 'Identify Input Purpose'},
        '1.3.6': {'level': 'AAA', 'name': 'Identify Purpose'},
        '1.4.1': {'level': 'A', 'name': 'Use of Color'},
        '1.4.2': {'level': 'A', 'name': 'Audio Control'},
        '1.4.3': {'level': 'AA', 'name': 'Contrast (Minimum)'},
        '1.4.4': {'level': 'AA', 'name': 'Resize Text'},
        '1.4.5': {'level': 'AA', 'name': 'Images of Text'},
        '1.4.6': {'level': 'AAA', 'name': 'Contrast (Enhanced)'},
        '1.4.7': {'level': 'AAA', 'name': 'Low or No Background Audio'},
        '1.4.8': {'level': 'AAA', 'name': 'Visual Presentation'},
        '1.4.9': {'level': 'AAA', 'name': 'Images of Text (No Exception)'},
        '1.4.10': {'level': 'AA', 'name': 'Reflow'},
        '1.4.11': {'level': 'AA', 'name': 'Non-text Contrast'},
        '1.4.12': {'level': 'AA', 'name': 'Text Spacing'},
        '1.4.13': {'level': 'AA', 'name': 'Content on Hover or Focus'},
        
        # Operable
        '2.1.1': {'level': 'A', 'name': 'Keyboard'},
        '2.1.2': {'level': 'A', 'name': 'No Keyboard Trap'},
        '2.1.3': {'level': 'AAA', 'name': 'Keyboard (No Exception)'},
        '2.1.4': {'level': 'A', 'name': 'Character Key Shortcuts'},
        '2.2.1': {'level': 'A', 'name': 'Timing Adjustable'},
        '2.2.2': {'level': 'A', 'name': 'Pause, Stop, Hide'},
        '2.2.3': {'level': 'AAA', 'name': 'No Timing'},
        '2.2.4': {'level': 'AAA', 'name': 'Interruptions'},
        '2.2.5': {'level': 'AAA', 'name': 'Re-authenticating'},
        '2.2.6': {'level': 'AAA', 'name': 'Timeouts'},
        '2.3.1': {'level': 'A', 'name': 'Three Flashes or Below Threshold'},
        '2.3.2': {'level': 'AAA', 'name': 'Three Flashes'},
        '2.3.3': {'level': 'AAA', 'name': 'Animation from Interactions'},
        '2.4.1': {'level': 'A', 'name': 'Bypass Blocks'},
        '2.4.2': {'level': 'A', 'name': 'Page Titled'},
        '2.4.3': {'level': 'A', 'name': 'Focus Order'},
        '2.4.4': {'level': 'A', 'name': 'Link Purpose (In Context)'},
        '2.4.5': {'level': 'AA', 'name': 'Multiple Ways'},
        '2.4.6': {'level': 'AA', 'name': 'Headings and Labels'},
        '2.4.7': {'level': 'AA', 'name': 'Focus Visible'},
        '2.4.8': {'level': 'AAA', 'name': 'Location'},
        '2.4.9': {'level': 'AAA', 'name': 'Link Purpose (Link Only)'},
        '2.4.10': {'level': 'AAA', 'name': 'Section Headings'},
        '2.4.11': {'level': 'AAA', 'name': 'Focus Appearance'},
        '2.4.12': {'level': 'AA', 'name': 'Focus Not Obscured (Minimum)'},
        '2.4.13': {'level': 'AAA', 'name': 'Focus Not Obscured (Enhanced)'},
        '2.5.1': {'level': 'A', 'name': 'Pointer Gestures'},
        '2.5.2': {'level': 'A', 'name': 'Pointer Cancellation'},
        '2.5.3': {'level': 'A', 'name': 'Label in Name'},
        '2.5.4': {'level': 'A', 'name': 'Motion Actuation'},
        '2.5.5': {'level': 'AAA', 'name': 'Target Size'},
        '2.5.6': {'level': 'AAA', 'name': 'Concurrent Input Mechanisms'},
        
        # Understandable
        '3.1.1': {'level': 'A', 'name': 'Language of Page'},
        '3.1.2': {'level': 'AA', 'name': 'Language of Parts'},
        '3.1.3': {'level': 'AAA', 'name': 'Unusual Words'},
        '3.1.4': {'level': 'AAA', 'name': 'Abbreviations'},
        '3.1.5': {'level': 'AAA', 'name': 'Reading Level'},
        '3.1.6': {'level': 'AAA', 'name': 'Pronunciation'},
        '3.2.1': {'level': 'A', 'name': 'On Focus'},
        '3.2.2': {'level': 'A', 'name': 'On Input'},
        '3.2.3': {'level': 'AA', 'name': 'Consistent Navigation'},
        '3.2.4': {'level': 'AA', 'name': 'Consistent Identification'},
        '3.2.5': {'level': 'AAA', 'name': 'Change on Request'},
        '3.2.6': {'level': 'AAA', 'name': 'Consistent Help'},
        '3.3.1': {'level': 'A', 'name': 'Error Identification'},
        '3.3.2': {'level': 'A', 'name': 'Labels or Instructions'},
        '3.3.3': {'level': 'AA', 'name': 'Error Suggestion'},
        '3.3.4': {'level': 'AA', 'name': 'Error Prevention (Legal, Financial, Data)'},
        '3.3.5': {'level': 'AAA', 'name': 'Help'},
        '3.3.6': {'level': 'AAA', 'name': 'Error Prevention (All)'},
        '3.3.7': {'level': 'A', 'name': 'Redundant Entry'},
        '3.3.8': {'level': 'AA', 'name': 'Accessible Authentication (Minimum)'},
        '3.3.9': {'level': 'AAA', 'name': 'Accessible Authentication (Enhanced)'},
        
        # Robust
        '4.1.1': {'level': 'A', 'name': 'Parsing'},
        '4.1.2': {'level': 'A', 'name': 'Name, Role, Value'},
        '4.1.3': {'level': 'AA', 'name': 'Status Messages'},
    }
    
    @classmethod
    def get_level(cls, criterion: str) -> str:
        """Get the level (A, AA, AAA) for a given criterion."""
        if criterion in cls.CRITERIA:
            return cls.CRITERIA[criterion]['level']
        return 'Unknown'
    
    @classmethod
    def get_name(cls, criterion: str) -> str:
        """Get the descriptive name for a given criterion."""
        if criterion in cls.CRITERIA:
            return cls.CRITERIA[criterion]['name']
        return 'Unknown criterion'
    
    @classmethod
    def get_info(cls, criterion: str) -> Dict[str, str]:
        """Get full information for a given criterion."""
        if criterion in cls.CRITERIA:
            return cls.CRITERIA[criterion]
        return {'level': 'Unknown', 'name': 'Unknown criterion'}
    
    @classmethod
    def get_criteria_by_level(cls, level: str) -> List[str]:
        """Get all criteria for a specific level (A, AA, or AAA)."""
        return [c for c, info in cls.CRITERIA.items() if info['level'] == level]
    
    @classmethod
    def get_criteria_by_principle(cls, principle: int) -> List[str]:
        """Get all criteria for a specific principle (1, 2, 3, or 4)."""
        prefix = f"{principle}."
        return [c for c in cls.CRITERIA.keys() if c.startswith(prefix)]
    
    @classmethod
    def get_criteria_by_guideline(cls, principle: int, guideline: int) -> List[str]:
        """Get all criteria for a specific guideline (e.g., 1.1, 2.4)."""
        prefix = f"{principle}.{guideline}."
        return [c for c in cls.CRITERIA.keys() if c.startswith(prefix)]

# Example usage
if __name__ == "__main__":
    # Example of using the WCAG logger
    logger = get_wcag_logger('wcag_test', console_output=True, file_output=True)
    
    # Log different levels of issues
    logger.a_violation('2.1.1', 'Keyboard functionality not available')
    logger.aa_violation('2.4.7', 'Focus indicator not visible')
    logger.aaa_violation('2.4.10', 'Section headings not used')
    
    # Log a recommendation
    logger.recommendation('2.1.1', 'Add keyboard event handlers to all interactive elements')
    
    # Log element-specific issues
    logger.element_issue('1.1.1', '<img src="logo.png">', 'Missing alt attribute', 
                        'Add alt text that describes the image')
    
    # Example of using the issue collector
    collector = AccessibilityIssueCollector('keyboard_access')
    
    # Add some issues
    collector.add_issue('A', '2.1.1', 'Button not keyboard accessible',
                       '<button onclick="...">', 'Add keyboard event handlers')
    collector.add_issue('AA', '2.4.7', 'Focus not visible',
                       'CSS: *:focus { outline: none; }', 'Provide visible focus indicators')
    
    # Record some successful checks
    collector.add_success('A', '2.1.2')
    collector.add_success('AAA', '2.1.3')
    
    # Generate and print report
    print(collector.generate_report())
    
    # Export to JSON
    collector.export_to_json('accessibility_report.json')