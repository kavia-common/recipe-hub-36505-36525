import json
import os

# Import app after all routers are wired in main.py
from src.api.main import app

"""
Utility script to regenerate OpenAPI specification file.

Usage:
  python -m src.api.generate_openapi

This will write the OpenAPI JSON to interfaces/openapi.json for use
by other containers or documentation tooling.
"""

# Generate OpenAPI after app initialization
openapi_schema = app.openapi()

# Write to interfaces/openapi.json
output_dir = "interfaces"
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "openapi.json")

with open(output_path, "w") as f:
    json.dump(openapi_schema, f, indent=2)
