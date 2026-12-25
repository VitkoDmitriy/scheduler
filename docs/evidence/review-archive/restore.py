"""Read archived inputs and verify each logical file. Optionally restore a fresh scratch tree."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import tarfile

home = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('repository', type=Path)
parser.add_argument('--restore', type=Path, help='a new directory outside the repository')
args = parser.parse_args()
repo = args.repository.resolve(strict=True)
dest = args.restore.resolve() if args.restore else None
if dest:
    if any(base == dest or base in dest.parents for base in (repo, home)):
        parser.error('Choose a new directory outside both trees')
    dest.mkdir(parents=True, exist_ok=False)


def below(root, name):
    path = (root / name).resolve()
    if root not in path.parents:
        raise ValueError(name)
    return path


groups = defaultdict(lambda: defaultdict(list))
expected = set()
with (home / 'CONTENTS.tsv').open(encoding='utf8') as f:
    for row in csv.DictReader(f, delimiter='\t'):
        filename, _, member = row['source'].partition('!')
        if row['original'] in expected:
            raise ValueError(row['original'])
        expected.add(row['original'])
        groups[filename][member].append(row)


def check(rows, data):
    digest = sha256(data).hexdigest()
    for row in rows:
        name = row['original']
        if row['sha256'] != digest or int(row['bytes']) != len(data):
            raise ValueError(name)
        if dest:
            path = below(dest, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(data)
            path.chmod(0o755 if row['mode'] == 'x' else 0o644)
        expected.remove(name)


count = len(expected)
for name, members in groups.items():
    if name == '-':
        check(members.pop(''), b'')
        continue
    f = below(repo, name[2:]) if name.startswith('@/') else below(home, name)
    if '' in members:
        check(members.pop(''), f.read_bytes())
    if members:
        with tarfile.open(f, 'r|gz') as bundle:
            for entry in bundle:
                if entry.name in members and entry.isfile():
                    check(members.pop(entry.name), bundle.extractfile(entry).read())
    if members:
        raise ValueError((name, list(members)[:4]))
if expected:
    raise ValueError(sorted(expected)[:5])
print('Verified', count, 'historical files' + (f' in {dest}' if dest else ''))
