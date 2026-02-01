#!/usr/bin/env python3
"""
Safely validate kaggle.json without exposing credentials.
"""
import json
import os
from pathlib import Path


def check_kaggle_credentials():
    """Check if kaggle.json exists and has required fields."""
    kaggle_dir = Path.home() / ".kaggle"
    kaggle_file = kaggle_dir / "kaggle.json"
    
    print(f"Checking: {kaggle_file}")
    
    # Check if file exists
    if not kaggle_file.exists():
        print("❌ FAILED: File does not exist")
        return False
    
    # Try to load JSON
    try:
        with open(kaggle_file, 'r') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ FAILED: Invalid JSON format - {e}")
        return False
    except Exception as e:
        print(f"❌ FAILED: Cannot read file - {e}")
        return False
    
    # Check for required fields
    required_fields = ["username", "key"]
    missing_fields = []
    invalid_fields = []
    
    for field in required_fields:
        if field not in config:
            missing_fields.append(field)
        elif not config[field] or config[field] in ["test_user", "test_key_1234567890abcdef", ""]:
            invalid_fields.append(field)
    
    # Report results
    if missing_fields:
        print(f"❌ FAILED: Missing fields: {', '.join(missing_fields)}")
        return False
    
    if invalid_fields:
        print(f"❌ FAILED: Invalid values in fields: {', '.join(invalid_fields)}")
        print("   These appear to be placeholder/test values, not real credentials.")
        return False
    
    print("✓ OK: Credentials file is valid")
    print(f"   - username: {config['username'][:3]}***{config['username'][-2:]}")
    print(f"   - key: ***{config['key'][-8:]}")
    return True


if __name__ == "__main__":
    success = check_kaggle_credentials()
    exit(0 if success else 1)
