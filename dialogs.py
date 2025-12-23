#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Dialogs for the Link Farm plugin.
"""

from qt.core import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                     QLineEdit, QCheckBox, QListWidget, QRadioButton,
                     QGroupBox, QFormLayout, QFileDialog, QMessageBox,
                     QTextEdit, Qt)

from calibre_plugins.linkfarm.profile_manager import ProfileManager, SyncProfile


class ProfileEditorDialog(QDialog):
    """Dialog for creating/editing sync profiles."""

    def __init__(self, parent, profile: SyncProfile = None):
        """
        Initialize the profile editor dialog.

        Args:
            parent: Parent widget
            profile: Existing profile to edit, or None for new profile
        """
        QDialog.__init__(self, parent)
        self.profile = profile
        self.is_new = (profile is None)

        self.setWindowTitle('New Profile' if self.is_new else 'Edit Profile')
        self.resize(600, 500)

        self.layout = QVBoxLayout(self)
        self.setLayout(self.layout)

        self.setup_ui()
        if self.profile:
            self.load_profile_data()

    def setup_ui(self):
        """Setup the user interface."""
        # Profile name
        name_layout = QFormLayout()
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('e.g., Kindle, Tablet, Phone')
        name_layout.addRow('Profile Name:', self.name_edit)
        self.layout.addLayout(name_layout)

        # Target directory
        dir_group = QGroupBox('Target Directory')
        dir_layout = QHBoxLayout()

        self.directory_edit = QLineEdit()
        self.directory_edit.setPlaceholderText('/path/to/sync/directory')
        dir_layout.addWidget(self.directory_edit)

        self.browse_btn = QPushButton('Browse...')
        self.browse_btn.clicked.connect(self.browse_directory)
        dir_layout.addWidget(self.browse_btn)

        dir_group.setLayout(dir_layout)
        self.layout.addWidget(dir_group)

        # Format priority
        format_group = QGroupBox('Format Priority')
        format_layout = QVBoxLayout()

        format_layout.addWidget(QLabel('Select formats in order of preference (top = highest priority):'))

        self.format_list = QListWidget()
        self.format_list.setMaximumHeight(150)
        format_layout.addWidget(self.format_list)

        # Add common formats
        for fmt in ['EPUB', 'MOBI', 'AZW3', 'PDF', 'AZW', 'FB2', 'LIT', 'LRF', 'HTMLZ', 'TXT']:
            self.format_list.addItem(fmt)

        # Format list buttons
        format_btn_layout = QHBoxLayout()

        self.move_up_btn = QPushButton('Move Up')
        self.move_up_btn.clicked.connect(self.move_format_up)
        format_btn_layout.addWidget(self.move_up_btn)

        self.move_down_btn = QPushButton('Move Down')
        self.move_down_btn.clicked.connect(self.move_format_down)
        format_btn_layout.addWidget(self.move_down_btn)

        format_btn_layout.addStretch()
        format_layout.addLayout(format_btn_layout)

        format_group.setLayout(format_layout)
        self.layout.addWidget(format_group)

        # Directory structure
        structure_group = QGroupBox('Directory Structure')
        structure_layout = QVBoxLayout()

        self.flat_radio = QRadioButton('Flat (all files in target directory)')
        self.structured_radio = QRadioButton('Preserve author subdirectories')
        self.flat_radio.setChecked(True)

        structure_layout.addWidget(self.flat_radio)
        structure_layout.addWidget(self.structured_radio)

        structure_group.setLayout(structure_layout)
        self.layout.addWidget(structure_group)

        # Active checkbox
        self.active_checkbox = QCheckBox('Enable this profile')
        self.active_checkbox.setChecked(True)
        self.layout.addWidget(self.active_checkbox)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.save_btn = QPushButton('Save')
        self.save_btn.clicked.connect(self.save_profile)
        self.save_btn.setDefault(True)
        button_layout.addWidget(self.save_btn)

        self.cancel_btn = QPushButton('Cancel')
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)

        self.layout.addLayout(button_layout)

    def load_profile_data(self):
        """Load existing profile data into the form."""
        self.name_edit.setText(self.profile.name)
        self.directory_edit.setText(self.profile.target_directory)
        self.active_checkbox.setChecked(self.profile.active)

        if self.profile.preserve_structure:
            self.structured_radio.setChecked(True)
        else:
            self.flat_radio.setChecked(True)

        # Reorder format list based on priority
        if self.profile.format_priority:
            # Clear current list
            self.format_list.clear()

            # Add formats in priority order
            for fmt in self.profile.format_priority:
                self.format_list.addItem(fmt)

            # Add any missing common formats
            existing = set(self.profile.format_priority)
            for fmt in ['EPUB', 'MOBI', 'AZW3', 'PDF', 'AZW', 'FB2', 'LIT', 'LRF', 'HTMLZ', 'TXT']:
                if fmt not in existing:
                    self.format_list.addItem(fmt)

    def browse_directory(self):
        """Open directory browser."""
        directory = QFileDialog.getExistingDirectory(
            self, 'Select Target Directory',
            self.directory_edit.text() or ''
        )
        if directory:
            self.directory_edit.setText(directory)

    def move_format_up(self):
        """Move selected format up in priority."""
        current_row = self.format_list.currentRow()
        if current_row > 0:
            item = self.format_list.takeItem(current_row)
            self.format_list.insertItem(current_row - 1, item)
            self.format_list.setCurrentRow(current_row - 1)

    def move_format_down(self):
        """Move selected format down in priority."""
        current_row = self.format_list.currentRow()
        if current_row < self.format_list.count() - 1 and current_row >= 0:
            item = self.format_list.takeItem(current_row)
            self.format_list.insertItem(current_row + 1, item)
            self.format_list.setCurrentRow(current_row + 1)

    def get_format_priority(self):
        """Get the format priority list from the UI."""
        formats = []
        for i in range(self.format_list.count()):
            formats.append(self.format_list.item(i).text())
        return formats

    def validate(self):
        """Validate form data."""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, 'Validation Error', 'Please enter a profile name.')
            return False

        # Check for duplicate name
        if ProfileManager.profile_name_exists(name, exclude_id=self.profile.id if self.profile else None):
            QMessageBox.warning(self, 'Validation Error',
                              f'A profile named "{name}" already exists. Please choose a different name.')
            return False

        directory = self.directory_edit.text().strip()
        if not directory:
            QMessageBox.warning(self, 'Validation Error', 'Please enter a target directory.')
            return False

        return True

    def save_profile(self):
        """Save the profile."""
        if not self.validate():
            return

        name = self.name_edit.text().strip()
        directory = self.directory_edit.text().strip()
        format_priority = self.get_format_priority()
        preserve_structure = self.structured_radio.isChecked()
        active = self.active_checkbox.isChecked()

        try:
            if self.is_new:
                # Create new profile
                ProfileManager.create_profile(
                    name=name,
                    target_directory=directory,
                    format_priority=format_priority,
                    preserve_structure=preserve_structure,
                    active=active
                )
            else:
                # Update existing profile
                ProfileManager.update_profile(
                    self.profile.id,
                    name=name,
                    target_directory=directory,
                    format_priority=format_priority,
                    preserve_structure=preserve_structure,
                    active=active
                )

            self.accept()

        except ValueError as e:
            QMessageBox.critical(self, 'Error', f'Failed to save profile: {str(e)}')
        except Exception as e:
            QMessageBox.critical(self, 'Error', f'Unexpected error: {str(e)}')


class SyncResultDialog(QDialog):
    """Dialog showing sync results."""

    def __init__(self, parent, profile_name: str, result):
        """
        Initialize the sync result dialog.

        Args:
            parent: Parent widget
            profile_name: Name of the synced profile
            result: SyncResult object
        """
        QDialog.__init__(self, parent)
        self.profile_name = profile_name
        self.result = result

        self.setWindowTitle('Sync Results')
        self.resize(500, 400)

        self.layout = QVBoxLayout(self)
        self.setLayout(self.layout)

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface."""
        # Summary
        summary_label = QLabel(f'<h3>Sync Results: {self.profile_name}</h3>')
        self.layout.addWidget(summary_label)

        stats_text = f"""
        <b>Summary:</b> {self.result.summary()}<br>
        <b>Created:</b> {len(self.result.created)} symlinks<br>
        <b>Updated:</b> {len(self.result.updated)} symlinks<br>
        <b>Removed:</b> {len(self.result.removed)} symlinks<br>
        <b>Skipped:</b> {len(self.result.skipped)} books<br>
        <b>Errors:</b> {len(self.result.errors)} errors
        """

        stats_label = QLabel(stats_text)
        self.layout.addWidget(stats_label)

        # Error details
        if self.result.errors:
            self.layout.addWidget(QLabel('<b>Errors:</b>'))

            error_text = QTextEdit()
            error_text.setReadOnly(True)
            error_text.setMaximumHeight(200)

            error_lines = []
            for book_id, error_msg in self.result.errors:
                if book_id:
                    error_lines.append(f'Book ID {book_id}: {error_msg}')
                else:
                    error_lines.append(error_msg)

            error_text.setText('\n'.join(error_lines))
            self.layout.addWidget(error_text)

        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_btn = QPushButton('Close')
        close_btn.clicked.connect(self.accept)
        close_btn.setDefault(True)
        button_layout.addWidget(close_btn)

        self.layout.addLayout(button_layout)


