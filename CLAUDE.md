# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **七猫中文网书籍链接提取器** (Qimao Book Link Extractor) - an accessibility-focused Python application designed specifically for visually impaired users. The application extracts book URLs from Qimao Chinese novel website categories with complete keyboard support and screen reader compatibility.

**Current Version**: 1.1.0 (2025-12-04)

### Version 1.1.0 Major Improvements
- **Enhanced URL Format Support**: Comprehensive support for all Qimao sorting methods
- **Fixed Link Extraction Issues**: Resolved incomplete extraction on certain pages
- **Improved Regular Expression**: Enhanced pattern matching for edge cases

## Architecture

### Core Components

- **main.py**: Application entry point using wxPython framework
- **src/**: Modular source code structure
  - **accessible_gui.py**: Main GUI interface with accessibility features
  - **extractor.py**: Core link extraction logic and page navigation
  - **accessibility.py**: Accessibility helper for screen readers and keyboard navigation
  - **logger_config.py**: Professional logging system with level control
  - **config.py**: Configuration constants and messages

### Key Features

1. **Accessibility-First Design**:
   - Full keyboard navigation support (Alt+ and Ctrl+ shortcuts)
   - Screen reader compatible (NVDA, JAWS)
   - Proper control labeling and focus management
   - Tooltip hints for all controls

2. **Advanced Logging System**:
   - Three log levels: WARNING (quiet), INFO (standard), DEBUG (verbose)
   - Real-time level switching via GUI dropdown
   - Unified control for both console and file output
   - Automatic log rotation and cleanup

3. **Link Extraction Engine**:
   - Multi-page URL generation for Qimao website categories
   - Automatic page number detection
   - Robust error handling and retry logic
   - Duplicate link filtering
   - Progress tracking with detailed status updates

4. **URL Format Support (v1.1.0 Enhanced)**:
   - **Click-based sorting**: `.../click-{page}/` - Traditional click count sorting
   - **Update time sorting**: `.../update_time-{page}/` - Recently updated sorting
   - **Word count sorting**: `.../words_num-{page}/` - Total word count sorting
   - **Favorite count sorting**: `.../favorite_uv-{page}/` - Collection count sorting
   - **Enhanced regex pattern**: `r'href="(https://www\.qimao\.com/shuku/\d+(?:_\d+)?/"?)"`
   - **Anomaly format handling**: Supports edge cases like `2614812_0/` format
   - **Automatic detection of max pages**: Detects up to 666 pages for large categories
   - **Flexible page range extraction**: Any subset of pages can be extracted

## Development Commands

### Running the Application
```bash
# Install dependencies
pip install wxpython requests

# Run the application (development mode)
python main.py
```

### Building with Nuitka
```bash
# Build standalone exe file
python build.py

# Clean build artifacts
rm -rf build_temp dist logs
```

### Development Workflow
```bash
# Check current Python version
python --version

# Install all dependencies
pip install -r requirements.txt

# Run in development mode
python main.py

# Build for distribution
python build.py
```

## Technical Implementation Details

### Page Number Detection
The extractor uses regex pattern `r'page-btn num.*?>(\d+|\.\.\.)<'` to identify pagination elements and extract numeric page numbers from HTML content. This pattern was specifically designed to handle Qimao's HTML structure.

### URL Generation Logic
Supports multiple Qimao URL formats:
- Format 1: `...-1-click-{page}/` (current format with middle number)
- Format 2: `...-click-{page}/` (legacy format)
- Automatic pattern matching and URL reconstruction with fallback logic

### Logging System Architecture
- **Console Handler**: Colored output with level filtering
- **File Handler**: Detailed logging with rotation (10MB, 5 backups)
- **Level Control**: GUI dropdown controls both handlers simultaneously
- **Default Mode**: Quiet (WARNING) to minimize user distraction

### Accessibility Features
- All controls have proper `SetName()` labels for screen readers
- Comprehensive keyboard shortcuts (Alt+ for navigation, Ctrl+ for actions)
- Focus management with logical Tab order
- Dialog-based notifications for all user actions
- Real-time status updates via status bar
- Tooltip hints showing keyboard shortcuts

### GUI Event Handling
- Accelerator table for global shortcuts
- Event binding for all user interactions
- Thread-safe UI updates using wx.CallAfter
- Proper cleanup on application exit

## File Structure

```
qimao-extractor/
├── main.py                 # Application entry point
├── build.py               # Nuitka build script
├── requirements.txt        # Python dependencies
├── README.md              # User documentation
├── CLAUDE.md              # This development guide
├── .gitignore             # Git ignore rules
├── src/                   # Source modules
│   ├── __init__.py
│   ├── config.py          # Configuration constants
│   ├── accessibility.py   # Accessibility helpers
│   ├── extractor.py       # Link extraction core
│   ├── logger_config.py   # Logging system
│   └── accessible_gui.py  # Main GUI interface
├── output/                # Extraction results directory
├── logs/                  # Log files directory
├── dist/                  # Nuitka build output
├── release/               # Final distribution directory
│   ├── 七猫中文网书籍链接提取器.exe  # Main executable
│   ├── 使用说明.txt       # User guide
│   └── 杀毒软件说明.txt   # Antivirus whitelist info
└── build_temp/            # Temporary build directory
```

## Key Dependencies

- **wxPython**: GUI framework with excellent accessibility support
- **requests**: HTTP client for web scraping
- **Python 3.7+**: Required runtime version
- **threading**: Multi-threading support for responsive UI
- **Nuitka**: Python compiler for creating standalone executables
- **logging**: Built-in logging framework for professional debugging

## Nuitka Build Configuration

### Build Script Features
- **Dependency Detection**: Automatically checks for required packages
- **Icon Generation**: Creates application icon programmatically
- **Version Management**: Reads version from config.py automatically
- **Console Hiding**: Uses `--windows-console-mode=disable` for clean GUI experience
- **One-file Output**: Creates single executable with `--onefile`
- **Compression**: Optimizes file size with built-in compression
- **Auto-cleanup**: Removes temporary build artifacts automatically

### Nuitka Options Used
```python
nuitka_args = [
    "--standalone",
    "--onefile",
    "--assume-yes-for-downloads",
    "--remove-output",
    "--follow-imports",
    "--include-module=wx",
    "--include-module=requests",
    "--include-package=src",
    "--windows-console-mode=disable",
    "--include-data-dir=src=src",
    "--windows-icon-from-ico=app_icon.ico"
]
```

### Environment Detection
The build script includes smart environment detection for logging:
- **Development**: Uses project root directory
- **Nuitka onefile**: Uses executable directory via `NUITKA_ONEFILE_PARENT` env var
- **Other打包**: Uses `sys.argv[0]` for executable location

## Important Implementation Notes

### Logging Integration
- All `print()` statements have been replaced with proper logging calls
- Use appropriate log levels: DEBUG for development, INFO for operations, WARNING for issues, ERROR for failures
- Log level changes affect both console output and file writing
- Default quiet mode ensures clean user experience
- **Portable Logging**: Smart detection ensures logs are saved to executable directory, not temp folders

### Nuitka Environment Detection
The logging system includes special handling for different runtime environments:
```python
if nuitka_env := os.environ.get('NUITKA_ONEFILE_PARENT'):
    # Nuitka onefile environment
    exe_path = os.path.abspath(sys.argv[0])
    app_dir = os.path.dirname(exe_path)
elif getattr(sys, 'frozen', False):
    # Other packaged environments
    exe_path = os.path.abspath(sys.argv[0])
    app_dir = os.path.dirname(exe_path)
else:
    # Development environment
    app_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
```

### Accessibility Guidelines
- Never remove keyboard shortcuts or screen reader support
- All new controls must have proper names and tooltips
- Maintain logical tab order and focus management
- Test with screen readers when making UI changes

### Error Handling Strategy
- Use try-catch blocks around all network operations
- Provide user-friendly error messages via dialog boxes
- Log detailed technical information for debugging
- Graceful degradation when possible

### Network Considerations
- Implement delays between requests to avoid overwhelming the server
- Handle timeouts and connection errors gracefully
- Use proper HTTP headers to mimic browser behavior
- Validate URLs before making requests

## Notes for Claude Code

When working with this codebase:

1. **Accessibility Priority**: Always maintain screen reader compatibility and keyboard navigation support in any changes.

2. **Logging Integration**: Use the centralized logging system instead of print statements. Choose appropriate log levels for different situations.

3. **URL Format Sensitivity**: Qimao website may change URL formats; the extraction logic includes multiple pattern matching approaches to handle this.

### v1.1.0 URL Format Enhancements
The extraction logic has been significantly enhanced in v1.1.0:

**Enhanced Regex Pattern (extractor.py:123)**:
```python
# v1.0: Limited to click-based sorting
pattern = r'href="(https://www\.qimao\.com/shuku/\d+/"?)"'

# v1.1.0: Supports all Qimao sorting methods and anomaly formats
pattern = r'href="(https://www\.qimao\.com/shuku/\d+(?:_\d+)?/"?)"'
```

**Comprehensive Format Support**:
- `...-click-{page}/` - Traditional click count sorting
- `...-update_time-{page}/` - Recently updated sorting
- `...-words_num-{page}/` - Total word count sorting
- `...-favorite_uv-{page}/` - Collection count sorting

**Anomaly Format Handling**:
The enhanced regex supports edge cases like `2614812_0/` that were previously filtered out.

**Deduplication Strategy (extractor.py:130-142)**:
- **In-page deduplication**: Maintained to handle HTML parsing duplicates
- **Cross-page deduplication**: Removed to avoid false positives
- **Result**: More accurate link extraction with fewer false negatives

4. **Error Handling**: The application uses extensive try-catch blocks and user-friendly error dialogs rather than console output.

5. **Testing Strategy**: Test keyboard navigation and screen reader compatibility after any UI changes.

6. **Performance Considerations**: The application uses threading for network operations to maintain UI responsiveness. Be careful when modifying threading logic.

7. **Log Level Management**: Remember that log level changes affect both console output and file storage, which helps control disk usage and user distraction.

8. **Cleanup Responsibility**: When adding new features, ensure proper cleanup of resources and event handlers.

9. **Build Process**: When making changes, test both development mode (`python main.py`) and built executable (`python build.py`) to ensure consistent behavior.

10. **Environment Awareness**: Be aware that the application runs differently in development vs. packaged environments. Logging paths and file access patterns need to work in both scenarios.

11. **Nuitka Compatibility**: When adding new dependencies, ensure they are properly included in the build.py Nuitka configuration.

12. **Console Hiding**: Remember that the final build uses `--windows-console-mode=disable`, so all debugging output should go to the logging system, not print statements.

The codebase is designed with modularity in mind, making it easier to extend functionality while maintaining the core accessibility features that make this application valuable to visually impaired users.