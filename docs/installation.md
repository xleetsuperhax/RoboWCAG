# Installation and Setup Guide

## Prerequisites

Before installing RoboWCAG, ensure you have:

- Python 3.6 or higher
- pip (Python package installer)
- Robot Framework 4.0 or higher (installed automatically with RoboWCAG)

## Installation

### Install from PyPI (to be implemented)

```bash
pip install robotframework-robowcag
```

### Install from Source

```bash
git clone https://github.com/xleetsuperhax/RoboWCAG.git
cd RoboWCAG
pip install -e .
```

## Dependencies

RoboWCAG automatically installs the following dependencies:

### Required Dependencies
- `beautifulsoup4>=4.9.0` - HTML parsing
- `requests>=2.25.0` - HTTP requests
- `robotframework>=4.0.0` - Test automation framework
- `robotframework-browser>=6.0.0` - Browser automation
- `robotframework-requests>=0.9.0` - HTTP request library
- `Pillow>=8.0.0` - Image processing

### Development Dependencies (Optional)
- `pytest>=6.0.0` - Testing framework
- `pylint>=2.7.0` - Code linting
- `black>=21.5b2` - Code formatting
- `wheel>=0.36.0` - Package building
- `twine>=3.4.0` - Package publishing

## Configuration

### API Keys (Optional)

Some advanced features require API keys. I suggest that you et them as environment variables:

#### Vision API Key
For advanced image analysis and visual content validation:

```bash
# Linux/macOS
export WCAG_VISION_API_KEY="your_api_key_here"

# Windows
set WCAG_VISION_API_KEY=your_api_key_here
```

#### In Robot Framework
```robot
*** Settings ***
Suite Setup    Set Environment Variable    WCAG_VISION_API_KEY    your_api_key_here
```

### Browser Setup

For browser-based testing with Robot Framework Browser:

```bash
# Initialize browser drivers
rfbrowser init
```

## Quick Start Examples

```robot
*** Settings ***
Library    RoboWCAG

*** Variables ***
${TEST_URL}    https://example.com

*** Test Cases ***
Check Website Accessibility Level A
    ${issues}=    Check1_1_1_NonTextContent    url=${TEST_URL}
    Should Be Empty    ${issues}    msg=Found text alternative issues
    
    ${issues}=    Check2_1_1_KeyboardOperable    url=${TEST_URL}
    Should Be Empty    ${issues}    msg=Found keyboard accessibility issues
```

## Updating

### Update to Latest Version

```bash
pip install --upgrade robotframework-robowcag
```

### Check Current Version

```bash
pip show robotframework-robowcag
```

## Uninstallation

```bash
pip uninstall robotframework-robowcag
```

## Next Steps

After installation:

1. Read the [Main Documentation](../README.md)
2. Review [Perceivable Guidelines](perceivable.md)
3. Review [Operable Guidelines](operable.md)
4. Review [Understandable Guidelines](understandable.md)
5. Review [Robust Guidelines](robust.md)


## License

RoboWCAG is released under the MIT License. See LICENSE file for details.
