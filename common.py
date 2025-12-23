#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Common utilities and constants for the Link Farm plugin.
"""

import re
import os
from typing import Optional

# Plugin constants
PLUGIN_NAME = 'Link Farm'
PLUGIN_VERSION = (1, 0, 0)
CUSTOM_DATA_KEY = 'linkfarm_sync_state'

# Sync status constants
STATUS_SYNCED = 'synced'
STATUS_PENDING = 'pending'
STATUS_ERROR = 'error'
STATUS_NONE = 'none'


def sanitize_filename(filename: str) -> str:
    """
    Remove or replace problematic characters from filenames.

    Args:
        filename: The filename to sanitize

    Returns:
        Sanitized filename safe for use on most file systems
    """
    if not filename:
        return 'Unknown'

    # Remove invalid characters for Windows/Unix filesystems
    # Invalid chars: < > : " / \ | ? *
    filename = re.sub(r'[<>:"/\\|?*]', '', filename)

    # Replace multiple spaces with single space
    filename = re.sub(r'\s+', ' ', filename)

    # Remove leading/trailing spaces and dots
    filename = filename.strip('. ')

    # Limit length to avoid filesystem limits
    # Leave room for extension and book_id suffix if needed
    max_length = 200
    if len(filename) > max_length:
        filename = filename[:max_length]

    # Return Unknown if empty after sanitization
    return filename if filename else 'Unknown'


def get_safe_title(title: str, book_id: Optional[int] = None) -> str:
    """
    Get a safe filename from a book title, optionally with book_id suffix.

    Args:
        title: The book title
        book_id: Optional book ID to append for uniqueness

    Returns:
        Safe filename
    """
    safe = sanitize_filename(title)
    if book_id is not None:
        safe = f"{safe} ({book_id})"
    return safe


def ensure_dir_exists(path: str) -> bool:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: The directory path

    Returns:
        True if directory exists or was created, False otherwise
    """
    try:
        os.makedirs(path, exist_ok=True)
        return True
    except Exception:
        return False


def is_valid_directory(path: str) -> bool:
    """
    Check if a path is a valid, accessible directory.

    Args:
        path: The directory path to check

    Returns:
        True if path is a valid, accessible directory
    """
    try:
        return os.path.isdir(path) and os.access(path, os.W_OK)
    except Exception:
        return False


def get_relative_path(source: str, target_dir: str) -> str:
    """
    Get a relative path from target_dir to source.

    Args:
        source: Source file path
        target_dir: Target directory path

    Returns:
        Relative path from target_dir to source
    """
    try:
        return os.path.relpath(source, target_dir)
    except ValueError:
        # On Windows, relpath fails if source and target are on different drives
        return source


def format_bytes(size: int) -> str:
    """
    Format byte size as human-readable string.

    Args:
        size: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
