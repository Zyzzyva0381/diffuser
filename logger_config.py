import logging
import subprocess

filename = 'app.log'

class MPhLoggerFilter(logging.Filter):
    def filter(self, record):
        return record.name != "mph"

logging.basicConfig(
    level=logging.INFO,  # debugs are muted
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler(filename),
        logging.StreamHandler()
    ]
)

def get_git_commit_hash():
    try:
        commit_hash = subprocess.check_output(["git", "rev-parse", "HEAD"]).strip().decode()
        return commit_hash
    except subprocess.CalledProcessError:
        return "Unknown"


def start():
    logging.info(f"Start triggered, commit hash is {get_git_commit_hash()}")


def debug(*args, **kwargs):
    logging.debug(*args, **kwargs)


def info(*args, **kwargs):
    logging.info(*args, **kwargs)


def warning(*args, **kwargs):
    logging.warning(*args, **kwargs)


def critical(*args, **kwargs):
    logging.critical(*args, **kwargs)

def pray_for_no_bugs():
    pass


if __name__ == '__main__':
    with open(filename, 'w') as f:
        pass
