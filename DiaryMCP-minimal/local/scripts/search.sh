#!/usr/bin/env bash
# DiaryMCP Semantic Search CLI

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DIARY_DIR="$PROJECT_ROOT/.diary"

# Carregar paths do DiaryMCP
if [[ -f "$DIARY_DIR/config/paths.sh" ]]; then
  source "$DIARY_DIR/config/paths.sh"
fi

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
GRAY='\033[0;90m'
NC='\033[0m' # No Color

print_header() {
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${BLUE}  DiaryMCP Semantic Search${NC}"
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
}

print_usage() {
    cat << EOF

Usage: $0 [OPTIONS] [QUERY]

Commands:
  $0 "your search query"          Search for entries
  $0 --index                       Index all diary entries
  $0 --stats                       Show index statistics
  $0 --recent [N]                  Show N recent entries (default: 10)
  $0 --help                        Show this help

Options:
  --top-k N                        Number of results to return (default: 10)
  --branch BRANCH                  Filter by git branch
  --min-files N                    Minimum number of changed files

Examples:
  $0 "authentication bug JWT"
  $0 --top-k 5 "performance optimization"
  $0 --branch main "refactoring"
  $0 --recent 20
  $0 --index

EOF
}

# Check dependencies
check_dependencies() {
    if ! python3 -c "import sentence_transformers, faiss" 2>/dev/null; then
        echo -e "${YELLOW}⚠️  Search dependencies not installed${NC}"
        echo ""
        echo "Installing sentence-transformers and faiss-cpu..."
        pip install sentence-transformers faiss-cpu
        echo ""
        echo -e "${GREEN}✓${NC} Dependencies installed"
    fi
}

# Index all entries
do_index() {
    print_header
    echo ""
    echo -e "${CYAN}📚 Indexing all diary entries...${NC}"
    echo ""

    check_dependencies

    python3 << 'PYEOF'
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from local.search.indexer import EntryIndexer
from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    indexer = EntryIndexer(Path.cwd() / ".diary")
    count = indexer.index_all(force=False)
    stats = indexer.get_stats()

    print(f"\n✓ Indexing complete!")
    print(f"  • New entries indexed: {count}")
    print(f"  • Total entries: {stats['total_entries']}")
    if stats.get('earliest_entry'):
        print(f"  • Date range: {stats['earliest_entry']} to {stats['latest_entry']}")
    print()

except Exception as exc:
    logger.error("Indexing failed: %s", exc, exc_info=True)
    print(f"\n✗ Indexing failed: {exc}")
    sys.exit(1)
PYEOF
}

# Show statistics
do_stats() {
    print_header
    echo ""

    python3 << 'PYEOF'
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from local.search.indexer import EntryIndexer

try:
    indexer = EntryIndexer(Path.cwd() / ".diary")
    stats = indexer.get_stats()

    print("📊 Index Statistics:")
    print(f"  • Total entries: {stats['total_entries']}")
    if stats.get('earliest_entry'):
        print(f"  • Earliest: {stats['earliest_entry']}")
        print(f"  • Latest: {stats['latest_entry']}")
    print(f"  • Index: {stats['index_path']}")
    print(f"  • Database: {stats['db_path']}")
    print()

except Exception as exc:
    print(f"✗ Failed to get stats: {exc}")
    sys.exit(1)
PYEOF
}

# Show recent entries
do_recent() {
    local limit=${1:-10}

    print_header
    echo ""
    echo -e "${CYAN}📅 Recent Entries (last $limit):${NC}"
    echo ""

    python3 << PYEOF
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from local.search.searcher import EntrySearcher

try:
    searcher = EntrySearcher(Path.cwd() / ".diary")
    results = searcher.get_recent_entries(limit=$limit)

    for i, entry in enumerate(results, 1):
        print(f"{i}. [{entry['timestamp']}]")
        if entry['message']:
            print(f"   {entry['message']}")
        print(f"   Branch: {entry['branch'] or 'N/A'} | Files: {entry['files_changed']}")
        print(f"   ID: {entry['entry_id']}")
        print()

except FileNotFoundError:
    print("✗ No index found. Run with --index first.")
    sys.exit(1)
except Exception as exc:
    print(f"✗ Failed to get recent entries: {exc}")
    sys.exit(1)
PYEOF
}

# Search entries
do_search() {
    local query="$1"
    local top_k="${2:-10}"
    local branch="${3:-}"
    local min_files="${4:-}"

    print_header
    echo ""
    echo -e "${CYAN}🔍 Searching for:${NC} \"$query\""
    echo ""

    check_dependencies

    python3 << PYEOF
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from local.search.searcher import EntrySearcher

try:
    searcher = EntrySearcher(Path.cwd() / ".diary")

    # Build filters
    filters = {}
    if "$branch":
        filters["branch"] = "$branch"
    if "$min_files":
        filters["min_files"] = int("$min_files")

    results = searcher.search("$query", top_k=$top_k, filters=filters or None)

    if not results:
        print("No results found.")
        sys.exit(0)

    print(f"Found {len(results)} results:\n")

    for i, entry in enumerate(results, 1):
        score_pct = entry['similarity_score'] * 100
        print(f"{i}. [{entry['timestamp']}] (similarity: {score_pct:.1f}%)")

        if entry['message']:
            print(f"   📝 {entry['message']}")

        print(f"   🌿 {entry['branch'] or 'N/A'} | 📄 {entry['files_changed']} files")

        if entry.get('commit_hash'):
            print(f"   🔗 {entry['commit_hash'][:8]}")

        # Show preview
        preview = entry.get('preview', '')
        if preview:
            preview_short = preview[:150] + "..." if len(preview) > 150 else preview
            print(f"   💬 {preview_short}")

        print(f"   📁 {entry['file_path']}")
        print()

except FileNotFoundError:
    print("✗ No index found. Run with --index first:")
    print("  .diary/search.sh --index")
    sys.exit(1)
except Exception as exc:
    print(f"✗ Search failed: {exc}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
PYEOF
}

# Parse arguments
TOP_K=10
BRANCH=""
MIN_FILES=""
ACTION=""
QUERY=""
RECENT_N=10

while [[ $# -gt 0 ]]; do
    case $1 in
        --index)
            ACTION="index"
            shift
            ;;
        --stats)
            ACTION="stats"
            shift
            ;;
        --recent)
            ACTION="recent"
            shift
            if [[ $# -gt 0 ]] && [[ "$1" =~ ^[0-9]+$ ]]; then
                RECENT_N=$1
                shift
            fi
            ;;
        --top-k)
            TOP_K="$2"
            shift 2
            ;;
        --branch)
            BRANCH="$2"
            shift 2
            ;;
        --min-files)
            MIN_FILES="$2"
            shift 2
            ;;
        --help|-h)
            print_usage
            exit 0
            ;;
        *)
            if [[ -z "$QUERY" ]]; then
                QUERY="$1"
                ACTION="search"
            else
                QUERY="$QUERY $1"
            fi
            shift
            ;;
    esac
done

# Execute action
case "$ACTION" in
    index)
        do_index
        ;;
    stats)
        do_stats
        ;;
    recent)
        do_recent "$RECENT_N"
        ;;
    search)
        if [[ -z "$QUERY" ]]; then
            echo "Error: No search query provided"
            print_usage
            exit 1
        fi
        do_search "$QUERY" "$TOP_K" "$BRANCH" "$MIN_FILES"
        ;;
    *)
        print_usage
        exit 1
        ;;
esac
