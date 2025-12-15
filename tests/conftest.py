import sys
import os

# Add project root (/app) to Python path so "import app" works
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
