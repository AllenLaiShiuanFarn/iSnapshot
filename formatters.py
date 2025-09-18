"""
Advanced output formatters for iSnapshot with optimized AI compression.

This module provides sophisticated formatting for both human-readable and AI-optimized
outputs, with intelligent compression strategies that balance file size with readability.
"""
from datetime import datetime
from typing import Dict, List, Any

from config import OutputMappings


class HumanFormatter:
    """
    Human-readable formatter optimized for clarity and comprehensive information display.

    Provides detailed, well-structured output that maintains full context and readability
    while accurately reflecting all analyzed data.
    """

    def __init__(self):
        self.pattern_names = OutputMappings.PATTERN_NAMES

    def format_analysis_results(self, results: List[Dict]) -> Dict:
        """
        Format analysis results for human consumption with comprehensive metadata.

        Args:
            results: List of file analysis results

        Returns:
            Dictionary with formatted files and rich metadata
        """
        formatted_files = []

        for result in results:
            formatted_result = self._format_single_file(result)
            formatted_files.append(formatted_result)

        metadata = self._generate_comprehensive_metadata(results)

        return {
            'metadata': metadata,
            'files': formatted_files
        }

    def _format_single_file(self, result: Dict) -> Dict:
        """Format a single file's analysis results for human readability."""
        formatted_result = {
            'file_path': result.get('file_path', 'unknown'),
            'language': result.get('language', 'unknown')
        }

        # Handle errors gracefully
        if 'error' in result:
            formatted_result['error'] = result['error']
            return formatted_result

        # Format basic code elements
        for key, value in result.items():
            if key in ['file_path', 'language', 'error']:
                continue

            formatted_result.update(self._format_element(key, value))

        return formatted_result

    def _format_element(self, key: str, value: Any) -> Dict:
        """Format individual elements based on their type."""
        formatted = {}

        if key == 'design_patterns' and isinstance(value, dict):
            # Expand pattern names for clarity
            expanded_patterns = {}
            for pattern_key, pattern_count in value.items():
                pattern_name = self.pattern_names.get(pattern_key, pattern_key.title())
                expanded_patterns[pattern_name] = pattern_count
            formatted['design_patterns'] = expanded_patterns

        elif key == 'functionality' and isinstance(value, dict):
            # Format functionality for human readability
            formatted['functionality'] = {
                'categories': value.get('categories', []),
                'complexity_level': value.get('complexity', 'unknown'),
                'reusability_rating': value.get('reusability', 'unknown')
            }

        elif key == 'dependency_analysis' and isinstance(value, dict):
            # Format dependency analysis
            formatted['dependency_analysis'] = {
                'total_imports': len(value.get('imports', [])),
                'system_frameworks': value.get('frameworks', []),
                'third_party_libraries': value.get('third_party', []),
                'internal_modules': value.get('internal', [])
            }

        elif key == 'detailed_elements' and isinstance(value, dict):
            # Format detailed elements with line numbers
            formatted['code_elements_with_line_numbers'] = value

        else:
            # Use clear field names from mapping
            clear_name = OutputMappings.HUMAN_KEYS.get(key, key.replace('_', ' ').title())
            formatted[clear_name] = value

        return formatted

    def _generate_comprehensive_metadata(self, results: List[Dict]) -> Dict:
        """Generate comprehensive metadata with statistics and summary."""
        total_files = len(results)
        error_count = sum(1 for r in results if 'error' in r)
        success_count = total_files - error_count

        # Language statistics
        lang_stats = {}
        for result in results:
            if 'language' in result and 'error' not in result:
                lang = result['language']
                lang_stats[lang] = lang_stats.get(lang, 0) + 1

        # Code elements summary
        total_elements = {}
        for result in results:
            if 'detailed_elements' in result:
                for element_type, elements in result['detailed_elements'].items():
                    total_elements[element_type] = total_elements.get(element_type, 0) + len(elements)

        # Generate human-readable summary
        summary_parts = []
        if lang_stats:
            summary_parts.append(f"Analyzed {total_files} files across {len(lang_stats)} languages")
        if total_elements:
            top_elements = sorted(total_elements.items(), key=lambda x: x[1], reverse=True)[:3]
            summary_parts.append(f"Found {sum(total_elements.values())} code elements")
            summary_parts.append(f"Top elements: {', '.join([f'{count} {elem}' for elem, count in top_elements])}")

        return {
            'timestamp': datetime.now().isoformat(),
            'file_count': total_files,
            'total_files_analyzed': total_files,
            'successfully_parsed': success_count,
            'errors_encountered': error_count,
            'success_rate_percentage': round((success_count / total_files * 100), 2) if total_files > 0 else 0,
            'languages_detected': lang_stats,
            'analysis_scope': 'iOS Focused',
            'code_elements_summary': total_elements,
            'summary': ' | '.join(summary_parts) if summary_parts else 'No analysis summary available'
        }


