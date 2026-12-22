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

# Run wiki_tool.py checks
python3 "$VAULT_ROOT/scripts/wiki_tool.py" build
python3 "$VAULT_ROOT/scripts/wiki_tool.py" lint
python3 "$VAULT_ROOT/scripts/wiki_tool.py" source-lint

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
