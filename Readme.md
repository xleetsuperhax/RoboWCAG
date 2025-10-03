# RoboWCAG

A Python library for testing web content against the Web Content Accessibility Guidelines (WCAG) 2.1. This library provides automated testing tools to help identify potential accessibility issues in web applications.

## Features

- Tests web content against WCAG 2.1 success criteria
- Organized by WCAG principles: Perceivable, Operable, Understandable, Robust
- Provides both Python API and Robot Framework keywords
- Comprehensive reporting of accessibility issues
- Configurable testing levels (A, AA, AAA)

## Installation

```bash
pip install RoboWCAG
```

Or install from the source:

```bash
git clone https://github.com/xleetsuperhax/RoboWCAG.git
cd RoboWCAG
pip install -e .
```

## Quick Start

```robotframework
*** Settings ***
Library    RoboWCAG.operable.keyboard_accessible
Library    RoboWCAG.operable.navigable

*** Test Cases ***
Test Keyboard Accessibility Level A
    ${html}=    Get Page HTML    https://example.com
    ${compliance}=    Check Keyboard Accessibility Level A    ${html}
    Should Be True    ${compliance}
```

## Structure

The library is organized according to the four main WCAG principles:

1. **Perceivable**: Information and user interface components must be presentable to users in ways they can perceive.
   - Text Alternatives
   - Time-based Media
   - Adaptable
   - Distinguishable

2. **Operable**: User interface components and navigation must be operable.
   - Keyboard Accessible
   - Enough Time
   - Seizures
   - Navigable
   - Input Modalities

3. **Understandable**: Information and the operation of the user interface must be understandable.
   - Readable
   - Predictable
   - Input Assistance

4. **Robust**: Content must be robust enough that it can be interpreted reliably by a wide variety of user agents, including assistive technologies.
   - Compatible

## License

MIT License