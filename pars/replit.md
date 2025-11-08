# МАЛА - Модульный Анализатор Личного Архива

## Overview

МАЛА (Модульный Анализатор Личного Архива) is a desktop application for scanning files to detect sensitive data such as cryptocurrency addresses, API tokens, credentials, gift cards, and other personally identifiable information. Built with Python and Tkinter, it features a modular architecture with separated extractors, parsers, and decoders.

The application scans multiple file formats (.txt, .json, .eml) recursively through directories or individual selected files, using multithreaded processing to analyze content against 70+ regex patterns across 9 major categories. Results are displayed in a GUI with real-time progress tracking and can be exported to CSV, JSON, or TXT formats.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Components

**GUI Layer (parser/main.py)**
- Tkinter-based desktop interface with folder/file selection
- Real-time progress tracking with visual indicators
- Enhanced statistics dashboard: Total, Processed, Remaining, Good, Invalid
- Multithreading support (1-16 configurable threads) using ThreadPoolExecutor
- Export functionality for CSV, JSON, and TXT formats
- Decision: Tkinter chosen for cross-platform compatibility without external dependencies

**Modular Extractor System (parser/extractors/)**
- Nine specialized extractor classes, each handling a specific category of sensitive data
- Pattern-based extraction using compiled regex patterns
- Each extractor returns standardized result dictionaries with type, value, and category
- Categories include: 
  - Crypto (13+ currencies) - crypto_extractors.py
  - Credentials - credential_extractors.py
  - Bank Cards - bank_card_extractors.py
  - API Tokens - api_token_extractors.py
  - Certificates - certificate_extractors.py
  - Private Keys - privatekey_extractors.py
  - Gift Cards (17+ brands) - giftcard_extractors.py
  - Passwords/Hashes - password_extractors.py
  - Accounts - account_extractors.py
- Decision: Separated extractors allow easy addition of new patterns without modifying core logic

**File Parser System (parser/parsers/)**
- Dedicated parsers for TXT, JSON, and EML formats
- JSON parser converts structured data to readable text format
- EML parser extracts headers and both plain text and HTML body content
- All parsers handle encoding errors gracefully
- Decision: Format-specific parsers enable proper content extraction from structured files

**Decoder Module (parser/decoders/)**
- 14 decoding methods: Base64, Base32, Base85, Hex, Base58, ROT13, PEM, JWT, URL, HTML, ASCII, UUID extraction, MD5 detection
- Used to decode potentially encoded sensitive data
- Error-resistant implementation with fallback handling
- Supports extracting data from PEM certificates, JWT tokens, and URL/HTML encoded content
- Decision: Centralized decoders prevent code duplication across extractors

### Data Flow

1. User selects folders or individual files and configures thread count
2. FileParser reads and converts files to text content
3. Content is distributed to ThreadPoolExecutor workers
4. Each worker runs selected extractors on assigned content
5. Results are validated and classified as Good/Invalid
6. GUI updates statistics in real-time (total/processed/remaining/good/invalid)
7. User can filter results by category and export to CSV/JSON/TXT

### Pattern Matching Strategy

All extractors use regex patterns to identify sensitive data:
- **Crypto wallets**: Format-specific patterns for Bitcoin, Ethereum, Solana, etc.
- **Gift cards**: Brand-specific code formats (Amazon, Steam, Xbox, etc.)
- **API tokens**: Service-specific patterns (AWS, GitHub, OpenAI, etc.)
- **Credentials**: Email:password combinations
- **Bank data**: Card numbers, IBAN, SWIFT codes
- **Hashes**: MD5, SHA1, SHA256 patterns
- **Certificates**: PEM format detection with BEGIN/END markers
- **Private Keys**: Separate category for private key detection

Decision: Regex-based approach provides flexibility and performance without requiring ML models or external services.

### Threading Model

- User-configurable thread pool (1-16 threads)
- Files are queued and distributed to available workers
- Progress tracking uses thread-safe counters
- Results are collected using concurrent.futures.as_completed()
- Decision: ThreadPoolExecutor provides efficient I/O-bound parallel processing without GIL complications

### Statistics and Validation

Real-time metrics tracked during scanning:
- **files_total**: Total files matching supported extensions
- **files_processed**: Successfully scanned files
- **remaining**: Dynamically calculated queue depth (real-time updates)
- **good**: Valid patterns found (validated results)
- **invalid**: Failed validation patterns
- Decision: Enhanced statistics provide user feedback on scan progress and effectiveness

## External Dependencies

### Standard Library Only

The application uses only Python standard library modules:
- **tkinter**: GUI framework (built-in with Python)
- **threading**: Multithreading support
- **concurrent.futures**: Thread pool management
- **re**: Regular expression pattern matching
- **json**: JSON file parsing
- **email**: EML file parsing
- **csv**: CSV export functionality
- **pathlib**: File system navigation

**Decision**: Zero external dependencies ensures easy deployment and reduces compatibility issues across different Python installations.

### No External Services

- All processing is local - no API calls or cloud services
- No database required - results stored in memory during session
- Exports are file-based (CSV/JSON/TXT)

**Decision**: Offline-first architecture ensures data privacy and eliminates network dependencies.

## Recent Changes

### v3.0 (2025-11-08)
- ✅ Complete modular refactoring (decoders, extractors, parsers)
- ✅ Fixed KeyError bug with pattern keys
- ✅ Enhanced statistics: Good, Invalid, Remaining with real-time updates
- ✅ Added folder OR file selection (two separate buttons)
- ✅ New categories: Private Key (separate), User/Accounts
- ✅ Separated token extractors into API/Certificate/PrivateKey
- ✅ Result validation and classification
- ✅ Status display in results table
- ✅ Configured for Replit with VNC workflow
- ✅ Expanded BaseDecoder: Added Base85, ROT13, PEM, JWT, URL, HTML, ASCII, UUID, MD5 (14 total decoders)
