#!/usr/bin/env python3
"""
SCUM Dedicated Server Manager
A modern server management application for SCUM game servers on Windows.
"""

import sys
import os

# Ensure we can import from the project directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Main entry point"""
    print("Starting SCUM Dedicated Server Manager...")
    
    try:
        from gui.app import run_app
        run_app()
    except ImportError as e:
        print(f"Error: Missing dependency - {e}")
        print("\nPlease install required packages:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
