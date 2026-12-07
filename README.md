# Ilia Gradina — personal website

A static, responsive portfolio for [ilgrad.github.io](https://ilgrad.github.io/).
No build step, JavaScript, analytics, or runtime dependencies.

## Preview locally

From this directory, run:

    python3 -m http.server 8000 --bind 127.0.0.1

Open http://localhost:8000. The site also works by opening index.html directly.

## Files

- index.html — biography, projects, papers, upstream contributions, and links.
- styles.css — responsive layout, dark mode (follows the system setting), and print styles.
- assets/ — favicon, portrait, social card, the moonlit peaks in the footer
  corner (moonlight.svg), and the self-hosted Manrope and EB Garamond fonts (SIL
  Open Font License).
- tools/draw_moonlight.py — draws the moonlit peaks. The output is deterministic;
  after a change, regenerate them from this directory:

      uv run --no-project python tools/draw_moonlight.py

Project links and text are intentionally static: the page makes no GitHub API
requests and does not depend on rate limits or a third-party service.

## Publishing

GitHub Pages serves the repository root from the main branch. Pushing an approved
change to main publishes it automatically. Preview changes locally before
committing; the local preview command does not deploy anything.
