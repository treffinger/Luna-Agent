import logging

logger = logging.getLogger("agent_runtime")
logger.setLevel(logging.INFO)
logger.propagate = False

_handler = logging.StreamHandler()
_handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s"))
logger.addHandler(_handler)
