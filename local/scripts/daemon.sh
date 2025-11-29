#!/bin/bash
# DiaryMCP Auto-Capture Daemon Control Script

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
DAEMON_PID_FILE=".diary/daemon.pid"
DAEMON_LOG_FILE=".diary/logs/daemon.log"

# Carregar paths do DiaryMCP
if [[ -f "$PROJECT_ROOT/.diary/config/paths.sh" ]]; then
  source "$PROJECT_ROOT/.diary/config/paths.sh"
fi

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

start_daemon() {
    # Check if already running
    if [ -f "$DAEMON_PID_FILE" ]; then
        PID=$(cat "$DAEMON_PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            print_warning "Daemon already running (PID: $PID)"
            return 1
        else
            rm "$DAEMON_PID_FILE"
        fi
    fi

    # Ensure log directory exists
    mkdir -p .diary/logs

    # Start daemon in background
    python3 << 'PYEOF' >> "$DAEMON_LOG_FILE" 2>&1 &
import sys
import time
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path.cwd()))

from local.daemon import start_daemon
from shared.utils.logging import get_logger

logger = get_logger(__name__)

try:
    logger.info("Starting DiaryMCP daemon...")
    observer = start_daemon(Path.cwd())

    # Save PID
    with open('.diary/daemon.pid', 'w') as f:
        import os
        f.write(str(os.getpid()))

    logger.info("Daemon running. Watching for file changes...")

    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Daemon interrupted by user")
        observer.stop()
        observer.join()

except Exception as exc:
    logger.error("Daemon failed: %s", exc, exc_info=True)
    sys.exit(1)
PYEOF

    DAEMON_PID=$!

    # Wait a bit to see if it started successfully
    sleep 2

    if ps -p "$DAEMON_PID" > /dev/null 2>&1; then
        print_status "DiaryMCP daemon started (PID: $DAEMON_PID)"
        echo "📝 Logs: $DAEMON_LOG_FILE"
    else
        print_error "Failed to start daemon. Check logs: $DAEMON_LOG_FILE"
        return 1
    fi
}

stop_daemon() {
    if [ ! -f "$DAEMON_PID_FILE" ]; then
        print_warning "Daemon not running (no PID file)"
        return 1
    fi

    PID=$(cat "$DAEMON_PID_FILE")

    if ! ps -p "$PID" > /dev/null 2>&1; then
        print_warning "Daemon not running (stale PID file)"
        rm "$DAEMON_PID_FILE"
        return 1
    fi

    # Send SIGTERM
    kill "$PID" 2>/dev/null

    # Wait for graceful shutdown
    for i in {1..10}; do
        if ! ps -p "$PID" > /dev/null 2>&1; then
            rm "$DAEMON_PID_FILE"
            print_status "Daemon stopped successfully"
            return 0
        fi
        sleep 0.5
    done

    # Force kill if still running
    kill -9 "$PID" 2>/dev/null
    rm "$DAEMON_PID_FILE"
    print_warning "Daemon force-killed"
}

status_daemon() {
    if [ ! -f "$DAEMON_PID_FILE" ]; then
        echo "❌ Daemon is not running"
        return 1
    fi

    PID=$(cat "$DAEMON_PID_FILE")

    if ps -p "$PID" > /dev/null 2>&1; then
        echo "✅ Daemon is running (PID: $PID)"

        # Show recent activity
        if [ -f "$DAEMON_LOG_FILE" ]; then
            echo ""
            echo "Recent activity:"
            tail -n 5 "$DAEMON_LOG_FILE"
        fi
    else
        echo "❌ Daemon is not running (stale PID file)"
        rm "$DAEMON_PID_FILE"
        return 1
    fi
}

restart_daemon() {
    echo "Restarting daemon..."
    stop_daemon
    sleep 1
    start_daemon
}

# Main
case "$1" in
    start)
        start_daemon
        ;;
    stop)
        stop_daemon
        ;;
    restart)
        restart_daemon
        ;;
    status)
        status_daemon
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status}"
        echo ""
        echo "Commands:"
        echo "  start   - Start the auto-capture daemon"
        echo "  stop    - Stop the daemon"
        echo "  restart - Restart the daemon"
        echo "  status  - Check daemon status"
        exit 1
        ;;
esac
