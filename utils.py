"""
Utility functions for iSnapshot with optimized file operations and project traversal.

This module provides high-performance utility functions for file handling,
project scanning, and I/O operations optimized for large codebases.
"""
import os
import json
import fnmatch
from pathlib import Path, PurePath
from typing import List, Iterator, Optional

from config import LanguageConfig, performance_config


class ProjectScanner:
    """
    High-performance project scanner with intelligent filtering and traversal.

    Optimized for iOS projects with built-in exclusion patterns and
    symlink protection for safe directory traversal.
    """

    DEFAULT_EXCLUDES = [
        'Pods', 'Carthage', '.build', 'SourcePackages', 'build',
        'target', 'node_modules', 'DerivedData', '*.xcworkspace', '*.xcodeproj'
    ]

    def __init__(self, exclude_patterns: List[str] = None, include_patterns: List[str] = None):
        self.exclude_patterns = exclude_patterns or self.DEFAULT_EXCLUDES
        self.include_patterns = include_patterns or []
        self.supported_extensions = LanguageConfig.get_supported_extensions()

    def scan_project(self, directory: str) -> Iterator[str]:
        """
        Scan project directory for supported iOS files with intelligent filtering.

        Args:
            directory: Root directory to scan

        Yields:
            File paths that match inclusion criteria
        """
        exclude_set = set(self.exclude_patterns)
        visited_dirs = set()

        try:
            for root, dirs, files in os.walk(directory, topdown=True, followlinks=False):
                # Symlink cycle protection
                real_root = os.path.realpath(root)
                if real_root in visited_dirs:
                    dirs.clear()
                    continue
                visited_dirs.add(real_root)

                # Directory pruning for performance
                dirs[:] = [d for d in dirs if d not in exclude_set and not d.startswith('.')]

                # Process files efficiently
                for file in files:
                    if Path(file).suffix.lower() in self.supported_extensions:
                        file_path = os.path.join(root, file)
                        rel_path = os.path.relpath(file_path, directory)

                        if self._should_include_file(rel_path):
                            yield file_path

        except (OSError, PermissionError) as e:
            print(f"Warning: Cannot access {directory}: {e}")

    def _should_include_file(self, rel_path: str) -> bool:
        """Determine if file should be included based on patterns."""
        path_posix = PurePath(rel_path).as_posix()

        # Include patterns (if specified, must match at least one)
        if self.include_patterns and not self._matches_patterns(path_posix, self.include_patterns):
            return False

        # Exclude patterns (must not match any)
        return not self._matches_patterns(path_posix, self.exclude_patterns)

    def _matches_patterns(self, path: str, patterns: List[str]) -> bool:
        """Enhanced pattern matching with glob and regex support."""
        for pattern in patterns:
            # Try glob pattern first
            if any(char in pattern for char in ['*', '?', '[', ']']):
                if fnmatch.fnmatch(path, pattern):
                    return True
            # Fallback to substring matching
            elif pattern in path:
                return True
            # Support regex patterns (start with ^)
            elif pattern.startswith('^'):
                try:
                    import re
                    if re.search(pattern, path):
                        return True
                except re.error:
                    pass  # Invalid regex, skip

        return False


