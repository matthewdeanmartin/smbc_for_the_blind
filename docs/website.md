# Website

`make web-serve` builds SMBC for the Blind and serves it at <http://localhost:8080>.
The generator is `blind_smbc/generator.py`; the output is plain files in
`blind_smbc/dist/`.

## Principles

- **Reading order first.** The home page and individual comics keep the script,
  bonus panel and hover text together. A separate page describes the pictures and
  explains the joke. Return links focus the comic navigation or the home page’s
  recent comics so listeners can continue without repeating the script.
- **Nothing hidden.** No accordions or tabs. Each part has a heading to jump to or past.
- **No JavaScript on comic pages.** Only search uses it, and without it the search form
  goes to DuckDuckGo limited to this site.
- **Every page can be found.** Each has its own title, description, canonical address and
  a plain link to it. There is a sitemap, an Atom feed, and schema.org data that credits
  the original comic and its author.

## Look

The styles are the [US Web Design System](https://designsystem.digital.gov/) with our own
theme, compiled to one small file. We use none of its JavaScript, so avoid components that
need it. Edit `blind_smbc/uswds/site.scss`, then run `make web-css`, which needs Node.
The compiled `static/site.css` is committed, so building the site does not.

Colors follow the reader's light or dark setting.

## Characters

`CHARACTERS` in the generator groups comics by who speaks. Speaker names are made up for
each comic, so only add names that mean the same everywhere, like God or Batman.

## Checking accessibility

`make test` checks headings, titles, descriptions, links and reading order. Before a big
change, also run [axe](https://github.com/dequelabs/axe-core) on one page of each kind, in
light and dark and at 320 pixels wide. On 2026-12-28 that found no problems on 11 kinds of
page. It has not been tried with a real screen reader yet.

## Publishing

Zach Weinersmith [gave permission to keep the site online](https://bsky.app/profile/zachweinersmith.bsky.social/post/3n5qsxfyn2c2c)
on December 28, 2026. To publish a new build, run **Deploy Blind SMBC Site to GH Pages**
manually from the Actions tab.

The workflow runs the same `make web-gen` command as a local build. The generator
reads `blind_smbc/site-data.zip` directly.
The archive contains `smbc_ground_truth.csv` and the accepted transcripts for each
run in `best.json`. It excludes comic images, raw responses and billing details.
Only the generated `blind_smbc/dist/` goes to Pages.

## Site data

This is a snapshot from [smbc_scraper](https://github.com/matthewdeanmartin/smbc_scraper).
The last run in `best.json` that has a transcript for a comic wins. The two
repositories do not sync automatically.

To preview a local scraper export without changing the archive, run
`uv run python -m blind_smbc.generator --data ../smbc_scraper/out`. To replace
the snapshot, check that `best.json` lists the intended runs, then run
`uv run python -m blind_smbc.package_data ../smbc_scraper/out` and `make check`.