class SyncAllResultsDialog(QDialog):
    """Dialog showing results from syncing multiple profiles."""

    def __init__(self, parent, results: dict):
        """
        Initialize the sync all results dialog.

        Args:
            parent: Parent widget
            results: Dict mapping profile_name to SyncResult
        """
        QDialog.__init__(self, parent)
        self.results = results

        self.setWindowTitle('Sync All Results')
        self.resize(600, 500)

        self.layout = QVBoxLayout(self)
        self.setLayout(self.layout)

        self.setup_ui()

    def setup_ui(self):
        """Setup the user interface."""
        self.layout.addWidget(QLabel('<h3>Sync All Profiles - Results</h3>'))

        # Results text
        results_text = QTextEdit()
        results_text.setReadOnly(True)

        lines = []
        for profile_name, result in self.results.items():
            lines.append(f'\n=== {profile_name} ===')
            lines.append(result.summary())

            if result.errors:
                lines.append('\nErrors:')
                for book_id, error_msg in result.errors:
                    if book_id:
                        lines.append(f'  Book ID {book_id}: {error_msg}')
                    else:
                        lines.append(f'  {error_msg}')

        results_text.setText('\n'.join(lines))
        self.layout.addWidget(results_text)

        # Close button
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        close_btn = QPushButton('Close')
        close_btn.clicked.connect(self.accept)
        close_btn.setDefault(True)
        button_layout.addWidget(close_btn)

        self.layout.addLayout(button_layout)
