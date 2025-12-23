#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Installation script for Link Farm plugin.
Creates a plugin ZIP file that can be loaded into Calibre.
"""

import os
import zipfile
from pathlib import Path

def create_plugin_zip():
    """Create the plugin ZIP file."""

    # Files to include in the plugin
    files_to_include = [
        '__init__.py',
        'action.py',
        'common.py',
        'config.py',
        'dialogs.py',
        'profile_manager.py',
        'sync_engine.py',
        'icon_resources.py',
        'plugin-import-name-linkfarm.txt',
        'images/icon.png',
        'images/synced.png',
        'images/pending.png',
        'images/error.png',
    ]

    # Output file
    output_file = 'linkfarm.zip'

    print("Link Farm - Calibre Plugin Installer")
    print("=" * 45)
    print()
    print("Creating plugin ZIP file...")

    # Create ZIP file
    with zipfile.ZipFile(output_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in files_to_include:
            if os.path.exists(file_path):
                zipf.write(file_path)
                print(f"  ✓ Added {file_path}")
            else:
                print(f"  ✗ Warning: {file_path} not found")

    print()
    print(f"✓ Created {output_file}")
    print()
    print("Installation instructions:")
    print()
    print("1. Open Calibre")
    print("2. Go to: Preferences → Plugins")
    print("3. Click: Load plugin from file")
    print(f"4. Select: {os.path.abspath(output_file)}")
    print("5. Restart Calibre")
    print()
    print("After installation:")
    print("- The custom column will be created automatically on first use!")
    print("- Configure the plugin: Preferences → Plugins → Link Farm → Customize")
    print("- Create sync profiles for your devices")
    print()
    print("See README.md for detailed setup and usage instructions.")
    print()

    return output_file

if __name__ == '__main__':
    try:
        output = create_plugin_zip()
        print(f"Plugin ready: {output}")
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
