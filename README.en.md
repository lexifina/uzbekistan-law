# Uzbekistan: law history

**English** · **[Oʻzbekcha oʻqish](README.md)**

This repository will hold the legislation of Uzbekistan (UZ) as a history: one file per provision and one commit per law taking effect, dated by the day it took force, with the law that made each change as the commit author. It follows the shared design of [lexifina/global-law](https://github.com/lexifina/global-law), which places it at `uz/` in the world tree.

**What is in it now:** the Constitution only. [`constitution/`](constitution/README.md) holds the Constitution of 2023 as amended by Constitutional Law OʻRQ-1158 of 13 July 2026 (the current text, in force 25 July 2026), and [`constitution/1992/`](constitution/1992/README.md) every edition of the 1992 Constitution from 8 December 1992 to its replacement on 1 May 2023 (16 editions), each in Uzbek (Latin and Cyrillic script) and Russian, from Lex.uz. Every version carries its day in an `In-force:` trailer. No other law is here yet.

**Can it be built?** Past versions by date are online, but with no API or bulk download, so a build has to read the site page by page.

**Commit dates are not in order.** The Constitution's versions were added on top of the first commit, which recorded only the sources, and the 1992 editions after the 2023 text, so dates in `main` run backwards. Read a date from the `In-force:` trailers, not with `git log --before`; a full build should rebuild this history in date order.

**Official sources**

- [Lex.uz](https://lex.uz): Keeps editions, in Russian and English too.

All sources, with their status, are in [SOURCES.md](SOURCES.md). How these files were made is in [REPRODUCE.md](REPRODUCE.md).

This repository is not legal advice; for anything that matters, read the text on Lex.uz.
## Visualisations

- [visualisations/](visualisations/): charts drawn from this repository. Not drawn yet.

## How it is checked

- [vulnerabilities/](vulnerabilities/): possible drafting mistakes in this law, found by global-law's detectors and checked by hand. Not run yet.
