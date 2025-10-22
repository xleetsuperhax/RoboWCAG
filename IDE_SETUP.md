# IDE Setup for RoboWCAG Keyword Discovery

If your IDE shows "Keyword definition not found" warnings for RoboWCAG keywords, follow this guide to fix it.

## The Issue

Your IDE cannot find keyword definitions like `Check2_1_1_KeyboardOperable` even though tests run correctly. This happens because IDEs need a library specification file to discover keywords.

## Quick Fix

Run this command from the project root:

```bash
./generate_libspec.sh
```

This generates `src/RoboWCAG/RoboWCAG.libspec` which contains all keyword definitions for IDE discovery.

## IDE-Specific Configuration

### VS Code with Robot Framework Language Server

1. **Install the extension:**
   - Install "Robot Framework Language Server" by Robocorp

2. **Generate the libspec file:**
   ```bash
   ./generate_libspec.sh
   ```

3. **Configure the extension** (create/edit `.vscode/settings.json`):
   ```json
   {
     "robot.python.executable": "python3",
     "robot.pythonpath": [
       "${workspaceFolder}/src"
     ],
     "robot.libraries.libdoc.needsArgs": [
       "RoboWCAG"
     ]
   }
   ```

4. **Restart VS Code** - Keywords should now be recognized

### PyCharm with Robot Framework Plugin

1. **Install the plugin:**
   - Go to Settings → Plugins
   - Search for "Robot Framework Support"
   - Install and restart

2. **Generate the libspec file:**
   ```bash
   ./generate_libspec.sh
   ```

3. **Configure the plugin:**
   - Go to Settings → Languages & Frameworks → Robot Framework
   - Add `src` to the Python path
   - The plugin should auto-discover the libspec file

4. **Invalidate caches:**
   - File → Invalidate Caches / Restart

### RIDE (Robot Framework IDE)

1. **Generate the libspec file:**
   ```bash
   ./generate_libspec.sh
   ```

2. **Add to PYTHONPATH:**
   - Tools → Preferences → Libraries
   - Add the project's `src` directory to PYTHONPATH

3. **Import the library:**
   - In your test file, add `Library    RoboWCAG`
   - Right-click → Reload
   - Keywords should appear in autocomplete

## Verification

After setup, you should be able to:

1. **See keyword suggestions** when typing `Check` or `Verify`
2. **Get documentation on hover** over keywords
3. **Jump to definition** (Ctrl+Click or Cmd+Click)
4. **See no warnings** for valid RoboWCAG keywords

## Example Verification Test

Create a test file with this content:

```robot
*** Settings ***
Library    RoboWCAG

*** Test Cases ***
Test IDE Recognition
    # These keywords should show autocomplete and documentation:
    Check1_1_1_NonTextContent    url=https://example.com
    Check2_1_1_KeyboardOperable    url=https://example.com
    VerifyGuideline4_1_ComplianceA    url=https://example.com
```

If your IDE recognizes these keywords (shows documentation, no warnings), setup is complete!

## Troubleshooting

### Keywords still not found

1. **Ensure RoboWCAG is installed:**
   ```bash
   pip install -e .
   ```

2. **Regenerate the libspec:**
   ```bash
   ./generate_libspec.sh
   ```

3. **Restart your IDE completely**

4. **Check PYTHONPATH includes `src/`:**
   ```bash
   export PYTHONPATH="${PWD}/src:${PYTHONPATH}"
   ```

### Libspec generation fails

Make sure RoboWCAG is installed:
```bash
pip install -e .
python3 -c "import RoboWCAG; print('OK')"
```

### IDE doesn't detect the libspec file

Some IDEs may need the libspec in a specific location. Try:

```bash
# Generate in multiple formats
python3 -m robot.libdoc RoboWCAG RoboWCAG.xml
python3 -m robot.libdoc RoboWCAG::Check1_1_1_NonTextContent check_sample.html
```

Then configure your IDE to look in the project root.

## Manual Libspec Generation

If the script doesn't work, generate manually:

```bash
# Generate XML format
python3 -m robot.libdoc RoboWCAG src/RoboWCAG/RoboWCAG.xml

# Generate HTML format (for viewing)
python3 -m robot.libdoc RoboWCAG RoboWCAG.html
```

## Available Keywords

The library provides 70+ keywords across 4 WCAG principles:

- **Perceivable** (Check1_x_x_* keywords)
- **Operable** (Check2_x_x_* keywords)
- **Understandable** (Check3_x_x_* keywords)
- **Robust** (Check4_x_x_* keywords)
- **Compliance Verification** (VerifyGuidelineX_X_Compliance* keywords)

All keywords are available with:
```robot
Library    RoboWCAG
```
