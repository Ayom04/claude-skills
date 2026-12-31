"""Read-only scan of a git repo for PolinRider signs. Usage: python3 -I scan_repo.py REPO"""
import os, re, subprocess, sys
from collections import defaultdict

if len(sys.argv) != 2:
    sys.exit(__doc__)
repo = os.path.abspath(sys.argv[1])
ENV = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1',
           GIT_SSH_COMMAND='ssh -o BatchMode=yes -o ConnectTimeout=10')
GIT = ['git', '-c', 'core.fsmonitor=false', '-C', repo]
MAX = 30 * 1024 * 1024
MARK = re.compile(rb"global\.i\s*=(?!=)|global\[\s*['\"]!['\"]\s*\]|_\$_1e42")
PAD = re.compile(rb'[ \t]{100,}[^\s]')
RUNON = re.compile(rb'"runOn"\s*:\s*"folderOpen"')
BATS = ('temp_auto_push.bat', 'temp_interactive_push.bat')
BATRE = re.compile(rb'temp_(?:auto|interactive)_push\.bat')
FONT = ('.woff2', '.woff', '.ttf')
MAGIC = (b'wOF2', b'wOFF', b'\0\1\0\0', b'OTTO', b'true', b'ttcf')

def git(*a, timeout=120):
    return subprocess.run(GIT + list(a), capture_output=True, env=ENV, timeout=timeout)

def is_text(b):
    return b'\0' not in b[:8192]

def show(b):
    return re.sub(r'[^ -~]', '.', re.sub(rb'[ \t]{20,}', b' <long gap> ', b).decode('latin1'))[:140]

def check(path, data, pad=True):
    """Return [(check, line, snippet)]"""
    out, low = [], path.lower()
    def add(kind, rx):
        for i, m in enumerate(rx.finditer(data)):
            if i == 20:
                out.append((kind, 0, 'more matches not listed')); break
            start = data.rfind(b'\n', 0, m.start()) + 1
            out.append((kind, data.count(b'\n', 0, m.start()) + 1,
                        show(data[max(start, m.start() - 40):m.end() + 80].split(b'\n')[0])))
    if low.endswith(('.vscode/tasks.json', '.code-workspace')):
        add('1 auto-run task', RUNON)
    if low.endswith(FONT) and data:
        if data.startswith(b'version https://git-lfs'):
            skipped.add(f'{path}: Git LFS pointer, real font not checked')
        elif is_text(data):
            out.append(('2 font holds text', 1, show(data[:120])))
        elif not data.startswith(MAGIC):
            out.append(('2 font has wrong header', 1, show(data[:40])))
    if pad and is_text(data):
        add('3 code after 100+ spaces', PAD)
    if os.path.basename(low) in BATS:
        out.append(('4 auto-push bat file', 1, path))
    add('4 auto-push bat name', BATRE)
    add('5 malware string', MARK)
    return out

skipped, found = set(), defaultdict(set)
if git('rev-parse', '--git-dir').returncode:
    sys.exit(f'Not a readable git repo: {repo}')

# Branch tips, plus stashes and detached HEAD
refs = [l.split() for l in git('for-each-ref', '--format=%(refname) %(objectname)',
        'refs/heads', 'refs/remotes', 'refs/stash').stdout.decode().splitlines()]
refs = [(r, s) for r, s in refs if not r.endswith('/HEAD')]
head = git('rev-parse', 'HEAD').stdout.decode().strip()
if head and head not in [s for _, s in refs]:
    refs.append(('HEAD (detached)', head))
blobs, trees = defaultdict(lambda: defaultdict(set)), {}
for name, sha in refs:
    if sha not in trees:
        r = git('ls-tree', '-r', '-z', sha)
        if r.returncode:
            skipped.add(f'{name}: could not list files'); continue
        trees[sha] = [e for e in r.stdout.split(b'\0') if e]
    for e in trees[sha]:
        meta, path = e.split(b'\t', 1)
        _, kind, obj = meta.split()
        path = path.decode('utf8', 'replace')
        if kind == b'commit':
            skipped.add(f'{path}: submodule, not checked')
        else:
            blobs[obj][path].add(name)

p = subprocess.Popen(GIT + ['cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=ENV)
for obj, paths in blobs.items():
    p.stdin.write(obj + b'\n'); p.stdin.flush()
    h = p.stdout.readline().split()
    if len(h) != 3:
        skipped.update(f'{x}: object missing locally' for x in paths); continue
    data = p.stdout.read(int(h[2])); p.stdout.read(1)
    for path, names in paths.items():
        if len(data) > MAX:
            skipped.add(f'{path}: over 30 MB'); continue
        for hit in check(path, data):
            found[(path,) + hit] |= names
p.stdin.close(); p.wait()

# Working folder, including untracked and ignored files. Symlinks are not followed.
count = 0
def walk_error(e):
    skipped.add(f'{e.filename}: {e.strerror}')
for root, dirs, files in os.walk(repo, onerror=walk_error):
    dirs[:] = [d for d in dirs if d != '.git']
    for f in files:
        full = os.path.join(root, f); rel = os.path.relpath(full, repo)
        if os.path.islink(full) or not os.path.isfile(full):
            continue
        try:
            if os.path.getsize(full) > MAX:
                skipped.add(f'{rel}: over 30 MB'); continue
            data = open(full, 'rb').read()
        except OSError as e:
            skipped.add(f'{rel}: {e.strerror}'); continue
        count += 1
        for hit in check(rel, data, pad='node_modules' not in rel.split(os.sep)):
            found[(rel,) + hit].add('WORKING FOLDER')

print(f'Checked {len(refs)} refs, {len(blobs)} unique committed files, {count} working-folder files')
print('Refs:', ', '.join(r.replace('refs/heads/', '').replace('refs/remotes/', '') for r, _ in refs))
print(f'\n== Matches: {len(found)} ==')
for (path, kind, line, snip), names in sorted(found.items(), key=lambda x: (x[0][1], x[0][0], x[0][2])):
    names = sorted(n.replace('refs/heads/', '').replace('refs/remotes/', '') for n in names)
    print(f'[{kind}] {path}:{line}\n    on: {", ".join(names)}\n    text: {snip}')

# Is the local copy of the remote branches current? ls-remote reads only.
local = dict(refs)
for remote in git('remote').stdout.decode().split():
    try:
        r = git('ls-remote', '--heads', remote, timeout=30)
        ok = r.returncode == 0
    except subprocess.TimeoutExpired:
        ok = False
    if not ok:
        skipped.add(f'remote {remote}: could not reach it, local copies may be old'); continue
    live = set()
    for l in r.stdout.decode().splitlines():
        sha, ref = l.split('\t'); b = ref.replace('refs/heads/', '', 1)
        live.add(b)
        have = local.get(f'refs/remotes/{remote}/{b}')
        if have != sha and sha not in trees:
            skipped.add(f'{remote}/{b}: ' + ('newer commits on the server not downloaded' if have else 'branch not downloaded'))
    print(f'\nRemote {remote}: {len(live)} live branches compared')
if git('rev-parse', '--is-shallow-repository').stdout.strip() == b'true':
    skipped.add('shallow clone')
print('\n== Could not check ==')
print('- Older commits: only the latest version of each branch is scanned')
if any('node_modules' in d for d in os.listdir(repo)):
    print('- node_modules: hidden-whitespace check is skipped there; other checks run')
for s in sorted(skipped)[:100]:
    print('-', s)
if len(skipped) > 100:
    print(f'- ...and {len(skipped) - 100} more')
