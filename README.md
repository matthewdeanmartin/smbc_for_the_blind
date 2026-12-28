# SMBC for the Blind

Text versions of Zach Weinersmith’s *Saturday Morning Breakfast Cereal* comics
for screen readers. Each script includes the bonus panel and hover text when
available. The picture description and joke explanation have their own page.

## Run locally

Install [uv](https://docs.astral.sh/uv/) and run `make web-serve`. Open
<http://localhost:8080>. The repository includes the comic index and transcripts
needed to build the site. No API key, comic images or scraper checkout is required.

| Command | Purpose |
| --- | --- |
| `make web-gen` | Generate the static site in `blind_smbc/dist/` |
| `make check` | Run lint, type checks and tests |
| `make web-css` | Recompile the stylesheet after editing Sass (requires Node) |

See the [website guide](docs/website.md) for accessibility, site data and
manual GitHub Pages deployment. The [scraper](https://github.com/matthewdeanmartin/smbc_scraper)
collects and transcribes the comics separately.
