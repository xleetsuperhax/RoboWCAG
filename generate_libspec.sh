#!/bin/bash
# Script to generate library specification files for IDE support

echo "Generating RoboWCAG library specification..."
python3 -m robot.libdoc RoboWCAG src/RoboWCAG/RoboWCAG.libspec 2>&1

if [ $? -eq 0 ]; then
    echo "✓ Library specification generated successfully: src/RoboWCAG/RoboWCAG.libspec"
    echo ""
    echo "This file helps IDEs like VS Code, PyCharm, and RIDE provide:"
    echo "  - Keyword autocompletion"
    echo "  - Keyword documentation on hover"
    echo "  - Jump to definition"
    echo ""
    echo "Your IDE should automatically detect this file."
    echo "If not, you may need to:"
    echo "  1. Restart your IDE"
    echo "  2. Reload the workspace"
    echo "  3. Configure the libspec path in IDE settings"
else
    echo "✗ Failed to generate library specification"
    exit 1
fi
