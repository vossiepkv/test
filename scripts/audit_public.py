#!/usr/bin/env python3
"""
Audit public data for secrets, machine-local paths, private keys, and plugin/cache state.
Exits with code 1 if any issues found.
"""

import re
import sys
from pathlib import Path

VAULT_ROOT = Path(__file__).resolve().parent.parent

# Patterns that indicate secrets or sensitive data
SECRET_PATTERNS = [
    r'(?i)(password|passwd|pwd)\s*[=:]\s*["\'][^"\']+["\']',
    r'(?i)(api[_-]?key)\s*[=:]\s*["\'][^"\']+["\']',
    r'(?i)(secret[_-]?key)\s*[=:]\s*["\'][^"\']+["\']',
    r'(?i)(aws[_-]?access[_-]?key)\s*[=:]\s*["\'][^"\']+["\']',
    r'(?i)(private[_-]?key)\s*[=:]\s*["\'][^"\']+["\']',
    r'-----BEGIN (RSA |DSA |EC )?PRIVATE KEY-----',
    r'(?i)sk-[a-zA-Z0-9]{36,}',  # OpenAI key pattern
    r'(?i)ghp-[a-zA-Z0-9]{36}',  # GitHub token pattern
    r'(?i)ghs_[a-zA-Z0-9]{20}',  # GitHub secret pattern
    r'(?i)xox[baprs]-[a-zA-Z0-9]{10,}',  # Slack token pattern
    r'(?i)m-[a-zA-Z0-9]{10,}',  # Slack web hook pattern
    r'(?i)mysql://[^:]+:[^@]+@',  # MySQL with password
    r'(?i)postgres://[^:]+:[^@]+@',  # PostgreSQL with password
    r'(?i)mongodb://[^:]+:[^@]+@',  # MongoDB with password
]

# Patterns for machine-local paths
LOCAL_PATH_PATTERNS = [
    r'C:\\Users\\[^\\]+\\',  # Windows user home
    r'/home/[^/]+/',  # Linux user home
    r'/Users/[^/]+/',  # macOS user home
    r'%APPDATA%',
    r'%LOCALAPPDATA%',
    r'%USERPROFILE%',
    r'~/',  # Unix tilde
]

# Patterns for plugin/cache state
PLUGIN_CACHE_PATTERNS = [
    r'\.obsidian/cache/',
    r'\.obsidian/logs/',
    r'\.obsidian/plugins/',
    r'\.hermes/cache/',
    r'\.git/',
]


def scan_file(filepath):
    """Scan a single file for issues."""
    issues = []
    
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            lines = content.split("\n")
            line_num = 0
            
            for line in lines:
                line_num += 1
                
                # Check for secrets
                for pattern in SECRET_PATTERNS:
                    if re.search(pattern, line):
                        issues.append(f"Line {line_num}: Potential secret detected")
                
                # Check for local paths
                for pattern in LOCAL_PATH_PATTERNS:
                    if re.search(pattern, line):
                        issues.append(f"Line {line_num}: Machine-local path detected")
                
                # Check for plugin/cache state
                for pattern in PLUGIN_CACHE_PATTERNS:
                    if re.search(pattern, line):
                        issues.append(f"Line {line_num}: Plugin/cache state detected")
    
    except Exception as e:
        issues.append(f"Error reading file: {e}")
    
    return issues


def scan_directory(directory):
    """Scan all files in a directory."""
    all_issues = []
    
    for filepath in directory.rglob("*"):
        if filepath.is_file():
            # Skip binary files and specific directories
            if filepath.suffix in [".pyc", ".so", ".dll", ".exe"]:
                continue
            if str(filepath).endswith((".gitkeep", ".gitignore", "SKILL.md")):
                continue
            
            issues = scan_file(filepath)
            for issue in issues:
                all_issues.append(f"{filepath.relative_to(directory)}: {issue}")
    
    return all_issues


def main():
    print("Auditing for secrets, local paths, and cache state...\n")
    
    issues = scan_directory(VAULT_ROOT)
    
    if issues:
        print(f"Found {len(issues)} issue(s):\n")
        for issue in issues:
            print(f"  ✗ {issue}\n")
        print("\n⚠ Audit failed. Fix issues before committing.")
        sys.exit(1)
    else:
        print("✓ Audit passed! No secrets or sensitive data detected.")
        sys.exit(0)


if __name__ == "__main__":
    main()
