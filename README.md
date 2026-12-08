# mahdisabbaghi.github.io

Personal academic website of Mahdi Sabbaghi, served by GitHub Pages from `main` (root).

- Edit `data/profile.json` (bio, links), `data/news.json` (news), `data/papers.json` (papers; `selected: true` shows on the homepage), then run `python scripts/build.py` and commit `index.html`.
- A daily job runs `scripts/update.py` (new arXiv papers become a paper entry plus a news item; code links come from repos whose README cites the paper), rebuilds, and pushes if anything changed.
