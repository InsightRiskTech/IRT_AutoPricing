# IRT_AutoPricing

An internal Insight Risk tool for the monday.com **Auto-Quoter Form** board (18431174611).
It's a single static page (`index.html`) with no build step and no server, set up the same way as IRT_C2.

## What it does
- **New Project** shows the Auto-Quoter monday form. Each submission adds a project (item) to the board.
- **Pricing** has these sections:
  - Option 1, 2 and 3 prices with their extension prices at the top, plus the c_Warnings and c_Notes messages.
  - The add-on prices, each with its $ modifier.
  - Every equipment count, with its modifier next to it.
  - The per-project rates the form never collects: tax, markups, shipping, site visit cost, gateway coverage, and the extension monitoring and hardware rates.
- **Project Details** shows everything that was submitted, and lets you edit it.

Saving writes only the fields you changed back to monday, in one request.
The page then posts an update on the item listing each change, for example `Leak sensors modifier: (blank) → 4`.
It also reloads the prices from monday and shows "was $X" next to any price that moved.
All pricing math stays in the board's formula columns. The page only reads the results.

## Publish with GitHub Pages
1. Repository **Settings → Pages → Build and deployment**: set Source to *Deploy from a branch*, Branch to `main`, and folder to `/ (root)`. Save.
2. After a minute the site is at `https://insightrisktech.github.io/IRT_AutoPricing/`.

## Signing in
The first time someone opens the page, they paste their own monday.com API token.
To get it in monday.com: profile picture → **Developers** → **My access tokens** → Show → copy.

- The token is stored only in that browser, under the same key IRT_C2 uses. Both sites are on `insightrisktech.github.io`, so anyone who has already connected IRT_C2 in that browser is signed in here too.
- "Change monday token" at the bottom of the page clears the token.
- The page can do whatever that person can do in monday.com, and monday records the changes under their name.

**Never commit a monday.com token to this repository.** GitHub Pages sites are public.

## Changing which fields appear
Everything the page shows is listed in the `LAYOUT` object near the top of the script in `index.html`.
To show a new board column, add its column ID there with a label.
- Numeric modifiers go in `equipment`, `addOns` or `rates`.
- Submitted fields go in `details`, with an `edit` type: `text`, `email`, `number`, `date`, `longtext`, `status` or `multi`.

Fields without an `edit` type are shown read-only. That covers formulas, the project address (monday needs map coordinates for it) and the file columns.

## monday.com limits to know
- monday returns at most 5 formula columns per request. Opening a project therefore takes about 8 small requests, two running at a time.
- Formula results come back already recalculated, so prices refresh as soon as a save finishes.

## Testing
`tests/smoke_test.py` runs the page in headless Chrome against a fake monday API and checks:
- loading
- the Pricing and Details tabs
- formula batching
- saving and the change log
- input checks

```
pip install playwright
python -m playwright install chromium   # skip if Chrome is installed
python tests/smoke_test.py --shots /tmp/shots
```
