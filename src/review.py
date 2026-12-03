from pathlib import Path
from hashlib import sha256
import sys
import unicodedata

def fingerprint(text):
    normalized = ' '.join(unicodedata.normalize('NFC', text).split())
    if not normalized:
        raise ValueError('Empty draft')
    return sha256(normalized.encode('utf-8')).hexdigest()

def fingerprint_file(path):
    try:
        return fingerprint(path.read_text(encoding='utf-8'))
    except OSError as error:
        raise SystemExit(str(error)) from error
    except ValueError as error:
        raise SystemExit(f'{path}: {error}') from error


if __name__ == '__main__':
    drafts = [Path(arg) for arg in sys.argv[1:]]
    if len(drafts) not in (1, 2):
        raise SystemExit('Usage: review.py DRAFT [OTHER_DRAFT]')
    first = fingerprint_file(drafts[0])
    if len(drafts) == 1:
        print(first)
    else:
        print('Same text' if first == fingerprint_file(drafts[1]) else 'Changed text')