class FileWriter:
    """
    Optimized file writer with intelligent naming and error handling.

    Provides efficient JSON serialization with compression-aware formatting
    and robust error handling for production environments.
    """

    @staticmethod
    def write_json_file(data: dict, filename: str, compress: bool = False) -> int:
        """
        Write JSON data to file with optional compression.

        Args:
            data: Dictionary to serialize
            filename: Output filename
            compress: Whether to use compressed format

        Returns:
            File size in bytes
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                if compress:
                    json.dump(data, f, separators=(',', ':'), ensure_ascii=False)
                else:
                    json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)

            return os.path.getsize(filename)

        except (OSError, PermissionError) as e:
            raise IOError(f"Failed to write {filename}: {e}")

    @staticmethod
    def generate_output_filenames(folder_name: str) -> tuple:
        """
        Generate standardized output filenames.

        Args:
            folder_name: Project folder name

        Returns:
            Tuple of (human_filename, ai_filename)
        """
        human_filename = f'snapshot_{folder_name}_for_human.json'
        ai_filename = f'snapshot_{folder_name}_for_ai.json'
        return human_filename, ai_filename

    @classmethod
    def write_analysis_outputs(cls, human_data: Optional[dict], ai_data: dict,
                             folder_name: str, include_human: bool = True) -> dict:
        """
        Write analysis outputs with intelligent file management.

        Args:
            human_data: Human-readable data (optional)
            ai_data: AI-optimized data
            folder_name: Project folder name
            include_human: Whether to write human format

        Returns:
            Dictionary with file information and statistics
        """
        human_filename, ai_filename = cls.generate_output_filenames(folder_name)
        human_size = 0
        ai_size = 0

        # Write human-readable version if requested
        if include_human and human_data:
            human_size = cls.write_json_file(human_data, human_filename, compress=False)

        # Always write AI version
        if ai_data:
            ai_size = cls.write_json_file(ai_data, ai_filename, compress=True)

        # Calculate compression statistics
        compression_ratio = 0
        if human_size > 0 and ai_size > 0:
            compression_ratio = (1 - ai_size / human_size) * 100

        return {
            'human_file': human_filename if include_human and human_data else None,
            'ai_file': ai_filename if ai_data else None,
            'human_size': human_size,
            'ai_size': ai_size,
            'compression_ratio': compression_ratio
        }


class ProgressReporter:
    """
    Performance-optimized progress reporting with optional tqdm integration.

    Provides intelligent progress tracking that adapts to available libraries
    and system capabilities for optimal user experience.
    """

    def __init__(self, use_progress: bool = True):
        self.use_progress = use_progress
        self.has_tqdm = self._check_tqdm_availability()

    def _check_tqdm_availability(self) -> bool:
        """Check if tqdm is available for progress bars."""
        try:
            import tqdm
            return True
        except ImportError:
            return False

    def create_progress_iterator(self, iterable, total: int, description: str = "Processing"):
        """
        Create progress iterator with fallback for environments without tqdm.

        Args:
            iterable: Iterable to wrap
            total: Total number of items
            description: Progress description

        Returns:
            Iterator with optional progress display
        """
        if self.use_progress and self.has_tqdm:
            from tqdm import tqdm
            return tqdm(iterable, total=total, desc=description, unit="files")
        else:
            return self._create_simple_progress_iterator(iterable, total, description)

    def _create_simple_progress_iterator(self, iterable, total: int, description: str):
        """Simple progress reporting without tqdm."""
        processed = 0
        for item in iterable:
            yield item
            processed += 1
            if processed % 50 == 0:  # Report every 50 items
                percentage = (processed / total * 100) if total > 0 else 0
                print(f"⚡ {description}: {processed}/{total} ({percentage:.1f}%)")


class PathUtils:
    """
    Path manipulation utilities optimized for cross-platform compatibility.

    Provides robust path handling for iOS project structures with
    intelligent folder name extraction and validation.
    """

    @staticmethod
    def extract_folder_name(project_path: str) -> str:
        """
        Extract folder name from project path with normalization.

        Args:
            project_path: Project directory path

        Returns:
            Normalized folder name suitable for filenames
        """
        normalized_path = os.path.normpath(os.path.abspath(project_path))
        folder_name = os.path.basename(normalized_path)

        # Sanitize folder name for filename compatibility
        folder_name = folder_name.replace(' ', '_')
        folder_name = ''.join(c for c in folder_name if c.isalnum() or c in ['_', '-'])

        return folder_name or 'unknown_project'

    @staticmethod
    def validate_project_directory(directory: str) -> bool:
        """
        Validate that directory exists and is accessible.

        Args:
            directory: Directory path to validate

        Returns:
            True if directory is valid and accessible
        """
        try:
            return os.path.isdir(directory) and os.access(directory, os.R_OK)
        except (OSError, PermissionError):
            return False

    @staticmethod
    def get_relative_path(file_path: str, base_path: str) -> str:
        """
        Get relative path from base directory with error handling.

        Args:
            file_path: Full file path
            base_path: Base directory path

        Returns:
            Relative path or original path if calculation fails
        """
        try:
            return os.path.relpath(file_path, base_path)
        except (OSError, ValueError):
            return file_path  # Return original path if relative calculation fails