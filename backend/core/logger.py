"""
Centralized application logger.
"""

import logging

from backend.core.settings import settings


logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(settings.PROJECT_NAME)
