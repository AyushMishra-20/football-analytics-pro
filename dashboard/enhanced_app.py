"""
Football Analytics Pro - Entry Point Wrapper for Streamlit Cloud & Local Deployments.
Forwards execution to the root multi-page platform (app.py) while maintaining 
backward compatibility with existing Streamlit Cloud configurations.
"""

import sys
import os

# Resolve project root directory
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Switch working directory context to project root
os.chdir(project_root)

# Execute the main flagship platform
entry_file = os.path.join(project_root, "app.py")
with open(entry_file, "r", encoding="utf-8") as f:
    app_code = f.read()

exec(compile(app_code, entry_file, "exec"), globals())
