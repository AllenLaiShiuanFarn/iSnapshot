"""
Core analysis engine for iSnapshot iOS Project Analyzer.

This module provides high-performance code analysis with optimized parsing,
pattern matching, and element extraction for iOS development.
"""
import os
import re
import psutil
from pathlib import Path
from typing import Dict, List, Set, Iterator, Optional, Tuple
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor, as_completed

from config import LanguageConfig, LanguagePatterns, performance_config


class CodeAnalyzer:
    """
    High-performance iOS code analyzer with optimized parsing algorithms.

    This class provides comprehensive code analysis including:
    - Element detection (classes, structs, functions, etc.)
    - Line number tracking
    - Design pattern recognition
    - Dependency analysis
    - Functionality categorization
    """

    def __init__(self):
        self.supported_extensions = LanguageConfig.get_supported_extensions()
        self._ios_frameworks = {
            'Foundation', 'UIKit', 'SwiftUI', 'Combine', 'CoreData',
            'MapKit', 'AVFoundation', 'CoreLocation', 'Network'
        }
        self._third_party_libs = {
            'Alamofire', 'SnapKit', 'RxSwift', 'Realm', 'AFNetworking', 'SDWebImage'
        }

    @contextmanager
    def _safe_file_reader(self, file_path: str):
        """Memory-efficient file reader with safety checks."""
        try:
            file_size = os.path.getsize(file_path)
            if file_size > performance_config.MAX_FILE_SIZE_MB * 1024 * 1024:
                yield None, f'FileTooLarge({file_size//1024//1024}MB)'
                return

            with open(file_path, 'r', encoding='utf-8', errors='replace',
                     buffering=performance_config.BUFFER_SIZE) as f:
                yield f, None
        except (OSError, PermissionError, UnicodeDecodeError) as e:
            yield None, f'{type(e).__name__}'

    def _extract_function_arguments(self, signature: str, language: str) -> List[Dict]:
        """Parse function signature into structured arguments with type information."""
        arguments = []

        if language == 'swift':
            if '(' in signature and ')' in signature:
                start_paren = signature.find('(')
                end_paren = signature.rfind(')')
                params_str = signature[start_paren + 1:end_paren].strip()

                if params_str:
                    # Optimized parameter parsing with single pass
                    params = self._split_parameters(params_str)
                    for param in params:
                        arg_info = self._parse_swift_parameter(param)
                        if arg_info:
                            arguments.append(arg_info)

        elif language == 'objc':
            # Optimized Objective-C parameter parsing
            if ':' in signature:
                parts = signature.split(':')
                for i, part in enumerate(parts[1:], 1):
                    arg_info = self._parse_objc_parameter(part, i-1)
                    if arg_info:
                        arguments.append(arg_info)

        return arguments

    def _split_parameters(self, params_str: str) -> List[str]:
        """Efficiently split parameters respecting nested structures."""
        params = []
        current_param = ""
        depth = 0

        for char in params_str + ',':
            if char in '(<':
                depth += 1
            elif char in ')>':
                depth -= 1
            elif char == ',' and depth == 0:
                if current_param.strip():
                    params.append(current_param.strip())
                current_param = ""
                continue
            current_param += char

        return params

    def _parse_swift_parameter(self, param: str) -> Optional[Dict]:
        """Parse individual Swift parameter with type and default value detection."""
        if ':' not in param:
            return None

        name_part, type_part = param.split(':', 1)
        name_part = name_part.strip()
        type_part = type_part.strip()

        # Extract default value
        default_value = None
        if '=' in type_part:
            type_part, default_value = type_part.split('=', 1)
            type_part = type_part.strip()
            default_value = default_value.strip()

        # Handle external/internal names
        if ' ' in name_part:
            external_name, internal_name = name_part.split(' ', 1)
        else:
            external_name = internal_name = name_part

        return {
            'name': internal_name,
            'external_name': external_name if external_name != internal_name else None,
            'type': type_part,
            'default_value': default_value,
            'is_escaping': '@escaping' in type_part
        }

    def _parse_objc_parameter(self, part: str, position: int) -> Optional[Dict]:
        """Parse Objective-C method parameter."""
        part = part.strip()
        if ')' in part and '(' in part:
            type_start = part.find('(')
            type_end = part.find(')')
            param_type = part[type_start:type_end+1]
            param_name = part[type_end+1:].split()[0] if type_end+1 < len(part) else f"param{position}"

            return {
                'name': param_name,
                'type': param_type,
                'position': position
            }
        return None

    def _analyze_function_properties(self, signature: str, content: str, language: str) -> Dict:
        """Analyze function properties including async, view, access modifiers."""
        properties = {
            'is_async': False,
            'is_view': False,
            'is_static': False,
            'is_private': False,
            'return_type': None
        }

        if language == 'swift':
            # Optimized pattern matching for function properties
            properties['is_async'] = any(keyword in signature for keyword in ['async', '@escaping'])
            properties['is_view'] = any(keyword in signature for keyword in [
                'View', 'UIViewController', 'UIView', 'SwiftUI', '-> some View', ': View'
            ])
            properties['is_static'] = 'static ' in signature
            properties['is_private'] = any(modifier in signature for modifier in ['private ', 'fileprivate '])

            # Extract return type efficiently
            if '->' in signature:
                return_part = signature.split('->')[-1].strip()
                if '{' in return_part:
                    return_part = return_part.split('{')[0].strip()
                properties['return_type'] = return_part

        elif language == 'objc':
            properties['is_view'] = any(keyword in signature for keyword in [
                'UIView', 'UIViewController', 'NSView', 'NSViewController'
            ])
            properties['is_static'] = signature.strip().startswith('+')

            # Extract return type for Objective-C
            if ')' in signature and '(' in signature:
                start = signature.find('(')
                end = signature.find(')')
                properties['return_type'] = signature[start:end+1]

        return properties

    def _analyze_function_calls(self, content: str, language: str) -> List[str]:
        """Extract function calls with optimized pattern matching."""
        calls = set()  # Use set for deduplication

        if language == 'swift':
            # Compiled patterns for better performance
            call_patterns = [
                re.compile(r'(\w+)\s*\('),  # Simple function calls
                re.compile(r'\.(\w+)\s*\('),  # Method calls
            ]

            for pattern in call_patterns:
                matches = pattern.findall(content)
                calls.update(match for match in matches if match.isalpha())

        elif language == 'objc':
            # Objective-C message sends
            objc_pattern = re.compile(r'\[\s*\w+\s+(\w+)')
            calls.update(objc_pattern.findall(content))

        # Filter out keywords
        excluded_keywords = {
            'if', 'for', 'while', 'switch', 'return', 'var', 'let', 'func',
            'class', 'struct', 'enum', 'protocol', 'import', 'public', 'private',
            'override', 'final', 'static', 'init'
        }

        return list(calls - excluded_keywords)

    def _extract_elements_with_metadata(self, content: str, language: str) -> Dict:
        """
        Extract all code elements with line numbers and metadata.
        Optimized for performance with single-pass analysis.
        """
        elements = {
            'classes': [], 'structs': [], 'enums': [], 'protocols': [],
            'extensions': [], 'properties': [], 'variables': [], 'typealias': [],
            'methods': [], 'functions': []
        }

        patterns = LanguagePatterns.get_patterns(language)
        if not patterns:
            return elements

        # Single-pass analysis for all patterns
        for element_type, pattern in patterns.items():
            if element_type in ['method_signatures', 'documentation', 'dependencies']:
                continue

            try:
                for match in pattern.finditer(content):
                    line_number = content[:match.start()].count('\n') + 1
                    match_text = match.group(0).strip()
                    matched_groups = match.groups()

                    element_info = self._create_element_info(
                        element_type, matched_groups, match_text, line_number, language
                    )

                    if element_info:
                        elements[element_type].append(element_info)

            except Exception:
                continue  # Skip problematic patterns

        return elements

    def _single_pass_analysis(self, content: str, language: str) -> Dict:
        """
        Perform comprehensive single-pass analysis of content.

        Combines pattern matching, element extraction, functionality analysis,
        and dependency analysis in a single optimized traversal.
        """
        results = {
            'functionality': {'categories': [], 'complexity': 'simple', 'reusability': 'medium'},
            'dependency_analysis': {'imports': [], 'frameworks': [], 'third_party': [], 'internal': []},
            'detailed_elements': {
                'classes': [], 'structs': [], 'enums': [], 'protocols': [],
                'extensions': [], 'properties': [], 'variables': [], 'typealias': [],
                'methods': [], 'functions': []
            },
            'design_patterns': {}
        }

        # Get priority-ordered patterns
        basic_patterns = LanguagePatterns.get_patterns(language)
        advanced_patterns = LanguagePatterns.get_advanced_patterns(language)
        pattern_priorities = LanguagePatterns.get_pattern_priorities(language)

        # Single-pass line-by-line analysis for maximum efficiency
        lines = content.split('\n')
        total_functions = 0

        # Track found elements to avoid duplicates
        found_elements = {key: set() for key in results.keys() if key not in ['functionality', 'dependency_analysis']}

        for line_num, line in enumerate(lines, 1):
            line_stripped = line.strip()

            # Skip empty lines and comments for performance
            if not line_stripped or line_stripped.startswith(('///', '//', '/*', '*')):
                continue

            # Analyze dependencies first (highest priority)
            self._analyze_line_dependencies(line, language, results['dependency_analysis'])

            # Analyze functionality patterns
            self._analyze_line_functionality(line, language, results['functionality'])

            # Apply basic patterns in priority order
            for pattern_name, pattern_regex in basic_patterns.items():
                if pattern_name in ['method_signatures', 'documentation']:
                    continue

                try:
                    matches = pattern_regex.findall(line)
                    if matches:
                        self._process_line_matches(
                            pattern_name, matches, line, line_num, language,
                            results, found_elements
                        )

                        # Count functions for complexity analysis
                        if pattern_name in ['methods', 'functions']:
                            total_functions += len(matches)

                except Exception:
                    continue

            # Apply advanced patterns for design pattern detection
            for pattern_name, pattern_regex in advanced_patterns.items():
                try:
                    matches = pattern_regex.findall(line)
                    if matches:
                        current_count = results['design_patterns'].get(pattern_name, 0)
                        results['design_patterns'][pattern_name] = current_count + len(matches)
                except Exception:
                    continue

        # Finalize functionality analysis
        self._finalize_functionality_analysis(results['functionality'], total_functions, content.lower())

        # Clean up and deduplicate results
        self._cleanup_analysis_results(results)

        return results

    def _analyze_line_dependencies(self, line: str, language: str, deps_analysis: Dict) -> None:
        """Analyze dependencies in a single line."""
        if language == 'swift' and line.strip().startswith('import '):
            import_name = line.strip()[7:].strip()
            if import_name and import_name not in deps_analysis['imports']:
                deps_analysis['imports'].append(import_name)
                self._categorize_import(import_name, deps_analysis)
        elif language == 'objc' and ('#import' in line or '#include' in line):
            import_pattern = re.search(r'#import\s+[<"]([^>"]+)[>"]', line)
            if import_pattern:
                import_name = import_pattern.group(1)
                if import_name not in deps_analysis['imports']:
                    deps_analysis['imports'].append(import_name)
                    self._categorize_import(import_name, deps_analysis)

    def _categorize_import(self, import_name: str, deps_analysis: Dict) -> None:
        """Categorize import into framework, third-party, or internal."""
        if import_name in self._ios_frameworks:
            deps_analysis['frameworks'].append(import_name)
        elif any(lib in import_name for lib in self._third_party_libs) or '.' in import_name:
            deps_analysis['third_party'].append(import_name)
        else:
            deps_analysis['internal'].append(import_name)

    def _analyze_line_functionality(self, line: str, language: str, functionality: Dict) -> None:
        """Analyze functionality patterns in a single line."""
        line_lower = line.lower()

        # iOS-specific functionality detection with optimized patterns
        if language == 'swift':
            if any(keyword in line_lower for keyword in ['urlsession', 'alamofire', 'networkmanager']):
                if 'networking' not in functionality['categories']:
                    functionality['categories'].append('networking')
            elif any(keyword in line_lower for keyword in ['uiview', 'swiftui', 'uiviewcontroller']):
                if 'ui' not in functionality['categories']:
                    functionality['categories'].append('ui')
            elif any(keyword in line_lower for keyword in ['userdefaults', 'coredata', 'realm']):
                if 'storage' not in functionality['categories']:
                    functionality['categories'].append('storage')
            elif any(keyword in line_lower for keyword in ['dateformatter', 'numberformatter', 'string+']):
                if 'utility' not in functionality['categories']:
                    functionality['categories'].append('utility')
        elif language == 'objc':
            if any(keyword in line_lower for keyword in ['nsurlsession', 'afnetworking']):
                if 'networking' not in functionality['categories']:
                    functionality['categories'].append('networking')
            elif any(keyword in line_lower for keyword in ['uiview', 'uiviewcontroller', 'nsview']):
                if 'ui' not in functionality['categories']:
                    functionality['categories'].append('ui')
            elif any(keyword in line_lower for keyword in ['nsuserdefaults', 'coredata']):
                if 'storage' not in functionality['categories']:
                    functionality['categories'].append('storage')

    def _process_line_matches(self, pattern_name: str, matches: List, line: str,
                            line_num: int, language: str, results: Dict, found_elements: Dict) -> None:
        """Process pattern matches for a single line."""
        # Skip already processed patterns for basic results
        if pattern_name in ['method_signatures', 'documentation', 'dependencies']:
            return

        # Store basic pattern results
        if pattern_name not in results:
            results[pattern_name] = []

        for match in matches:
            match_key = str(match) if isinstance(match, str) else str(match[0]) if match else ""
            if match_key and match_key not in found_elements.get(pattern_name, set()):
                if isinstance(match, tuple):
                    results[pattern_name].append(match[0] if len(match) > 0 else str(match))
                else:
                    results[pattern_name].append(match)
                found_elements.get(pattern_name, set()).add(match_key)

        # Create detailed element info for structured analysis
        if pattern_name in results['detailed_elements']:
            for match in matches:
                element_info = self._create_element_info_optimized(
                    pattern_name, match, line.strip(), line_num, language
                )
                if element_info:
                    element_key = f"{element_info['name']}_{line_num}"
                    if element_key not in found_elements.get('detailed_' + pattern_name, set()):
                        results['detailed_elements'][pattern_name].append(element_info)
                        found_elements.setdefault('detailed_' + pattern_name, set()).add(element_key)

    def _finalize_functionality_analysis(self, functionality: Dict, func_count: int, content_lower: str) -> None:
        """Finalize functionality analysis based on collected data."""
        # Complexity analysis based on function count
        if func_count > 10:
            functionality['complexity'] = 'complex'
        elif func_count > 5:
            functionality['complexity'] = 'medium'

        # Reusability heuristics
        if any(word in content_lower for word in ['utility', 'helper', 'extension']):
            functionality['reusability'] = 'high'
        elif any(word in content_lower for word in ['viewcontroller', 'specific', 'custom']):
            functionality['reusability'] = 'low'

    def _cleanup_analysis_results(self, results: Dict) -> None:
        """Clean up and optimize analysis results."""
        # Remove empty categories
        for key in list(results.keys()):
            if isinstance(results[key], list) and not results[key]:
                del results[key]
            elif isinstance(results[key], dict):
                # Clean up nested dictionaries
                if key == 'detailed_elements':
                    for elem_key in list(results[key].keys()):
                        if not results[key][elem_key]:
                            del results[key][elem_key]

    def _create_element_info_optimized(self, element_type: str, match: any,
                                     line_text: str, line_number: int, language: str) -> Optional[Dict]:
        """Optimized element info creation for single-pass analysis."""
        if not match:
            return None

        # Extract name from match
        if isinstance(match, tuple):
            name = match[0] if len(match) > 0 else ""
        else:
            name = str(match)

        if not name:
            return None

        base_info = {
            'name': name,
            'line': line_number,
            'full_definition': line_text
        }

        # Add type-specific information
        if element_type == 'variables' and isinstance(match, tuple) and len(match) >= 2:
            base_info['type'] = match[1]
        elif element_type == 'typealias' and isinstance(match, tuple) and len(match) >= 2:
            alias_name = match[0] if language == 'swift' else match[1]
            alias_type = match[1] if language == 'swift' else match[0]
            base_info.update({
                'name': alias_name,
                'aliased_type': alias_type
            })
        else:
            # Extract inheritance/conformance info
            if ':' in line_text and element_type in ['classes', 'structs', 'enums', 'protocols']:
                colon_pos = line_text.find(':')
                inheritance_part = line_text[colon_pos + 1:].strip()
                if '{' in inheritance_part:
                    inheritance_part = inheritance_part.split('{')[0].strip()
                base_info['type'] = inheritance_part
            else:
                base_info['type'] = element_type.title()

        return base_info

    def _create_element_info(self, element_type: str, matched_groups: tuple,
                           match_text: str, line_number: int, language: str) -> Optional[Dict]:
        """Create standardized element information."""
        if not matched_groups:
            return None

        base_info = {
            'name': matched_groups[0],
            'line': line_number,
            'full_definition': match_text
        }

        if element_type == 'variables' and len(matched_groups) >= 2:
            base_info.update({
                'type': matched_groups[1] if len(matched_groups) > 1 else 'Unknown'
            })
        elif element_type == 'typealias' and len(matched_groups) >= 2:
            alias_name = matched_groups[0] if language == 'swift' else matched_groups[1]
            alias_type = matched_groups[1] if language == 'swift' else matched_groups[0]
            base_info.update({
                'name': alias_name,
                'aliased_type': alias_type
            })
        else:
            # Extract type information for classes, structs, etc.
            type_info = self._extract_type_info(element_type, match_text)
            base_info['type'] = type_info

        return base_info

    def _extract_type_info(self, element_type: str, match_text: str) -> str:
        """Extract inheritance/conformance information."""
        if element_type in ['classes', 'structs', 'enums', 'protocols']:
            colon_pos = match_text.find(':')
            if colon_pos != -1:
                inheritance_part = match_text[colon_pos + 1:].strip()
                if '{' in inheritance_part:
                    inheritance_part = inheritance_part.split('{')[0].strip()
                return inheritance_part
            return element_type.title()
        return 'Unknown'


    def analyze_file(self, file_path: str) -> Dict:
        """
        Perform comprehensive analysis of a single file.

        Returns detailed analysis including elements, functionality, and metadata.
        Optimized for maximum performance with minimal memory usage.
        """
        with self._safe_file_reader(file_path) as (file_handle, error):
            if error:
                return {'file_path': file_path, 'error': error}

            if file_handle is None:
                return {'file_path': file_path, 'error': 'ReadError'}

            try:
                content = file_handle.read()
            except Exception as e:
                return {'file_path': file_path, 'error': f'ReadError: {e}'}

        language = LanguageConfig.detect_language(file_path)
        if not language:
            return {'file_path': file_path, 'error': 'UnsupportedLanguage'}

        # Initialize result with file metadata
        result = {
            'file_path': file_path,
            'language': language
        }

        # Perform single-pass comprehensive analysis
        analysis_results = self._single_pass_analysis(content, language)

        # Merge results from single-pass analysis
        result.update(analysis_results)

        # Calculate reusability score
        reusability_map = {'low': 1, 'medium': 2, 'high': 3}
        result['reusability_score'] = reusability_map.get(result['functionality']['reusability'], 2)

        return result

    def _estimate_memory_usage(self, file_paths: List[str]) -> float:
        """Estimate memory usage for file analysis in MB."""
        total_size = 0
        for file_path in file_paths[:100]:  # Sample first 100 files
            try:
                total_size += os.path.getsize(file_path)
            except OSError:
                continue

        # Estimate: file_size * 3 (content + analysis + patterns) + overhead
        estimated_mb = (total_size * 3) / (1024 * 1024)
        return estimated_mb * (len(file_paths) / min(100, len(file_paths)))

    def _calculate_optimal_workers(self, file_count: int, estimated_memory_mb: float) -> int:
        """Calculate optimal number of workers based on system resources."""
        # Get available memory
        available_memory_mb = psutil.virtual_memory().available / (1024 * 1024)

        # Conservative memory limit: use max 70% of available memory
        memory_limit_mb = available_memory_mb * 0.7

        # Calculate workers based on memory constraints
        memory_based_workers = max(1, int(memory_limit_mb / max(estimated_memory_mb, 100)))

        # Calculate workers based on CPU and file count
        cpu_based_workers = min(performance_config.MAX_WORKERS, max(1, file_count // 15))

        # Use the more conservative estimate
        optimal_workers = min(memory_based_workers, cpu_based_workers)

        return max(1, min(optimal_workers, psutil.cpu_count()))

    def analyze_files_parallel(self, file_paths: List[str]) -> Iterator[Dict]:
        """
        Analyze multiple files in parallel with intelligent resource management.

        Uses adaptive performance optimization based on system resources and file characteristics.
        """
        total_files = len(file_paths)
        if total_files == 0:
            return

        # Single-threaded for small projects to avoid overhead
        if total_files < 15:
            for file_path in file_paths:
                yield self.analyze_file(file_path)
            return

        # Estimate memory usage and calculate optimal workers
        estimated_memory = self._estimate_memory_usage(file_paths)
        optimal_workers = self._calculate_optimal_workers(total_files, estimated_memory)

        # Use ProcessPoolExecutor for better resource management
        with ProcessPoolExecutor(max_workers=optimal_workers) as executor:
            # Submit all tasks with intelligent batching
            batch_size = max(1, min(performance_config.CHUNK_SIZE, total_files // optimal_workers))

            # Process in batches to control memory usage
            for i in range(0, total_files, batch_size):
                batch = file_paths[i:i + batch_size]

                # Submit batch tasks
                future_to_path = {
                    executor.submit(analyze_file_standalone, file_path): file_path
                    for file_path in batch
                }

                # Collect results as they complete
                for future in as_completed(future_to_path):
                    file_path = future_to_path[future]
                    try:
                        result = future.result(timeout=30)  # 30-second timeout per file
                        yield result
                    except Exception as e:
                        # Fallback to sequential processing for failed files
                        try:
                            yield self.analyze_file(file_path)
                        except Exception:
                            yield {'file_path': file_path, 'error': f'ProcessingError: {str(e)[:100]}'}


def analyze_file_standalone(file_path: str) -> Dict:
    """
    Standalone function for multiprocessing that creates its own analyzer instance.

    This avoids pickling issues and memory overhead of shared analyzer instances.
    """
    analyzer = CodeAnalyzer()
    return analyzer.analyze_file(file_path)