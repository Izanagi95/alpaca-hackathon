"""Prints 'true' or 'false' to stdout depending on whether the market is
currently open, per Alpaca's clock. Used by the GitHub Actions workflow to
skip a scheduled run entirely (no scan, no monitoring, no wasted API calls)
outside market hours, instead of guessing weekday/holiday rules locally.
"""

from __future__ import annotations

import sys
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_ROOT = Path(__file__).parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.alpaca.client import AlpacaClients
from app.config.settings import Settings

_NY_TZ = ZoneInfo("America/New_York")
_MARKET_OPEN = time(9, 30)
_MARKET_CLOSE = time(16, 0)


def main() -> int:
    now_ny = datetime.now(_NY_TZ)
    if now_ny.weekday() >= 5 or not (_MARKET_OPEN <= now_ny.time() < _MARKET_CLOSE):
        print("false")
        return 0

    settings = Settings.from_env()
    settings.require_paper_mode()
    settings.require_credentials()
    clients = AlpacaClients(settings)
    clock = clients.trading.get_clock()
    print("true" if clock.is_open else "false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
