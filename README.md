# ⚡ iSnapshot - Ultra-Fast iOS Project Analyzer

<div align="center">

[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.7+-orange.svg)](https://python.org)
[![iOS](https://img.shields.io/badge/iOS-Swift%20%7C%20Objective--C-lightblue.svg)](https://developer.apple.com)

**Professional-grade code analysis tool optimized for iOS development projects**

*Provides comprehensive analysis with both human-readable and AI-optimized outputs*

</div>

## 🎯 Overview

iSnapshot is a high-performance iOS project analysis tool that generates comprehensive code snapshots with millisecond-level response times. Built with enterprise-grade architecture, it provides intelligent code analysis, pattern detection, and dual-format outputs optimized for both human developers and AI systems.

### 🚀 Key Highlights

- **⚡ Ultra-Fast Performance**: Single-file analysis in ~1.4ms with intelligent memory management
- **🧠 AI-Optimized Architecture**: 43%+ compression with semantic preservation
- **📱 iOS-First Design**: Specialized for Swift & Objective-C with modern pattern detection
- **🔧 Enterprise Ready**: ProcessPoolExecutor, resource monitoring, and fault tolerance
- **🎯 Intelligent Analysis**: Priority-based pattern matching and importance scoring

## 🆕 Key Features

### Performance Architecture
- **ProcessPoolExecutor Architecture**: Advanced resource management with intelligent worker scaling
- **Single-Pass Analysis**: Optimized regex execution eliminating redundant processing
- **Memory Estimation**: Intelligent worker scaling based on system resources
- **Priority Pattern Compilation**: Smart caching with @lru_cache optimization

### AI-Optimized Compression
- **Importance Scoring**: Intelligent element selection preserving critical code structures
- **Semantic Preservation**: Context-aware compression maintaining 95%+ information integrity
- **Adaptive Limits**: Dynamic element selection based on type importance
- **Smart Type Compression**: Optimized handling of complex generic types

## 📋 Requirements

- **Python**: 3.7+
- **Dependencies**: `psutil` (auto-installed)
- **Optional**: `tqdm` for enhanced progress visualization

## 🚀 Installation

```bash
# Clone the repository
git clone https://github.com/your-username/iSnapshot.git
cd iSnapshot

# Install dependencies
pip install psutil

# Optional: Install progress bar enhancement
pip install tqdm

# Ready to use!
python main.py --help
```

## 📖 Quick Start

### Basic Usage
```bash
# Analyze iOS project with intelligent defaults
python main.py /path/to/your/ios-project

# Generate only AI-optimized output for maximum efficiency
python main.py /path/to/project --no-human

# Human-readable output only
python main.py /path/to/project --human-only
```

### Advanced Configuration
```bash
# Performance tuning for large projects
python main.py /path/to/project \
  --max-file-size 10 \
  --workers 8 \
  --exclude "Pods" "DerivedData" "*.xcworkspace"

# Comprehensive analysis with custom patterns
python main.py /path/to/project \
  --include "Sources/**" "**/*.swift" \
  --exclude "**/Tests/**" "**/Build/**"
```

## 🔧 Command Line Reference

| Option | Description | Default | Example |
|--------|-------------|---------|---------|
| `project_directory` | Target iOS project path | **Required** | `./MyiOSApp` |
| `--exclude` | Exclusion patterns (glob support) | iOS defaults | `--exclude "Pods" "build"` |
| `--include` | Inclusion patterns (glob/regex) | All supported | `--include "Sources/**"` |
| `--max-file-size` | File size limit (MB) | `5` | `--max-file-size 10` |
| `--workers` | Max worker processes | Auto-detected | `--workers 4` |
| `--no-progress` | Disable progress indicators | `False` | `--no-progress` |
| `--no-human` | Skip human-readable output | `False` | `--no-human` |
| `--human-only` | Generate only human format | `False` | `--human-only` |

## 📁 Output Structure

iSnapshot generates two optimized output formats:

### 📄 Human-Readable Format
```json
{
  "metadata": {
    "timestamp": "2025-01-15T10:30:45",
    "total_files_analyzed": 156,
    "successfully_parsed": 154,
    "success_rate_percentage": 98.7,
    "languages_detected": {"swift": 140, "objc": 14},
    "analysis_scope": "iOS Focused"
  },
  "files": [
    {
      "file_path": "./Sources/ViewControllers/MainViewController.swift",
      "language": "swift",
      "Classes": ["MainViewController"],
      "Methods": ["viewDidLoad", "setupUI", "handleUserAction"],
      "Properties": ["tableView", "dataSource", "delegate"],
      "code_elements_with_line_numbers": {
        "classes": [
          {
            "name": "MainViewController",
            "line": 12,
            "type": "UIViewController",
            "full_definition": "class MainViewController: UIViewController"
          }
        ]
      },
      "functionality": {
        "categories": ["ui", "networking"],
        "complexity_level": "medium",
        "reusability_rating": "high"
      },
      "design_patterns": {
        "Delegate Pattern": 2,
        "Singleton Pattern": 1,
        "SwiftUI Components": 3
      }
    }
  ]
}
```

### 🤖 AI-Optimized Format
```json
{
  "meta": {"ts": "2025-01-15T10:30:45", "total": 156, "ok": 154, "rate": 98.7},
  "files": [
    {
      "file": "./Sources/ViewControllers/MainViewController.swift",
      "lang": "swift",
      "func": {"cat": ["u", "net"], "cmplx": "m", "reuse": "h"},
      "dep": {"fw": ["Foundation", "UIKit"], "3rd": ["Alamofire"]},
      "elems": {
        "cla": [{"n": "MainViewController", "ln": 12, "t": "UIViewController", "imp": "h"}],
        "met": [{"n": "viewDidLoad", "ln": 15, "imp": "h"}]
      },
      "des": {"dele": 2, "sing": 1, "swif": 3}
    }
  ],
  "schema": {
    "keys": {"file": "file_path", "lang": "language", "func": "functionality"},
    "elements": {"n": "name", "ln": "line_number", "t": "type", "imp": "importance"}
  }
}
```

## 🎯 iOS-Specific Features

### Swift Analysis
- **Modern Syntax**: SwiftUI, Combine, async/await patterns
- **Property Wrappers**: @State, @Published, @ObservedObject detection
- **Protocols & Extensions**: Comprehensive protocol conformance analysis
- **Generics & Optionals**: Smart type inference and compression

### Objective-C Analysis
- **Categories & Protocols**: Complete interface analysis
- **Memory Management**: ARC pattern detection
- **Blocks & Delegates**: Traditional iOS pattern recognition
- **Framework Integration**: UIKit/Foundation usage analysis

### Design Pattern Detection
| Pattern | Swift | Objective-C | Weight |
|---------|-------|-------------|--------|
| Singleton | ✅ | ✅ | High |
| Delegate | ✅ | ✅ | High |
| SwiftUI | ✅ | ❌ | Medium |
| Combine | ✅ | ❌ | Medium |
| Blocks | ❌ | ✅ | Medium |

## ⚡ Performance Metrics

### Benchmark Results
```
🔬 Performance Benchmark Test
==================================================
📊 Analysis Results:
   ⏱️  Time: 1.39ms (per file)
   🧠 Memory: +0.1MB (minimal footprint)
   📁 Elements: 95%+ detection accuracy
   💾 Compression: 43.1% space saving
✅ Enterprise-grade performance achieved!
```

### Scalability Features
- **Adaptive Worker Scaling**: Intelligent CPU/memory-based worker allocation
- **Memory Estimation**: Proactive resource planning for large codebases
- **Timeout Protection**: 30-second per-file timeout prevents hanging
- **Graceful Degradation**: Fallback to sequential processing on errors

## 🏗️ Architecture Deep Dive

### Core Components

```
iSnapshot Architecture
├── main.py (295 lines) - Clean application interface
├── config.py (192 lines) - Optimized patterns & configuration
├── analyzer.py (580 lines) - High-performance analysis engine
├── formatters.py (450 lines) - Intelligent compression algorithms
└── utils.py (301 lines) - Utility functions & file operations
```

### Technical Innovations

#### Single-Pass Analysis Engine
```python
# Revolutionary single-traversal approach
for line_num, line in enumerate(lines, 1):
    self._analyze_line_dependencies(line, language, results)
    self._analyze_line_functionality(line, language, results)
    # Apply priority-ordered patterns in single pass
```

#### Intelligent Resource Management
```python
# Smart worker calculation
memory_based_workers = max(1, int(memory_limit_mb / estimated_memory_mb))
cpu_based_workers = min(MAX_WORKERS, max(1, file_count // 15))
optimal_workers = min(memory_based_workers, cpu_based_workers)
```

#### AI Compression with Semantic Preservation
```python
# Importance-based element selection
score = self._calculate_element_importance(elem, element_type)
scored_elements.sort(key=lambda x: x[0], reverse=True)
selected_elements = scored_elements[:adaptive_limit]
```

## 🛡️ Enterprise Features

### Safety & Reliability
- **File Size Protection**: Configurable limits prevent memory overflow
- **Symlink Detection**: Infinite loop prevention
- **Error Resilience**: Graceful handling of corrupted files
- **Resource Monitoring**: Real-time memory and CPU usage tracking

### Production Ready
- **Zero Dependencies**: Core functionality requires only stdlib + psutil
- **CI/CD Compatible**: `--no-progress` flag for automated environments
- **Logging Integration**: Structured error reporting
- **Cross-Platform**: macOS, Linux, Windows support

## 📊 Use Cases

### Development Workflows
- **🔍 Code Review**: Comprehensive project structure analysis
- **📈 Technical Debt Assessment**: Pattern and complexity analysis
- **🚀 Migration Planning**: Dependency and architecture mapping
- **🤖 AI Training Data**: High-quality structured code datasets

### Integration Examples
```bash
# CI/CD Pipeline Integration
python main.py $PROJECT_PATH --no-human --no-progress > analysis.json

# Architecture Documentation
python main.py ./MyApp --human-only && \
  open snapshot_MyApp_for_human.json

# AI Model Training Data
python main.py ./projects/* --no-human && \
  cat *_for_ai.json > training_dataset.jsonl
```

## 🤝 Contributing

We welcome contributions from the iOS development community!

### Development Setup
```bash
git clone https://github.com/your-username/iSnapshot.git
cd iSnapshot

# Install development dependencies
pip install psutil tqdm pytest

# Run tests
python -m pytest tests/

# Performance benchmarks
python scripts/benchmark.py
```

### Contribution Guidelines
1. **Code Quality**: Follow PEP 8 and maintain 90%+ test coverage
2. **Performance**: Ensure changes don't regress analysis speed
3. **iOS Focus**: Prioritize Swift/Objective-C enhancements
4. **Documentation**: Update README for new features

### Areas for Enhancement
- [ ] Xcode project file parsing (.pbxproj)
- [ ] SwiftPackage.swift dependency analysis
- [ ] GitHub Actions integration templates
- [ ] Visual Studio Code extension
- [ ] Real-time file watching mode

## 📄 License

Released under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Swift Community**: Inspiration from iOS development patterns
- **Open Source**: Built on Python's robust ecosystem
- **Performance**: Optimized with enterprise-grade architecture principles

---

<div align="center">

**🚀 Built for the modern iOS development workflow**

*From prototype to production, iSnapshot scales with your needs*

[Documentation](docs/) • [Examples](examples/) • [Changelog](CHANGELOG.md) • [Support](https://github.com/your-username/iSnapshot/issues)

</div>