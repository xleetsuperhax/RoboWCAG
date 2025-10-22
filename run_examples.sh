#!/bin/bash
# Helper script to run RoboWCAG examples with correct PYTHONPATH

# Set PYTHONPATH to include the src directory
export PYTHONPATH="${PWD}/src:${PYTHONPATH}"

# Run robot with the provided arguments
python3 -m robot "$@"
