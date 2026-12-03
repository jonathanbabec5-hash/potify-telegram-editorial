from pathlib import Path
from hashlib import sha256
import argparse
import unicodedata

def fingerprint(text):
    normalized = ' '.join(unicodedata.normalize('NFC', text).split())
    if not normalized:
        raise ValueError('Empty draft')
    return sha256(normalized.encode('utf-8')).hexdigest()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Fingerprint an offline draft or compare two drafts.')
    parser.add_argument('draft', type=Path)
    parser.add_argument('other', type=Path, nargs='?')
    args = parser.parse_args()
    try:
        first = fingerprint(args.draft.read_text(encoding='utf-8'))
        if args.other is None:
            print(first)
        else:
            second = fingerprint(args.other.read_text(encoding='utf-8'))
            print('Same text' if first == second else 'Changed text')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')
