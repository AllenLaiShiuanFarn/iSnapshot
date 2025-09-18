"""
Configuration module for iSnapshot iOS Project Analyzer.

This module contains all language patterns, mappings, and performance configurations
optimized for maximum parsing efficiency with shared memory support.
"""
import re
from typing import Dict, Set, Optional
from multiprocessing import cpu_count
from functools import lru_cache


class PerformanceConfig:
    """Performance tuning configuration for optimal analysis speed."""

    MAX_FILE_SIZE_MB: int = 5
    MAX_WORKERS: int = min(cpu_count(), 8)
    CHUNK_SIZE: int = 50
    BUFFER_SIZE: int = 8192

    @classmethod
    def update(cls, max_file_size: int = None, max_workers: int = None) -> None:
        """Update configuration parameters."""
        if max_file_size is not None:
            cls.MAX_FILE_SIZE_MB = max_file_size
        if max_workers is not None:
            cls.MAX_WORKERS = min(max_workers, cpu_count())


class LanguagePatterns:
    """Optimized regex patterns with lazy loading and priority-based compilation."""

    # Pattern definitions with priority scores (higher = more frequently used)
    SWIFT_PATTERN_DEFINITIONS = {
        'methods': (r'(?:public\s+|private\s+|internal\s+|override\s+)*func\s+(\w+)', 10, re.MULTILINE),
        'classes': (r'(?:final\s+)?(?:public\s+|private\s+|internal\s+)?class\s+(\w+)', 9, re.MULTILINE),
        'properties': (r'\s*(?:@\w+\s+)*(?:public\s+|private\s+|internal\s+)?(?:weak\s+|unowned\s+)?(?:var|let)\s+(\w+)', 8, re.MULTILINE),
        'structs': (r'(?:public\s+|private\s+|internal\s+)?struct\s+(\w+)', 7, re.MULTILINE),
        'variables': (r'(?:var|let)\s+(\w+)\s*:\s*(\w+(?:<[^>]*>)?)', 6, re.MULTILINE),
        'dependencies': (r'import\s+([\w.]+)', 5, re.MULTILINE),
        'enums': (r'(?:public\s+|private\s+|internal\s+)?enum\s+(\w+)', 4, re.MULTILINE),
        'protocols': (r'(?:public\s+|private\s+|internal\s+)?protocol\s+(\w+)', 3, re.MULTILINE),
        'extensions': (r'extension\s+(\w+)', 3, re.MULTILINE),
        'typealias': (r'(?:public\s+|private\s+|internal\s+)?typealias\s+(\w+)\s*=\s*(.+)', 2, re.MULTILINE),
        'method_signatures': (r'(?:public\s+|private\s+|internal\s+|override\s+)*func\s+([^{]+)', 2, re.MULTILINE),
        'documentation': (r'///\s*(.+)', 1, re.MULTILINE)
    }

    SWIFT_ADVANCED_DEFINITIONS = {
        'delegate': (r'weak\s+var\s+\w*[Dd]elegate', 5, re.MULTILINE),
        'swiftui': (r'@(?:State|StateObject|ObservedObject|Published|Binding|Environment)', 4, re.MULTILINE),
        'singleton': (r'static\s+(?:let|var)\s+(?:shared|instance)', 3, re.MULTILINE),
        'closures': (r'\{[^}]*->', 3, re.MULTILINE),
        'combine': (r'@Published|CurrentValueSubject|PassthroughSubject', 2, re.MULTILINE)
    }

    OBJC_PATTERN_DEFINITIONS = {
        'methods': (r'[-+]\s*\([^)]*\)\s*(\w+)', 10, re.MULTILINE),
        'classes': (r'@interface\s+(\w+)', 9, re.MULTILINE),
        'properties': (r'@property\s+(?:\([^)]*\)\s+)?(?:\w+\s+\*?\s*)?(\w+)', 8, re.MULTILINE),
        'dependencies': (r'#import\s+[<"]([^>"]+)[>"]', 5, re.MULTILINE),
        'protocols': (r'@protocol\s+(\w+)', 4, re.MULTILINE),
        'categories': (r'@interface\s+(\w+)\s*\([^)]*\)', 3, re.MULTILINE),
        'variables': (r'(\w+)\s+\*?\s*(\w+)\s*;', 3, re.MULTILINE),
        'typealias': (r'typedef\s+(.+?)\s+(\w+)\s*;', 2, re.MULTILINE),
        'method_signatures': (r'([-+]\s*\([^)]*\)[^;{]+)', 2, re.MULTILINE),
        'documentation': (r'/\*\*\s*([^*]*(?:\*(?!/)[^*]*)*)\*/', 1, re.MULTILINE)
    }

    OBJC_ADVANCED_DEFINITIONS = {
        'delegate': (r'@property\s+.*\bdelegate\b', 5, re.MULTILINE),
        'singleton': (r'\+\s*\([^)]*\)\s*(?:shared|instance)', 3, re.MULTILINE),
        'blocks': (r'\^[^;]*\([^)]*\)', 2, re.MULTILINE)
    }

    # Compiled pattern caches
    _compiled_patterns_cache: Dict[str, Dict[str, re.Pattern]] = {}
    _pattern_priorities_cache: Dict[str, Dict[str, int]] = {}

    @classmethod
    @lru_cache(maxsize=128)
    def _compile_pattern_set(cls, language: str, pattern_type: str = 'basic') -> Dict[str, re.Pattern]:
        """Compile and cache pattern sets with priority ordering."""
        cache_key = f"{language}_{pattern_type}"

        if cache_key in cls._compiled_patterns_cache:
            return cls._compiled_patterns_cache[cache_key]

        # Select pattern definitions
        if language == 'swift':
            definitions = cls.SWIFT_ADVANCED_DEFINITIONS if pattern_type == 'advanced' else cls.SWIFT_PATTERN_DEFINITIONS
        elif language == 'objc':
            definitions = cls.OBJC_ADVANCED_DEFINITIONS if pattern_type == 'advanced' else cls.OBJC_PATTERN_DEFINITIONS
        else:
            return {}

        # Sort by priority (highest first) and compile
        sorted_patterns = sorted(definitions.items(), key=lambda x: x[1][1], reverse=True)
        compiled = {}
        priorities = {}

        for pattern_name, (pattern_str, priority, flags) in sorted_patterns:
            try:
                compiled[pattern_name] = re.compile(pattern_str, flags)
                priorities[pattern_name] = priority
            except re.error:
                # Skip invalid patterns
                continue

        cls._compiled_patterns_cache[cache_key] = compiled
        cls._pattern_priorities_cache[cache_key] = priorities

        return compiled

    @classmethod
    def get_patterns(cls, language: str) -> Dict[str, re.Pattern]:
        """Get compiled basic patterns for specified language, ordered by priority."""
        return cls._compile_pattern_set(language, 'basic')

    @classmethod
    def get_advanced_patterns(cls, language: str) -> Dict[str, re.Pattern]:
        """Get compiled advanced patterns for specified language, ordered by priority."""
        return cls._compile_pattern_set(language, 'advanced')

    @classmethod
    def get_pattern_priorities(cls, language: str, pattern_type: str = 'basic') -> Dict[str, int]:
        """Get pattern priority scores for optimization."""
        cache_key = f"{language}_{pattern_type}"
        cls._compile_pattern_set(language, pattern_type)  # Ensure cache is populated
        return cls._pattern_priorities_cache.get(cache_key, {})


