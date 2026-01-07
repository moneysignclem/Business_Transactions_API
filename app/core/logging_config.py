import logging
import sys
from typing import Optional


def configure_logging(level: Optional[str] = None) -> None:
    """Configure application-wide logging."""
    logging.basicConfig(
        level=getattr(logging, (level or "INFO").upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )

