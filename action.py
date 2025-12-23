#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Main InterfaceAction for the Link Farm plugin.
Provides toolbar button, menu actions, and coordinates sync operations.
"""

from typing import List
from qt.core import QMenu, QToolButton

from calibre.gui2.actions import InterfaceAction
from calibre.gui2 import error_dialog, info_dialog, question_dialog

from calibre_plugins.linkfarm.common import PLUGIN_NAME
from calibre_plugins.linkfarm.profile_manager import ProfileManager
from calibre_plugins.linkfarm.sync_engine import SyncEngine
from calibre_plugins.linkfarm.dialogs import SyncResultDialog, SyncAllResultsDialog


class LinkFarmAction(InterfaceAction):
    """Main action for Link Farm plugin."""

    name = PLUGIN_NAME
    action_spec = (PLUGIN_NAME, None,
                   'Sync books to devices via symlinks', None)
    action_type = 'current'
    dont_add_to_context_menu = False  # Add to context menu
    accepts_drops = False

    def genesis(self):
        """Initialize the action (called once when Calibre starts)."""
        # Load icon
        icon = self.load_plugin_icon()
        if icon:
            self.qaction.setIcon(icon)

        # Connect action
        self.qaction.triggered.connect(self.show_sync_menu)

        # Create menu
        self.menu = QMenu(self.gui)
        self.qaction.setMenu(self.menu)

        # Setup menu to populate dynamically
        self.menu.aboutToShow.connect(self.about_to_show_menu)

        # Initialize sync engine
        self._sync_engine = None

    @property
    def sync_engine(self):
        """Lazy-load sync engine to ensure it's always available."""
        if self._sync_engine is None:
            self._sync_engine = SyncEngine(self.gui)
        return self._sync_engine

    def initialization_complete(self):
        """Called when Calibre initialization is complete."""
        # Try to create custom column if it doesn't exist
        self.ensure_custom_column()

    def about_to_show_menu(self):
        """Populate menu dynamically when it's about to be shown."""
        self.menu.clear()

        # Get selected books
        rows = self.gui.library_view.selectionModel().selectedRows()
        selected_ids = [self.gui.library_view.model().id(r) for r in rows]

        # If books are selected, show book-specific actions
        if selected_ids:
            self.menu.addAction(f'{len(selected_ids)} book{"s" if len(selected_ids) > 1 else ""} selected',
                               lambda: None).setEnabled(False)
            self.menu.addSeparator()

            # Get all profiles
            all_profiles = ProfileManager.get_all_profiles()
            if all_profiles:
                # Add to Profile submenu
                add_menu = QMenu('Add to Sync Profile', self.menu)
                for profile_id, profile in all_profiles.items():
                    add_menu.addAction(
                        profile.name,
                        lambda pname=profile.name, ids=selected_ids: self.add_books_to_profile(ids, pname)
                    )
                self.menu.addMenu(add_menu)

                # Remove from Profile submenu
                remove_menu = QMenu('Remove from Sync Profile', self.menu)
                for profile_id, profile in all_profiles.items():
                    remove_menu.addAction(
                        profile.name,
                        lambda pname=profile.name, ids=selected_ids: self.remove_books_from_profile(ids, pname)
                    )
                self.menu.addMenu(remove_menu)

                self.menu.addSeparator()
                self.menu.addAction('Clear All Sync Profiles',
                                   lambda: self.remove_books_from_all_profiles(selected_ids))

            self.menu.addSeparator()

        # Sync All Profiles
        self.menu.addAction('Sync All Active Profiles', self.sync_all_profiles)

        self.menu.addSeparator()

        # Add action for each active profile
        profiles = ProfileManager.get_active_profiles()
        if profiles:
            for profile_id, profile in profiles.items():
                action = self.menu.addAction(
                    f'Sync: {profile.name}',
                    lambda pid=profile_id, pname=profile.name: self.sync_single_profile(pid, pname)
                )
        else:
            no_profiles_action = self.menu.addAction('No active profiles')
            no_profiles_action.setEnabled(False)

        self.menu.addSeparator()

        # Management actions
        self.menu.addAction('Manage Profiles...', self.show_config)

    def show_sync_menu(self):
        """Show the sync menu (when toolbar button is clicked)."""
        # Show menu at cursor position
        from qt.core import QCursor
        self.menu.exec(QCursor.pos())

    def sync_single_profile(self, profile_id: str, profile_name: str):
        """
        Sync a single profile.

        Args:
            profile_id: Profile ID to sync
            profile_name: Profile name (for display)
        """
        profile = ProfileManager.get_profile(profile_id)
        if not profile:
            error_dialog(
                self.gui, 'Profile Not Found',
                f'Profile "{profile_name}" no longer exists.',
                show=True
            )
            return

        # Validate profile
        is_valid, error_msg = profile.validate()
        if not is_valid:
            error_dialog(
                self.gui, 'Profile Configuration Error',
                f'Cannot sync profile "{profile_name}":\n{error_msg}',
                show=True
            )
            return

        # Perform sync
        try:
            result = self.sync_engine.sync_profile(profile)

            # Show results
            dialog = SyncResultDialog(self.gui, profile_name, result)
            dialog.exec()

            # Refresh library view if changes were made
            if result.total_changes() > 0:
                self.gui.library_view.model().refresh()

        except Exception as e:
            error_dialog(
                self.gui, 'Sync Error',
                f'An error occurred while syncing "{profile_name}":\n{str(e)}',
                show=True
            )

    def sync_all_profiles(self):
        """Sync all active profiles."""
        profiles = ProfileManager.get_active_profiles()

        if not profiles:
            info_dialog(
                self.gui, 'No Active Profiles',
                'There are no active profiles to sync.',
                show=True
            )
            return

        # Validate all profiles first
        invalid_profiles = []
        for profile_id, profile in profiles.items():
            is_valid, error_msg = profile.validate()
            if not is_valid:
                invalid_profiles.append((profile.name, error_msg))

        if invalid_profiles:
            error_messages = '\n'.join([f'• {name}: {msg}' for name, msg in invalid_profiles])
            error_dialog(
                self.gui, 'Profile Configuration Errors',
                f'The following profiles have configuration errors:\n\n{error_messages}',
                show=True
            )
            return

        # Perform sync for all profiles
        results = {}
        try:
            for profile_id, profile in profiles.items():
                result = self.sync_engine.sync_profile(profile)
                results[profile.name] = result

            # Show combined results
            dialog = SyncAllResultsDialog(self.gui, results)
            dialog.exec()

            # Refresh library view
            self.gui.library_view.model().refresh()

        except Exception as e:
            error_dialog(
                self.gui, 'Sync Error',
                f'An error occurred during sync:\n{str(e)}',
                show=True
            )

    def add_books_to_profile(self, book_ids: List[int], profile_name: str):
        """
        Add books to a sync profile.

        Args:
            book_ids: List of book IDs
            profile_name: Name of the profile to add books to
        """
        from calibre_plugins.linkfarm.profile_manager import prefs

        if not book_ids:
            return

        column_name = prefs['custom_column_name']
        db = self.gui.current_db.new_api

        try:
            # For each book, add profile name to the column
            updates = {}
            for book_id in book_ids:
                # Get current value
                current = db.field_for(column_name, book_id, default_value=None)

                # Build new value as a list
                if current is None or current == []:
                    new_value = [profile_name]
                elif isinstance(current, (list, tuple)):
                    # Already a list - add if not present
                    new_value = list(current)
                    if profile_name not in new_value:
                        new_value.append(profile_name)
                    else:
                        new_value = list(current)  # No change needed
                elif isinstance(current, str):
                    # String value - split and add
                    existing = [v.strip() for v in current.split(',') if v.strip()]
                    if profile_name not in existing:
                        existing.append(profile_name)
                    new_value = existing
                else:
                    new_value = [profile_name]

                # Only update if changed
                if new_value != current:
                    updates[book_id] = new_value

            if updates:
                # Apply updates
                db.set_field(column_name, updates)

                # Refresh view
                self.gui.library_view.model().refresh_ids(list(book_ids))

                info_dialog(
                    self.gui,
                    'Added to Profile',
                    f'Added {len(updates)} book(s) to profile "{profile_name}".',
                    show=True,
                    show_copy_button=False
                )
            else:
                info_dialog(
                    self.gui,
                    'Already in Profile',
                    f'All selected books are already in profile "{profile_name}".',
                    show=True,
                    show_copy_button=False
                )

        except Exception as e:
            error_dialog(
                self.gui,
                'Error Adding Books',
                f'Failed to add books to profile:\n{str(e)}',
                show=True
            )

    def remove_books_from_profile(self, book_ids: List[int], profile_name: str):
        """
        Remove books from a specific sync profile.

        Args:
            book_ids: List of book IDs
            profile_name: Name of the profile to remove books from
        """
        from calibre_plugins.linkfarm.profile_manager import prefs

        if not book_ids:
            return

        column_name = prefs['custom_column_name']
        db = self.gui.current_db.new_api

        try:
            # For each book, remove profile name from the column
            updates = {}
            for book_id in book_ids:
                # Get current value
                current = db.field_for(column_name, book_id, default_value=None)

                if current is None or current == []:
                    continue  # Nothing to remove

                # Build new value without this profile
                if isinstance(current, (list, tuple)):
                    new_value = [v for v in current if v != profile_name]
                elif isinstance(current, str):
                    existing = [v.strip() for v in current.split(',') if v.strip()]
                    new_value = [v for v in existing if v != profile_name]
                else:
                    continue

                # Only update if changed
                if new_value != current:
                    updates[book_id] = new_value

            if updates:
                # Apply updates
                db.set_field(column_name, updates)

                # Refresh view
                self.gui.library_view.model().refresh_ids(list(book_ids))

                info_dialog(
                    self.gui,
                    'Removed from Profile',
                    f'Removed {len(updates)} book(s) from profile "{profile_name}".',
                    show=True,
                    show_copy_button=False
                )
            else:
                info_dialog(
                    self.gui,
                    'Not in Profile',
                    f'No selected books were in profile "{profile_name}".',
                    show=True,
                    show_copy_button=False
                )

        except Exception as e:
            error_dialog(
                self.gui,
                'Error Removing Books',
                f'Failed to remove books from profile:\n{str(e)}',
                show=True
            )

    def remove_books_from_all_profiles(self, book_ids: List[int]):
        """
        Remove books from all sync profiles.

        Args:
            book_ids: List of book IDs
        """
        from calibre_plugins.linkfarm.profile_manager import prefs

        if not book_ids:
            return

        column_name = prefs['custom_column_name']
        db = self.gui.current_db.new_api

        try:
            # Clear the column for all selected books
            updates = {book_id: [] for book_id in book_ids}
            db.set_field(column_name, updates)

            # Refresh view
            self.gui.library_view.model().refresh_ids(list(book_ids))

            info_dialog(
                self.gui,
                'Books Removed from Profiles',
                f'Removed {len(book_ids)} book(s) from all sync profiles.',
                show=True,
                show_copy_button=False
            )

        except Exception as e:
            error_dialog(
                self.gui,
                'Error Removing Books',
                f'Failed to remove books from profiles:\n{str(e)}',
                show=True
            )

    def show_config(self):
        """Show the configuration dialog."""
        self.interface_action_base_plugin.do_user_config(self.gui)

    def ensure_custom_column(self):
        """
        Ensure the custom column exists, creating it if necessary.
        This is called automatically on startup.
        """
        from calibre_plugins.linkfarm.profile_manager import prefs

        # Only try if using custom column method
        if prefs['selection_method'] != 'custom_column':
            return

        column_name = prefs['custom_column_name']
        label = column_name.lstrip('#')  # Remove # prefix if present

        db = self.gui.current_db

        # Check if column already exists
        custom_cols = db.field_metadata.custom_field_metadata()
        if f'#{label}' in custom_cols:
            # Column already exists
            return

        # Try to create the column
        try:
            # Create a multi-value text column for profile selection
            # This allows selecting multiple profiles per book (like tags)
            db.create_custom_column(
                label=label,
                name='Sync Profiles',  # Display name
                datatype='text',  # Text type
                is_multiple=True,  # Allow multiple values (comma-separated)
                display={'is_names': False}  # Don't treat as names
            )

            # Force a complete database refresh to make column visible
            self.gui.library_view.model().db.new_api.clear_caches()
            self.gui.library_view.model().db.refresh()

            # Refresh various views
            self.gui.library_view.model().reset()
            self.gui.tags_view.recount()

            # Get the column state and make sure it's visible
            try:
                # Add column to visible columns if not already there
                hidden_cols = set(self.gui.library_view.get_state().get('hidden_columns', []))
                col_key = f'#{label}'
                if col_key in hidden_cols:
                    hidden_cols.remove(col_key)
                    state = self.gui.library_view.get_state()
                    state['hidden_columns'] = list(hidden_cols)
                    self.gui.library_view.apply_state(state)
            except:
                pass

            # Notify user
            info_dialog(
                self.gui,
                'Custom Column Created',
                f'The custom column "#{label}" has been created automatically.\n\n'
                f'This column works like tags - you can select multiple profiles per book.\n'
                f'Right-click on books and use the Link Farm menu to add them to profiles.\n\n'
                f'If you don\'t see it, try restarting Calibre.',
                show=True,
                show_copy_button=False
            )

        except Exception as e:
            # Column creation failed - might need user permission
            # Show instructions on how to create it manually
            error_dialog(
                self.gui,
                'Custom Column Setup Required',
                f'The plugin needs a custom column to track which books to sync.\n\n'
                f'Please create it manually:\n\n'
                f'1. Go to: Preferences → Add your own columns\n'
                f'2. Click "Add custom column"\n'
                f'3. Set:\n'
                f'   • Lookup name: {label}\n'
                f'   • Column heading: Sync\n'
                f'   • Column type: Yes/No\n'
                f'4. Click OK\n\n'
                f'Error details: {str(e)}',
                show=True,
                show_copy_button=False
            )

    def library_changed(self, db):
        """Called when the library is changed."""
        # Reinitialize sync engine with new database
        self._sync_engine = None  # Will be recreated on next access
        # Ensure custom column exists in new library
        self.ensure_custom_column()

    def load_plugin_icon(self):
        """Load the plugin icon from embedded data or fallback to built-in."""
        try:
            from qt.core import QIcon, QPixmap
            import base64

            # Method 1: Load from embedded base64 data
            try:
                from calibre_plugins.linkfarm.icon_resources import PLUGIN_ICON_DATA

                # Decode base64 and create pixmap
                icon_bytes = base64.b64decode(PLUGIN_ICON_DATA.strip())
                pixmap = QPixmap()
                pixmap.loadFromData(icon_bytes)

                if not pixmap.isNull():
                    print(f"[Link Farm] ✓ Loaded custom icon from embedded data")
                    return QIcon(pixmap)
                else:
                    print(f"[Link Farm] Custom icon pixmap is null")
            except Exception as e:
                print(f"[Link Farm] Failed to load embedded icon: {e}")

            # Method 2: Use a Calibre built-in icon as fallback
            try:
                from calibre.gui2 import I
                import os

                # Try various link-related Calibre icons
                for icon_name in ['chain.png', 'lt.png', 'metadata.png']:
                    try:
                        icon_path = I(icon_name)  # I() returns a path string

                        if icon_path and os.path.exists(icon_path):
                            pixmap = QPixmap(icon_path)
                            if not pixmap.isNull():
                                print(f"[Link Farm] Using Calibre built-in icon: {icon_name}")
                                return QIcon(pixmap)
                    except Exception as e:
                        continue
            except Exception as e:
                print(f"[Link Farm] Built-in icon import failed: {e}")

        except Exception as e:
            print(f"[Link Farm] Failed to load icon: {e}")

        return None

    def shutting_down(self):
        """Called when Calibre is shutting down."""
        pass
