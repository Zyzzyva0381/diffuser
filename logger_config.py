import logging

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
        with open(".git/HEAD", "r") as head_file:
            ref_line = head_file.readline().strip()

        if ref_line.startswith("ref:"):
            branch_name = ref_line.split("/")[-1]

            commit_hash_path = f".git/refs/heads/{branch_name}"
            with open(commit_hash_path, "r") as commit_file:
                commit_hash = commit_file.readline().strip()
            return commit_hash
        else:
            return "Unknown"

    except Exception as e:
        logging.warning(e)


def start():
    logging.info(f"\n-----------------------")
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