class AIFormatter:
    """
    AI-optimized formatter with intelligent compression and semantic preservation.

    Provides ultra-compressed output optimized for AI consumption while maintaining
    semantic meaning through strategic abbreviation and intelligent data reduction.
    """

    def __init__(self):
        self.ai_keys = OutputMappings.AI_KEYS
        self.pattern_names = OutputMappings.PATTERN_NAMES

    def format_analysis_results(self, results: List[Dict]) -> Dict:
        """
        Format analysis results for AI consumption with maximum compression efficiency.

        Args:
            results: List of file analysis results

        Returns:
            Ultra-compressed dictionary optimized for AI processing
        """
        compressed_files = []

        for result in results:
            compressed_result = self._compress_single_file(result)
            if compressed_result:  # Only include non-empty results
                compressed_files.append(compressed_result)

        metadata = self._generate_compact_metadata(results)

        return {
            'meta': metadata,  # Ultra-short metadata key
            'files': compressed_files,
            'schema': self._generate_schema_mapping()  # Include mapping for AI understanding
        }

    def _compress_single_file(self, result: Dict) -> Dict:
        """Compress a single file's analysis with intelligent data reduction."""
        compressed = {}

        for key, value in result.items():
            if not value:  # Skip empty values for space efficiency
                continue

            ai_key = self.ai_keys.get(key, key[:3])  # Fallback to first 3 letters

            compressed_value = self._compress_value(key, value)
            if compressed_value is not None:
                compressed[ai_key] = compressed_value

        return compressed

    def _calculate_element_importance(self, element: Dict, element_type: str) -> float:
        """Calculate importance score for intelligent element selection."""
        score = 0.0

        # Base importance by type
        type_importance = {
            'classes': 10, 'structs': 8, 'protocols': 7, 'enums': 6,
            'methods': 5, 'functions': 5, 'properties': 3, 'variables': 2,
            'extensions': 4, 'typealias': 1
        }
        score += type_importance.get(element_type, 1)

        # Line number factor (earlier definitions often more important)
        line_num = element.get('line', 999)
        if line_num <= 50:
            score += 3  # Top of file bonus
        elif line_num <= 200:
            score += 1

        # Name-based importance
        name = element.get('name', '').lower()
        if any(keyword in name for keyword in ['init', 'setup', 'configure', 'main']):
            score += 2
        if name.startswith('_') or name.startswith('private'):
            score -= 1

        # Type-specific bonuses
        if element_type == 'methods':
            if any(keyword in name for keyword in ['viewdidload', 'loadview', 'deinit']):
                score += 3  # iOS lifecycle methods
        elif element_type == 'classes':
            if 'controller' in name or 'view' in name:
                score += 2  # UI components

        return score

    def _compress_value(self, key: str, value: Any) -> Any:
        """Apply intelligent compression with semantic preservation."""
        if key == 'design_patterns' and isinstance(value, dict):
            # Smart pattern compression with importance weighting
            important_patterns = {'delegate': 5, 'singleton': 4, 'swiftui': 3}
            filtered = {}
            for k, v in value.items():
                if v > 0:
                    # Use importance weighting to decide abbreviation level
                    importance = important_patterns.get(k, 1)
                    abbrev_len = max(2, min(4, importance))
                    filtered[k[:abbrev_len]] = v
            return filtered if filtered else None

        elif key == 'functionality' and isinstance(value, dict):
            # Context-aware functionality compression
            func_compressed = {}
            categories = value.get('categories', [])

            if categories:
                # Prioritize most important categories
                priority_map = {'ui': 'u', 'networking': 'net', 'storage': 'sto', 'utility': 'ut'}
                compressed_cats = []
                for cat in categories[:4]:  # Max 4 categories
                    compressed_cats.append(priority_map.get(cat, cat[:3]))
                func_compressed['cat'] = compressed_cats

            complexity = value.get('complexity', 'simple')
            if complexity != 'simple':
                func_compressed['cmplx'] = complexity[0]  # s/m/c

            reusability = value.get('reusability', 'medium')
            if reusability != 'medium':
                func_compressed['reuse'] = reusability[0]  # l/m/h

            return func_compressed if func_compressed else None

        elif key == 'dependency_analysis' and isinstance(value, dict):
            # Smart dependency compression with categorization
            deps_compressed = {}

            # Prioritize iOS frameworks and popular libraries
            frameworks = value.get('frameworks', [])
            if frameworks:
                core_frameworks = ['Foundation', 'UIKit', 'SwiftUI', 'Combine', 'CoreData']
                prioritized = [fw for fw in frameworks if fw in core_frameworks]
                others = [fw for fw in frameworks if fw not in core_frameworks]
                final_list = (prioritized + others)[:6]  # Top 6 frameworks
                deps_compressed['fw'] = final_list

            third_party = value.get('third_party', [])
            if third_party:
                # Keep popular libraries and abbreviate others
                popular_libs = ['Alamofire', 'SnapKit', 'RxSwift', 'Realm']
                final_3rd = []
                for lib in third_party[:4]:  # Max 4 third-party
                    if lib in popular_libs:
                        final_3rd.append(lib)
                    else:
                        final_3rd.append(lib[:8])  # Abbreviate unknown libs
                deps_compressed['3rd'] = final_3rd

            internal_count = len(value.get('internal', []))
            if internal_count > 0:
                deps_compressed['int'] = internal_count

            return deps_compressed if deps_compressed else None

        elif key == 'detailed_elements' and isinstance(value, dict):
            # Intelligent element selection with importance scoring
            compressed_elements = {}

            for element_type, elements in value.items():
                if not elements:
                    continue

                # Calculate importance scores for all elements
                scored_elements = []
                for elem in elements:
                    score = self._calculate_element_importance(elem, element_type)
                    scored_elements.append((score, elem))

                # Sort by importance and select top elements
                scored_elements.sort(key=lambda x: x[0], reverse=True)

                # Adaptive selection based on type importance
                max_elements = {
                    'classes': 12, 'methods': 10, 'structs': 8, 'protocols': 6,
                    'properties': 8, 'variables': 6, 'enums': 4, 'extensions': 4,
                    'functions': 8, 'typealias': 3
                }
                limit = max_elements.get(element_type, 5)

                selected_elements = scored_elements[:limit]
                compressed_list = []

                for score, elem in selected_elements:
                    elem_data = {'n': elem.get('name', '')[:25]}  # Smart name truncation

                    if elem.get('line'):
                        elem_data['ln'] = elem['line']

                    # Intelligent type compression
                    elem_type = elem.get('type', elem.get('aliased_type', ''))
                    if elem_type and elem_type not in ['Unknown', element_type.title()]:
                        # Smart type abbreviation
                        if len(elem_type) > 20:
                            # Extract meaningful parts for long types
                            elem_data['t'] = self._compress_type_name(elem_type)
                        else:
                            elem_data['t'] = elem_type

                    # Include importance score for debugging (optional)
                    if score >= 8:  # High importance items
                        elem_data['imp'] = 'h'

                    compressed_list.append(elem_data)

                if compressed_list:
                    compressed_elements[element_type[:3]] = compressed_list

            return compressed_elements if compressed_elements else None

        elif isinstance(value, list):
            # Smart list compression with content analysis
            if all(isinstance(item, str) for item in value):
                # Prioritize meaningful items
                meaningful_items = []
                for item in value:
                    if len(item) > 2 and not item.startswith('_'):  # Skip trivial items
                        meaningful_items.append(item[:25])  # Preserve more characters for important items
                return meaningful_items[:12] if meaningful_items else value[:8]
            return value[:12] if len(value) > 12 else value

        elif isinstance(value, str):
            # Context-aware string truncation
            if len(value) > 60:
                # Try to preserve meaningful parts
                if '.' in value:  # Could be import path
                    return value[:60]
                elif ' ' in value:  # Could be sentence
                    words = value.split()
                    truncated = []
                    char_count = 0
                    for word in words:
                        if char_count + len(word) > 50:
                            break
                        truncated.append(word)
                        char_count += len(word) + 1
                    return ' '.join(truncated) if truncated else value[:50]
                else:
                    return value[:50]
            return value

        else:
            return value

    def _compress_type_name(self, type_name: str) -> str:
        """Intelligently compress long type names while preserving meaning."""
        # Remove common prefixes/suffixes
        type_name = type_name.replace('Optional<', '').replace('>', '').replace('!', '')

        # Extract meaningful parts
        if '<' in type_name and '>' in type_name:
            # Generic type
            base = type_name.split('<')[0]
            return base[:12] + "<...>"
        elif '.' in type_name:
            # Module.Type format
            parts = type_name.split('.')
            if len(parts) > 1:
                return parts[-1][:15]  # Use the type name part

        return type_name[:15]

    def _generate_compact_metadata(self, results: List[Dict]) -> Dict:
        """Generate ultra-compact metadata for AI processing."""
        total_files = len(results)
        success_count = sum(1 for r in results if 'error' not in r)

        return {
            'ts': datetime.now().isoformat()[:19],  # Timestamp without microseconds
            'total': total_files,
            'ok': success_count,
            'rate': round((success_count / total_files * 100), 1) if total_files > 0 else 0
        }

    def _generate_schema_mapping(self) -> Dict:
        """Generate schema mapping for AI to understand abbreviations."""
        return {
            'keys': {
                # File-level mappings
                'file': 'file_path',
                'lang': 'language',
                'err': 'error',

                # Element type mappings
                'cls': 'classes',
                'str': 'structs',
                'enm': 'enums',
                'prt': 'protocols',
                'ext': 'extensions',
                'prop': 'properties',
                'var': 'variables',
                'alias': 'typealias',
                'meth': 'methods',
                'deps': 'dependencies',

                # Analysis mappings
                'func': 'functionality',
                'elems': 'detailed_elements'
            },

            'functionality': {
                'cat': 'categories',
                'cmplx': 'complexity',
                'reuse': 'reusability'
            },

            'dependencies': {
                'fw': 'frameworks',
                '3rd': 'third_party',
                'int': 'internal_count'
            },

            'elements': {
                'n': 'name',
                'ln': 'line_number',
                't': 'type'
            }
        }


