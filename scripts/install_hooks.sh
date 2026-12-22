#!/bin/bash
# Install git hooks for LLM Wiki
# Run: bash install_hooks.sh

VAULT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GITHOOKS_DIR="$VAULT_ROOT/.githooks"
PRE_COMMIT="$GITHOOKS_DIR/pre-commit"

# Create hooks directory
mkdir -p "$GITHOOKS_DIR"

# Create pre-commit hook
cat > "$PRE_COMMIT" << 'EOF'
#!/usr/bin/env bash
# LLM Wiki Pre-commit Hook
# Runs build, lint, and source-lint before committing

set -e

echo "Running pre-commit checks..."

VAULT_ROOT="$(git rev-parse --show-toplevel)"

# Use python3, or python if python3 isn't available. Run each one rather than
# just looking it up: on Windows, python3 can be a Store shortcut that only fails.
if python3 -c "" >/dev/null 2>&1; then
    PYTHON=python3
elif python -c "" >/dev/null 2>&1; then
    PYTHON=python
else
    echo "ERROR: pre-commit needs Python, but neither python3 nor python works." >&2
    exit 1
fi

# Run wiki_tool.py checks
"$PYTHON" "$VAULT_ROOT/scripts/wiki_tool.py" build
"$PYTHON" "$VAULT_ROOT/scripts/wiki_tool.py" lint
"$PYTHON" "$VAULT_ROOT/scripts/wiki_tool.py" source-lint

echo "✓ Pre-commit checks passed!"
EOF

# Make executable
chmod +x "$PRE_COMMIT"

echo "✓ Git hooks installed at $GITHOOKS_DIR"
echo ""
echo "To activate hooks, run:"
echo "  git config core.hooksPath .githooks"
echo ""
echo "Or place .githooks in your Git repo root."
