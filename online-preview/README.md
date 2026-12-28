# Online preview snapshot

Downloaded from https://lumiereaustralia.com.au/ on 2026-12-29.
This directory contains the public static pages and their local assets.
Cloudflare email-protection wrappers were removed for local use.

Serve from this directory to preserve root-relative URLs:

```bash
python3 -m http.server 8766 --directory online-preview
```

Open http://127.0.0.1:8766/zh/ in your browser.
The editable site source remains in src/ and build.py.
