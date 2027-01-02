# Macon Daybook

A website that puts Macon, Georgia's local headlines, commission meetings, county contracts and crash data in one place. "Macon Daybook" is a working name: change `NAME` in `build_pages.py` and the mention at the end of its `about` page, then run `python3 build_pages.py`.

## Run it

    python3 serve.py

Then open http://localhost:8000. Headlines are fetched each time you load the page. It needs Python 3.9 or newer and nothing else.

## What's where

| Folder or file | What it is |
|---|---|
| `site/` | The website. `site/data/` is written by the update program |
| `build_pages.py` | The words and layout of each page |
| `collector/` | Reads feeds, agendas, minutes and crash files |
| `api/news.py` | Fetches live headlines when someone visits; Vercel reuses each answer for 10 minutes |
| `cache/` | Agenda items and minutes already read, so the county isn't asked twice |
| `content/summaries.json` | AI summaries of meetings, added by hand for now |
| `update.py` | Refreshes the data once |
| `tests/` | Run with `python3 -m unittest discover -s tests` |

## Updating by hand

- **Taxes:** edit the `taxes` page in `build_pages.py`, change the two "checked January 1, 2027" dates there, then run `python3 build_pages.py` and the tests, which check that the figures add up. Update it after the March 16, 2027 vote, each September when property tax rates are set, and each January.
- **Elections:** edit the `elections` page in `build_pages.py`, the "Next election" box on its `index` page, and the "checked" dates. Then run `python3 build_pages.py` and the tests. The box disappears after March 16, 2027, and past dates are crossed out automatically.
- **Crashes:** open the [state dashboard](https://gdot.aashtowaresafety.net/crash-data-dashboard), choose Bibb under County, open Raw Data, and select Download. Then run `python3 update.py crashes FILE.csv`. If a new year appears, also update the years in the `crashes` page in `build_pages.py`.
- **Meeting summaries:** new meetings show their full agenda automatically. To add a summary, add an entry for the date in `content/summaries.json` and run `python3 update.py meetings`. If it was written from the agenda before the vote, include `"from": "agenda"`.

## Put it online

The site is served by Vercel. GitHub holds the files and checks for new meetings and contracts once a day (`.github/workflows/update.yml`).

1. **GitHub Desktop:** install it from [desktop.github.com](https://desktop.github.com) and sign in. In Settings > Git, choose the email ending in `noreply.github.com`, because the email you pick is visible to the public.
2. **Add the project:** choose File > Add Local Repository and pick this folder. Commit all the files, then choose Publish repository. Untick "Keep this code private": scheduled updates are free for public repositories, and Vercel's free plan may refuse automatic updates from a private one.
3. **Vercel:** sign in at [vercel.com](https://vercel.com) with GitHub, choose Add New > Project, and import the repository. Choose Deploy without changing any settings: `vercel.json` tells Vercel to publish only the `site` folder. This makes the site public.
4. **First update:** on GitHub, open Actions > Update the site > Run workflow. When it finishes, check that Vercel shows a new deployment that is marked as coming from "Update site data".

If an update fails, GitHub emails you and the site keeps its last good data. An outlet that can't be read shows "Couldn't be read" on the About page.

Before editing the site on your computer, choose Pull origin in GitHub Desktop. If running `update.py` has changed files in `site/data` or `cache`, discard those changes first.

## Known gaps

- No crime map. No current official source was found (the sheriff's last posted crime report is from June 2024).
- The state's crash records end December 31, 2025.
- Some commission minutes are scanned images, so those votes show as "Not confirmed".
- There is no question-and-answer feature yet. It and automatic summaries need a paid AI service.
- Before a public launch, check each outlet's terms for reusing its feed.
