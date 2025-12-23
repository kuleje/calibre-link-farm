#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Link Farm - Calibre Plugin
Create and manage symlinks from sync directories to Calibre library books.

Supports:
- Multiple named sync profiles (e.g., Kindle, Tablet)
- Configurable format preferences
- Flat or structured directory layouts
- Visual sync status indicators
- Manual sync control
"""

from calibre.customize import InterfaceActionBase

__license__ = 'GPL v3'
__copyright__ = '2025'
__docformat__ = 'restructuredtext en'


class LinkFarmPlugin(InterfaceActionBase):
    """
    Link Farm plugin for Calibre.

    Creates and manages symlinks from external directories to Calibre library books,
    enabling easy syncing to multiple devices with different format preferences.
    """

    name = 'Link Farm'
    description = (
        'Create and manage symlinks to books for syncing to external devices. '
        'Supports multiple profiles with different format preferences and directory structures.'
    )
    supported_platforms = ['linux', 'osx', 'windows']
    author = 'Link Farm Contributors'
    version = (1, 0, 0)
    minimum_calibre_version = (5, 0, 0)

    # Points to the actual plugin implementation
    actual_plugin = 'calibre_plugins.linkfarm.action:LinkFarmAction'

    def is_customizable(self):
        """This plugin is customizable via a configuration dialog."""
        return True

    def config_widget(self):
        """Return the configuration widget."""
        from calibre_plugins.linkfarm.config import ConfigWidget
        return ConfigWidget()

    def save_settings(self, config_widget):
        """
        Save the settings from the configuration widget.

        Args:
            config_widget: The ConfigWidget instance
        """
        if config_widget.validate():
            config_widget.save_settings()
