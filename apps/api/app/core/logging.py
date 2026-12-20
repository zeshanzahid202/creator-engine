import logging
import sys

from engines.security.guards import redact_secrets


class _SecretRedactionFilter(logging.Filter):
    """Automatically scrub API tokens, query secrets, and credentials from log messages."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_secrets(record.msg)
        else:
            record.msg = redact_secrets(str(record.msg))
        if record.args:
            if isinstance(record.args, tuple):
                record.args = tuple(redact_secrets(a) if isinstance(a, str) else a for a in record.args)
            elif isinstance(record.args, dict):
                record.args = {
                    k: redact_secrets(v) if isinstance(v, str) else v
                    for k, v in record.args.items()
                }
        return True


def setup_logger():
    log_format = "%(asctime)s | %(levelname)-8s | %(name)s : %(message)s"
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    redactor = _SecretRedactionFilter()
    root_logger = logging.getLogger()
    for handler in root_logger.handlers:
        handler.addFilter(redactor)
    logger = logging.getLogger("unierax")
    logger.setLevel(logging.INFO)
    logger.addFilter(redactor)
    return logger


logger = setup_logger()
