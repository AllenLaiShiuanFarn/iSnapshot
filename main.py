#!/usr/bin/env python3
"""
iSnapshot - Ultra-Fast iOS Project Snapshot Generator

A professional-grade code analysis tool optimized for iOS development projects.
Provides comprehensive analysis with both human-readable and AI-optimized outputs.

Author: iSnapshot Development Team
License: MIT
"""
import argparse
import sys
from typing import List

# Local imports
from config import performance_config
from analyzer import CodeAnalyzer
from formatters import OutputManager
from utils import ProjectScanner, FileWriter, ProgressReporter, PathUtils


class iSnapshotApp:
    """
    Main application class for iSnapshot iOS Project Analyzer.

    Provides a clean, maintainable interface for the analysis pipeline
    with optimized performance and comprehensive error handling.
    """

    def __init__(self):
        self.analyzer = CodeAnalyzer()
        self.output_manager = OutputManager()

    def analyze_project(self, project_path: str, exclude_patterns: List[str] = None,
                       include_patterns: List[str] = None, use_progress: bool = True) -> List[dict]:
        """
        Perform comprehensive analysis of an iOS project.

        Args:
            project_path: Path to the project directory
            exclude_patterns: Patterns to exclude from analysis
            include_patterns: Patterns to include in analysis
            use_progress: Whether to show progress indicators

        Returns:
            List of analysis results for each file

        Raises:
            ValueError: If project path is invalid
            IOError: If project cannot be accessed
        """
        if not PathUtils.validate_project_directory(project_path):
            raise ValueError(f"Invalid or inaccessible directory: {project_path}")

        # Initialize project scanner
        scanner = ProjectScanner(exclude_patterns, include_patterns)
        progress_reporter = ProgressReporter(use_progress)

        # Scan for relevant files
        print(f"🔍 Scanning project: {project_path}")
        file_paths = list(scanner.scan_project(project_path))

        if not file_paths:
            print("❌ No matching files found")
            return []

        print(f"📁 Found {len(file_paths)} files to analyze")

        # Analyze files with progress tracking
        results = []
        analysis_iterator = self.analyzer.analyze_files_parallel(file_paths)
        progress_iterator = progress_reporter.create_progress_iterator(
            analysis_iterator, len(file_paths), "Analyzing"
        )

        for result in progress_iterator:
            results.append(result)

        return results

    def generate_and_save_outputs(self, results: List[dict], folder_name: str,
                                include_human: bool = True) -> dict:
        """
        Generate formatted outputs and save to files.

        Args:
            results: Analysis results
            folder_name: Project folder name for filename generation
            include_human: Whether to generate human-readable output

        Returns:
            Dictionary with file information and statistics
        """
        print("📝 Formatting results...")

        # Generate formatted outputs
        human_data, ai_data = self.output_manager.generate_outputs(results, include_human)

        # Write files
        print("💾 Writing output files...")
        file_info = FileWriter.write_analysis_outputs(
            human_data, ai_data, folder_name, include_human
        )

        return file_info

    def run(self, args) -> int:
        """
        Execute the complete analysis pipeline.

        Args:
            args: Parsed command line arguments

        Returns:
            Exit code (0 for success, 1 for error)
        """
        try:
            # Extract folder name for output files
            folder_name = PathUtils.extract_folder_name(args.project_directory)
            print(f"🚀 Starting analysis of '{folder_name}'")

            # Display configuration
            print(f"⚙️  Configuration: {performance_config.MAX_WORKERS} workers, "
                  f"{performance_config.MAX_FILE_SIZE_MB}MB max file size")

            if args.include:
                print(f"✅ Including: {', '.join(args.include)}")
            if args.exclude:
                print(f"🚫 Excluding: {', '.join(args.exclude)}")

            # Perform analysis
            results = self.analyze_project(
                project_path=args.project_directory,
                exclude_patterns=args.exclude,
                include_patterns=args.include,
                use_progress=not args.no_progress
            )

            if not results:
                print("📭 No files processed")
                return 0

            print(f"\n✨ Processing complete!")

            # Determine output mode
            include_human = not args.no_human
            if args.human_only:
                include_human = True

            # Generate outputs
            file_info = self.generate_and_save_outputs(results, folder_name, include_human)

            # Display results summary
            self._display_results_summary(results, file_info, args.human_only)

            return 0

        except KeyboardInterrupt:
            print("\n⚠️  Operation cancelled by user")
            return 1

        except Exception as e:
            print(f"💥 Error: {e}")
            return 1

    def _display_results_summary(self, results: List[dict], file_info: dict, ai_only: bool = False):
        """Display comprehensive results summary."""
        print(f"\n🎉 Analysis Complete!")

        # Calculate statistics
        total_files = len(results)
        error_count = sum(1 for r in results if 'error' in r)
        success_count = total_files - error_count
        success_rate = round((success_count / total_files * 100), 2) if total_files > 0 else 0

        # Display analysis statistics
        print(f"📊 Results:")
        print(f"   📁 {success_count} files parsed successfully")
        print(f"   ❌ {error_count} errors")
        print(f"   📈 {success_rate}% success rate")

        # Display language statistics
        lang_stats = {}
        for result in results:
            if 'language' in result and 'error' not in result:
                lang = result['language']
                lang_stats[lang] = lang_stats.get(lang, 0) + 1

        if lang_stats:
            print(f"   🗣️ Languages: {', '.join(f'{k}({v})' for k, v in lang_stats.items())}")

        # Display output files
        print(f"\n📄 Output Files:")
        if file_info.get('human_file'):
            print(f"   👥 Human: {file_info['human_file']} ({file_info['human_size']:,} bytes)")
        if file_info.get('ai_file'):
            print(f"   🤖 AI: {file_info['ai_file']} ({file_info['ai_size']:,} bytes)")
            if file_info.get('compression_ratio', 0) > 0:
                print(f"       💾 {file_info['compression_ratio']:.1f}% smaller than human version")


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure the command line argument parser."""
    parser = argparse.ArgumentParser(
        description='⚡ Ultra-Fast iOS Project Snapshot Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
🎯 Examples:
  python main.py /path/to/ios-project
  python main.py /path/to/project --exclude "Pods" "build" "*.xcworkspace"
  python main.py /path/to/project --include "Sources/**" --exclude "Tests"
  python main.py /path/to/project --no-human --max-file-size 10

🚀 Optimized for iOS (Swift/Obj-C) development with advanced AI compression
'''
    )

    # Required arguments
    parser.add_argument('project_directory',
                       help='📁 Path to iOS project directory')

    # Filtering options
    parser.add_argument('--exclude', nargs='+',
                       default=ProjectScanner.DEFAULT_EXCLUDES,
                       help='🚫 Patterns to exclude (supports glob)')

    parser.add_argument('--include', nargs='+',
                       help='✅ Patterns to include (supports glob, regex with ^)')

    # Performance options
    parser.add_argument('--max-file-size', type=int,
                       default=performance_config.MAX_FILE_SIZE_MB,
                       help=f'📏 Max file size in MB (default: {performance_config.MAX_FILE_SIZE_MB})')

    parser.add_argument('--workers', type=int,
                       default=performance_config.MAX_WORKERS,
                       help=f'⚙️ Max worker processes (default: {performance_config.MAX_WORKERS})')

    # Output options
    parser.add_argument('--no-progress', action='store_true',
                       help='🔇 Disable progress bar')

    parser.add_argument('--no-human', action='store_true',
                       help='🚀 Skip human-readable output for maximum efficiency')

    parser.add_argument('--human-only', action='store_true',
                       help='👥 Generate only human-readable output')

    return parser


def validate_arguments(args) -> None:
    """Validate command line arguments and update configuration."""
    # Validate conflicting options
    if args.no_human and args.human_only:
        raise ValueError("Cannot use --no-human and --human-only together")

    # Update performance configuration
    performance_config.update(
        max_file_size=args.max_file_size,
        max_workers=args.workers
    )


def main() -> int:
    """
    Main entry point for iSnapshot application.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Parse command line arguments
        parser = create_argument_parser()
        args = parser.parse_args()

        # Validate arguments and update configuration
        validate_arguments(args)

        # Create and run application
        app = iSnapshotApp()
        return app.run(args)

    except ValueError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"💥 Unexpected error: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())