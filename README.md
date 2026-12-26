# HpvHonoursProject

This site was created as a piece of a group project. We were given a CPE Project where we had to select a cause/issue of our choice.

## Reproduce the site locally

This is a static HTML/CSS site. No package manager, build step, API credentials, or database is required. Install Python 3.10 or later for the local preview and the optional offline asset check.

```sh
git clone https://github.com/SiyabongaHlubi/HpvHonoursProject.git
cd HpvHonoursProject
python3 -B verify_static.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open <http://127.0.0.1:8000/> in a browser. Press Ctrl+C in the terminal to stop the preview. On Windows, use `py -3` if `python3` is unavailable.

## Repository layout

- `index.html`: the page.
- `styles.css`: page styling.
- `cansa.png`, `UNICEF.svg`, `cdc.svg`, `DOH.png`, and `ig.svg`: existing local assets referenced by the page.
- `verify_static.py`: dependency-free check that local HTML and CSS references resolve to files in the checkout. It catches missing files, case mismatches, and paths outside the repository.

The offline checker does not visit external links, test visual appearance or accessibility, or verify the accuracy of the educational content. External websites may require internet access when opened by a visitor. No medical guidance is revised here.

## Attribution

This remains a group project. Existing third-party logos and other materials are not relicensed by this README; their respective rights and permissions still apply.
