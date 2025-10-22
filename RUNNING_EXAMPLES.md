# Running RoboWCAG Examples

This guide explains how to run the example Robot Framework test files from the RoboWCAG repository.

## The Issue

When running `robot examples/robust.robot` directly, you may see errors like:
```
No keyword with name 'VerifyGuideline4_1_ComplianceA' found.
```

This happens because Robot Framework cannot find the RoboWCAG module. The module is located in the `src/` directory, and Python needs to know where to look for it.

## Solutions

### Option 1: Use the Helper Script (Recommended)

We provide a `run_examples.sh` script that automatically sets up the Python path:

```bash
# Run a specific example
./run_examples.sh examples/robust.robot

# Run with dry-run to check for syntax errors
./run_examples.sh --dryrun examples/perceivable.robot

# Run all examples
./run_examples.sh examples/*.robot
```

### Option 2: Set PYTHONPATH Manually

If you prefer to run robot directly, set the PYTHONPATH environment variable:

```bash
# On Linux/Mac
PYTHONPATH=src robot examples/robust.robot

# On Windows (PowerShell)
$env:PYTHONPATH="src"
robot examples/robust.robot

# On Windows (Command Prompt)
set PYTHONPATH=src
robot examples/robust.robot
```

### Option 3: Install in Development Mode

Install the package in editable/development mode, which makes it available system-wide:

```bash
pip install -e .

# Now you can run robot normally
robot examples/robust.robot
```

## Verifying the Setup

All example files have been updated to use the simplified import syntax:

```robot
*** Settings ***
Library    RoboWCAG
```

This single import gives you access to all 70+ WCAG testing keywords:
- All Perceivable keywords (1.1, 1.3, 1.4)
- All Operable keywords (2.1, 2.4)
- All Understandable keywords (3.1, 3.3)
- All Robust keywords (4.1)

## Available Examples

- `examples/perceivable.robot` - 21 tests for WCAG Perceivable criteria
- `examples/operable.robot` - 15 tests for WCAG Operable criteria
- `examples/understandable.robot` - 14 tests for WCAG Understandable criteria
- `examples/robust.robot` - 4 tests for WCAG Robust criteria

## Troubleshooting

If you still see keyword not found errors:

1. Verify the import works in Python:
   ```bash
   PYTHONPATH=src python3 -c "import RoboWCAG; print('Success!')"
   ```

2. Check that all dependencies are installed:
   ```bash
   pip install beautifulsoup4 requests robotframework Pillow
   ```

3. Make sure you're in the project root directory when running the commands.
