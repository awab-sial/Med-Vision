#!/usr/bin/env python
"""
Streamlit app launcher with proper path setup.

Run this instead of 'streamlit run dashboard/app.py'
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now import and run streamlit
import streamlit.cli as stcli

# Run the dashboard app
sys.argv = ["streamlit", "run", str(project_root / "dashboard" / "app.py")]
stcli.main()
