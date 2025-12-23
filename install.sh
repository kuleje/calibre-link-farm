#!/bin/bash
# Installation script for Link Farm plugin

set -e

echo "Link Farm - Calibre Plugin Installer"
echo "====================================="
echo ""

# Create plugin ZIP file
echo "Creating plugin ZIP file..."
zip -r linkfarm.zip \
    __init__.py \
    action.py \
    common.py \
    config.py \
    dialogs.py \
    profile_manager.py \
    sync_engine.py \
    plugin-import-name-linkfarm.txt \
    images/*.png \
    -x "*.pyc" \
    -x "__pycache__/*" \
    -x ".git/*" \
    -x "*.swp" \
    -x ".DS_Store"

echo "✓ Created linkfarm.zip"
echo ""
echo "Installation instructions:"
echo ""
echo "1. Open Calibre"
echo "2. Go to: Preferences → Plugins"
echo "3. Click: Load plugin from file"
echo "4. Select: $(pwd)/linkfarm.zip"
echo "5. Restart Calibre"
echo ""
echo "After installation:"
echo "- Create a custom column named 'sync_profiles' (Yes/No type)"
echo "- Configure the plugin: Preferences → Plugins → Link Farm → Customize"
echo "- Create sync profiles for your devices"
echo ""
echo "See README.md for detailed setup and usage instructions."