class OutputManager:
    """
    Manages output formatting and file writing with performance optimization.

    Provides unified interface for generating both human and AI formats
    with intelligent compression and efficient file I/O.
    """

    def __init__(self):
        self.human_formatter = HumanFormatter()
        self.ai_formatter = AIFormatter()

    def generate_outputs(self, results: List[Dict], include_human: bool = True) -> tuple:
        """
        Generate formatted outputs based on requirements.

        Args:
            results: Analysis results
            include_human: Whether to generate human-readable format

        Returns:
            Tuple of (human_data, ai_data) where unused formats are None
        """
        human_data = None
        ai_data = None

        if include_human:
            human_data = self.human_formatter.format_analysis_results(results)

        # AI format is almost always needed
        ai_data = self.ai_formatter.format_analysis_results(results)

        return human_data, ai_data

    def calculate_compression_stats(self, human_data: Dict, ai_data: Dict) -> Dict:
        """Calculate compression statistics for reporting."""
        if not human_data or not ai_data:
            return {}

        import json

        human_size = len(json.dumps(human_data, separators=(',', ':')))
        ai_size = len(json.dumps(ai_data, separators=(',', ':')))

        compression_ratio = (1 - ai_size / human_size) * 100 if human_size > 0 else 0

        return {
            'human_size': human_size,
            'ai_size': ai_size,
            'compression_ratio': compression_ratio,
            'space_saved': human_size - ai_size
        }