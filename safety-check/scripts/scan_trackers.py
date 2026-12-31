"""Read-only: find cached Sift tracking requests. Prints field names, never values."""
import glob, os, re
from collections import defaultdict
from urllib.parse import urlsplit, parse_qsl
home = os.path.expanduser('~')
HOSTS = ('s-cdn.anthropic.com', 'hexagon-analytics.com', 'cdn.sift.com', 'cdn.siftscience.com')
BASES = [home + '/.config/Claude/Cache/Cache_Data', home + '/.config/Claude/Partitions/*/Cache/Cache_Data']
BASES += [f'{home}/.cache/{b}/*/Cache/Cache_Data' for b in
          ('google-chrome', 'chromium', 'microsoft-edge', 'vivaldi', 'BraveSoftware/Brave-Browser')]
seen, n = defaultdict(lambda: [0, set()]), 0
for base in BASES:
    for d in glob.glob(base):
        for f in glob.glob(d + '/*_0'):
            try:
                with open(f, 'rb') as fh:
                    head = fh.read(24); key = fh.read(int.from_bytes(head[12:16], 'little')).decode('latin1')
            except OSError:
                continue
            n += 1
            m = re.search(r'https?://\S+$', key)
            if not m: continue
            u = urlsplit(m.group())
            host = next((h for h in HOSTS if u.netloc == h or f'/{h}/' in u.path), None)
            if host:
                e = seen[(d.replace(home, '~'), u.netloc, host)]
                e[0] += 1; e[1] |= {k for k, _ in parse_qsl(u.query)}
print(f'Checked {n} cache entries')
NAMES = {'ui': 'account ID', 't': 'page title', 'u': 'page URL', 'rf': 'previous page URL', 'ua': 'browser', 'sw': 'screen size'}
for (d, site, host), (c, keys) in seen.items():
    print(f'- {site} -> {host}: {c} cached files in {d}\n    fields sent: {", ".join(v for k, v in NAMES.items() if k in keys) or "none (script only)"}')
if not seen: print('No Sift requests found in these caches')
print('Not checked: Firefox, Snap/Flatpak browsers, other trackers, and requests no longer in the cache')
