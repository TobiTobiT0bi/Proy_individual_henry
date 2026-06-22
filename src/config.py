import os
import colorlog
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("MODEL")

def setup_logger():
    handler = colorlog.StreamHandler()
    handler.setFormatter(colorlog.ColoredFormatter(
        '%(log_color)s[(%levelname)]s %(asctime)s - %(message)s',
        datefmt='$H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red.bg_white',
        }
    ))

    logger = colorlog.getLogger('assistant')
    logger.addHandler(handler)
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))
    return logger

logger = setup_logger()

if not os.getenv("OPENAI_API_KEY"):
    logger.warning("OPENAI_API_KEY no detectada. Las llamadas al LLM fallarán si no configuras el archivo .env.")
    