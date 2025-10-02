import logging

logger = logging.getLogger(__name__)
file_handler = logging.FileHandler("app.log", mode="a", encoding="utf-8")
logger.addHandler(file_handler)