import logging

filename = 'app.log'

logging.basicConfig(
    level=logging.INFO,  # debugs are muted
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(filename),
        logging.StreamHandler()
    ]
)


def debug(*args, **kwargs):
    logging.debug(*args, **kwargs)


def info(*args, **kwargs):
    logging.info(*args, **kwargs)


def warning(*args, **kwargs):
    logging.warning(*args, **kwargs)


def critical(*args, **kwargs):
    logging.critical(*args, **kwargs)


if __name__ == '__main__':
    with open(filename, 'w') as f:
        pass
