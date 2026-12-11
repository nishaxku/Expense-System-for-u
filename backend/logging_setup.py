
import logging
import os

def setup_logger(name, log_file="server.log", level=logging.DEBUG):

    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Prevent duplicate log messages
    if logger.handlers:
        return logger

    # Create log directory if required
    log_dir = os.path.dirname(log_file)

    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    file_handler = logging.FileHandler(log_file, encoding="utf-8")

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger
