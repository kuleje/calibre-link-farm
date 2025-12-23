#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Simple script to create placeholder icons for the Link Farm plugin.
Run this script to generate basic PNG icons if you don't have custom icons yet.

Requires: Pillow (PIL)
Install with: pip install Pillow
"""

try:
    from PIL import Image, ImageDraw, ImageFont
    import os

    def create_icon(filename, size, color, text=''):
        """Create a simple colored icon with optional text."""
        img = Image.new('RGBA', (size, size), color)
        if text:
            draw = ImageDraw.Draw(img)
            # Use default font
            try:
                # Try to use a larger font size
                font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size // 3)
            except:
                font = ImageFont.load_default()

            # Center text
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            position = ((size - text_width) // 2, (size - text_height) // 2)

            draw.text(position, text, fill='white', font=font)

        return img

    # Create images directory if it doesn't exist
    os.makedirs('images', exist_ok=True)

    # Main plugin icon (blue with link symbol)
    icon = create_icon('icon.png', 64, (70, 130, 180), '🔗')
    icon.save('images/icon.png')
    print('Created images/icon.png')

    # Synced icon (green checkmark)
    synced = create_icon('synced.png', 32, (50, 205, 50), '✓')
    synced.save('images/synced.png')
    print('Created images/synced.png')

    # Pending icon (orange clock)
    pending = create_icon('pending.png', 32, (255, 165, 0), '⏱')
    pending.save('images/pending.png')
    print('Created images/pending.png')

    # Error icon (red X)
    error = create_icon('error.png', 32, (220, 20, 60), '✗')
    error.save('images/error.png')
    print('Created images/error.png')

    print('\nIcon creation complete!')
    print('Note: These are simple placeholder icons. You may want to replace them with custom designs.')

except ImportError:
    print('Error: Pillow (PIL) is not installed.')
    print('Install it with: pip install Pillow')
    print('\nAlternatively, you can create the following PNG images manually:')
    print('  images/icon.png - Main plugin icon (64x64)')
    print('  images/synced.png - Success indicator (32x32, green)')
    print('  images/pending.png - Pending indicator (32x32, orange)')
    print('  images/error.png - Error indicator (32x32, red)')
except Exception as e:
    print(f'Error creating icons: {e}')
    print('\nYou can create the following PNG images manually:')
    print('  images/icon.png - Main plugin icon (64x64)')
    print('  images/synced.png - Success indicator (32x32, green)')
    print('  images/pending.png - Pending indicator (32x32, orange)')
    print('  images/error.png - Error indicator (32x32, red)')
