import os
import colorlog
import logging
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("MODEL")

def setup_logger():
    handler = colorlog.StreamHandler()
    handler.setFormatter(colorlog.ColoredFormatter(
        '{log_color}[{levelname}] {asctime} - {message}',
        datefmt='%H:%M:%S',
        style='{',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    ))

    logger = colorlog.getLogger('assistant')
    logger.addHandler(handler)
    logger.propagate = False
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
    return logger

logger = setup_logger()

logging.getLogger("openai").setLevel(logging.WARNING)
logging.getLogger("langchain").setLevel(logging.WARNING)

if not os.getenv("OPENAI_API_KEY"):
    logger.warning("OPENAI_API_KEY no detectada. Las llamadas al LLM fallarán si no configuras el archivo .env.")
    