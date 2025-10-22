# RoboWCAG Documentation

Welcome to the RoboWCAG! RoboWCAG is a comprehensive Robot Framework-library for testing web content against the Web Content Accessibility Guidelines (WCAG) 2.1 standard.

## Overview

RoboWCAG is organized according to the four main WCAG principles:

1. **Perceivable** - Information and user interface components must be presentable to users in ways they can perceive
2. **Operable** - User interface components and navigation must be operable
3. **Understandable** - Information and the operation of the user interface must be understandable
4. **Robust** - Content must be robust enough that it can be interpreted by a wide variety of user agents, including assistive technologies

## Quick Start

### Installation

```bash
pip install robotframework-robowcag
```

### Basic Usage

#### Using with Robot Framework

```robot
*** Settings ***
Library    RoboWCAG

*** Test Cases ***
Check Text Alternatives
    Check1_1_1_NonTextContent    url=https://example.com

Check Keyboard Accessibility
    Check2_1_1_KeyboardOperable    url=https://example.com

Check Color Contrast
    Check1_4_3_ContrastMinimum    url=https://example.com
```

### Running Examples from Source

If you're working with the repository source code (not the installed package), you need to ensure Python can find the RoboWCAG module:

**Option 1: Use the helper script (recommended)**
```bash
./run_examples.sh examples/robust.robot
./run_examples.sh examples/perceivable.robot
```

**Option 2: Set PYTHONPATH manually**
```bash
PYTHONPATH=src robot examples/robust.robot
```

**Option 3: Install in development mode**
```bash
pip install -e .
robot examples/robust.robot
```

## Compliance Levels

WCAG 2.1 defines three levels of conformance:

- **Level A** - Minimum level of accessibility (Basic)
- **Level AA** - Addresses common barriers (Standard)
- **Level AAA** - Highest level of accessibility (Enhanced)

RoboWCAG supports testing at all three levels for applicable guidelines.

## API Key Requirements

Some advanced features require API keys for enhanced functionality:

- **Vision API** - For advanced image analysis and visual content validation
- Set via environment variable: `WCAG_VISION_API_KEY`

Without API keys, RoboWCAG will still perform basic checks but some advanced features will be limited.

## Documentation Structure

- **[Perceivable Guidelines](docs/perceivable.md)** - Text alternatives, time-based media, adaptability, and distinguishability
- **[Operable Guidelines](docs/operable.md)** - Keyboard accessibility, timing, seizures, navigation, and input modalities
- **[Understandable Guidelines](docs/understandable.md)** - Readability, predictability, and input assistance
- **[Robust Guidelines](docs/robust.md)** - Compatibility with assistive technologies

## Key Features

### Automated Testing
Run automated accessibility checks on web pages with comprehensive reporting

### Robot Framework Integration
Seamlessly integrates with Robot Framework for test automation

### Multiple Input Methods
- URL testing
- HTML content testing
- File-based testing
- Browser integration

### Detailed Reporting
- Issue identification with WCAG criterion references
- Specific recommendations for remediation
- Element-level detail for debugging

### Flexible Architecture
- Modular design based on WCAG principles
- Utility modules for common operations
- Extensible for custom checks

## License

MIT License - See LICENSE file for details