class OutputMappings:
    """Optimized key mappings for AI and human outputs."""

    # Human-readable keys for maximum clarity
    HUMAN_KEYS = {
        'file_path': 'file_path',
        'language': 'language',
        'error': 'error',
        'classes': 'classes',
        'structs': 'structs',
        'enums': 'enums',
        'protocols': 'protocols',
        'extensions': 'extensions',
        'properties': 'properties',
        'variables': 'variables',
        'typealias': 'typealias',
        'methods': 'methods',
        'dependencies': 'dependencies',
        'functionality': 'functionality',
        'detailed_elements': 'detailed_elements'
    }

    # Ultra-compressed keys for AI processing (balance of brevity and readability)
    AI_KEYS = {
        'file_path': 'file',
        'language': 'lang',
        'error': 'err',
        'classes': 'cls',
        'structs': 'str',
        'enums': 'enm',
        'protocols': 'prt',
        'extensions': 'ext',
        'properties': 'prop',
        'variables': 'var',
        'typealias': 'alias',
        'methods': 'meth',
        'dependencies': 'deps',
        'functionality': 'func',
        'detailed_elements': 'elems'
    }

    # Pattern name mappings for clarity
    PATTERN_NAMES = {
        'singleton': 'Singleton Pattern',
        'delegate': 'Delegate Pattern',
        'closures': 'Closures/Lambdas',
        'swiftui': 'SwiftUI Components',
        'combine': 'Combine Framework',
        'blocks': 'Objective-C Blocks',
        'annotations': 'Annotations',
        'generics': 'Generic Types'
    }


class LanguageConfig:
    """Language configuration with extensions and priorities."""

    SWIFT_CONFIG = {
        'extensions': {'.swift'},
        'priority': 1
    }

    OBJC_CONFIG = {
        'extensions': {'.m', '.mm', '.h'},
        'priority': 2
    }

    LANGUAGE_MAP = {
        'swift': SWIFT_CONFIG,
        'objc': OBJC_CONFIG
    }

    @classmethod
    def get_supported_extensions(cls) -> Set[str]:
        """Get all supported file extensions."""
        extensions = set()
        for config in cls.LANGUAGE_MAP.values():
            extensions.update(config['extensions'])
        return extensions

    @classmethod
    def detect_language(cls, file_path: str) -> str:
        """Detect language by file extension with iOS priority."""
        from pathlib import Path
        ext = Path(file_path).suffix.lower()

        # Sort by priority for performance
        sorted_langs = sorted(cls.LANGUAGE_MAP.items(), key=lambda x: x[1]['priority'])

        for lang, config in sorted_langs:
            if ext in config['extensions']:
                return lang
        return None


# Global performance configuration instance
performance_config = PerformanceConfig()