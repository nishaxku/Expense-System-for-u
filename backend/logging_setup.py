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

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Save logs in file
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Show logs in Render console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger