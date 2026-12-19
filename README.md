# [jlelia.net](https://jlelia.net)
## Overview
This repo contains all of the front-end code present on my website. I self-host a personal/professional website using a miniature computer called a Raspberry Pi. I use Nginx as the web server.

## Implementation
All of the content on the site is static. I use HTML with a unified [CSS style sheet](styles.css) to avoid in-line CSS and to follow DRY principles.

Shared HTML partials (such as the site header in [partials/header.html](partials/header.html)) are included into each page using `<!-- include:header -->` and expanded at build time by [scripts/build.py](scripts/build.py) into `_site/`. To build and preview locally:

```bash
python3 scripts/build.py
python3 -m http.server -d _site 8000
```

I used to write the code through SSH CLI as a practice exercise in bash, but now I use GitHub Actions to build `_site/` and automate updates whenever I push to this repo via a [runner workflow](.github/workflows/deploy-to-pi-selfhosted.yml).

I try to follow good security practices, so if you find anything that could be exploited (against my server or my visitors), please let me know!
