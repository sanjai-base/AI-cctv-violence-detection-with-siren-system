import logging
import os
import datetime

def setup_logger(config):
    log_level_str = config['system'].get('log_level', 'INFO').upper()
    log_level = getattr(logging, log_level_str, logging.INFO)
    
    log_dir = config['system'].get('log_dir', 'logs')
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_dir, f"system_{date_str}.log")

    logger = logging.getLogger("CCTV_AI")
    logger.setLevel(log_level)
    
    if logger.handlers:
        logger.handlers.clear()

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    fh = logging.FileHandler(log_file)
    fh.setLevel(log_level)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    ch = logging.StreamHandler()
    ch.setLevel(log_level)
    ch.setFormatter(formatter)
    logger.addHandler(ch)

    return logger

def log_event(logger, event_type, details, risk_score=None):
    msg = f"Event: {event_type} | Details: {details}"
    if risk_score is not None:
        msg += f" | Risk Score: {risk_score:.2f}"
    
    if event_type == "HIGH_RISK":
        logger.warning(msg)
    elif event_type == "ALERT_TRIGGERED":
        logger.critical(msg)
    else:
        logger.info(msg)
