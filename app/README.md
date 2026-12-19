# Design rules app

A page that shows the 296 design rules, each with a small animation of its wrong and its right state, and lets you write notes on them (comment, challenge, update) and copy all notes at once.

## Open it
Needs Python 3 only.

    cd app
    python3 -m http.server 8485

Then open http://localhost:8485 in a browser.

## Notes
Notes are kept in this browser only (its local storage, key `design-rules.state`). They are not sent anywhere. Another browser, another profile or another address (for example 127.0.0.1 instead of localhost) starts with no notes.

## Copy all
In the notes panel of the rules screen, "Copy all" puts every note on the clipboard as one text, to paste into a message or a chat.

## Rebuild the data
`data/rules.js` is built from the public rule files in `../rules` (34 files):

    python3 -I scripts/rules_data.py app

Use `RULES_DIR=<folder>` to read another folder. The version shown by the app is the short hash of the rule files' content.

## Run the tests
The tests drive the app in headless WebKit. Serve the app first (see above), then, in another terminal:

    npm install        # fetches playwright-core, and once: npx playwright-core install webkit
    npm run journeys   # the 5 journeys, then the cross-screen check (seams)

Settings (environment variables): `BASE` (default `http://127.0.0.1:8485/`), `PW` (path of a playwright-core `index.js`, default the installed `playwright-core`), `ALL_SCENES=1` (seams check every scene). `npm run fixes` runs the single-fix checks.

## Where things are
- `index.html`, `notes.html`: the two screens. `src/app.js`: their code. `styles/`, `fonts/`: the look.
- `scenes/<group>.js|css`: the animations, one pair of files per rule group.
- `scripts/`: data build, scene check, screenshot helpers. `tests/`: journeys, seams, fixes.
