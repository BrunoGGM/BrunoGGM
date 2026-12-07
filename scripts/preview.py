"""Run from the repository root after editing README.md."""
from pathlib import Path
import re,html
s=Path('README.md').read_text()
s=re.sub(r'```ts\n(.*?)\n```',lambda m:'<pre><code>'+html.escape(m[1])+'</code></pre>',s,flags=re.S)
s=s.replace('src="assets/','src="../assets/')
Path('preview/index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bruno.OS</title><link rel="stylesheet" href="desktop.css"><main>'+s+'</main></html>')
