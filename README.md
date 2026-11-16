# Belize: law history in git

<picture>
<source media="(prefers-color-scheme: dark)" srcset="data/effort-dark.svg">
<img alt="Belizean law in this repository: what it holds, changes by the year they took effect, completeness against the official sources, and the correctness of what is held" src="data/effort-light.svg" width="880">
</picture>

The law of Belize as a git history: one file per section or schedule, one commit per law, and the law itself as the commit's author. The Attorney General's Ministry publishes one consolidation, the Revised Edition 2020, showing the law as at 31 December 2020, so each Chapter is a single commit with that text; the Acts of 2021 to 2026 and the statutory instruments of 2020 to 2026 are commits of their own, dated by assent or Gazette, kept as made and not applied to the laws they amend. `git log` lists the laws since 2020 that name a Chapter; the margin notes in each file name the laws behind a section up to 2020.

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is Belize's national law, which global-law reads at `belize/national/acts/`.

**What is in it now:** the 413 Chapters of the Revised Edition 2020, the Belize Constitution among them, with the 1,039 subsidiary instruments made under them; the 228 Acts of 2021 to 2026, as enacted; and 795 statutory instruments of 2020 to 2026, as made. [`laws.csv`](laws.csv) lists every law with its dates and source PDF; [`data/amendments.csv`](data/amendments.csv) lists the laws each section's margin cites and the Chapters each later Act or instrument names.

Each Chapter is in `cap/<chapter>/`, one file per section or schedule (`cap/4/98.md` is section 98 of the Belize Constitution, Chapter 4; `cap/297/127.md` is section 127 of the Labour Act, Chapter 297, on annual holidays); subsidiary instruments are in `sub/<chapter>/<item>/`, Acts in `acts/<year>/<number>/` and statutory instruments in `si/<year>/<number>/`.

The text is in English, as the Ministry's PDFs print it. Statutory instruments published as scans are built from the publisher's own OCR text, errors and all, and marked `Text-layer: OCR`.

## Questions as git commands

| Question | Command |
| --- | --- |
| Section 98 of the Constitution (tenure of judges) as at 31 December 2020 | `python tools/in_force_on.py 2020-12-31 cap/4 98` |
| Which laws does the margin cite beside section 98? | `tail -1 cap/4/98.md` |
| Every Act and statutory instrument since 2020 that names the Constitution or is made under it, with its day | `git log --format="%h %(trailers:key=In-force,valueonly,separator=) %s" --grep="^Names-chapter: 4$" --grep="^Made-under: Chapter 4$"` |
| The 2021 Act that amended section 98, as enacted | `python tools/in_force_on.py 2026-01-01 acts/2021/6 2` |

**Outside git**, we also host this record publicly, for free:

- **[Ask Claude about Belizean law](https://global-law.lexifina.com/v1/try_claude?country=belize)**: opens Claude with a first question ready.
- **[Ask ChatGPT](https://global-law.lexifina.com/v1/try_chatgpt?country=belize)**: the same question in ChatGPT.
- **[Search Belizean law on our site](https://lexifina.com/law?country=belize&q=annual+holiday)**: a search for "annual holiday", with each provision's text and its versions, no account needed.
- **[Developer REST API](https://global-law.lexifina.com/v1/search_law?query=annual+holiday&jurisdiction=belize)**: the same search as JSON, with no key. See the [documentation here](https://lexifina.com/api/global-law).

Both assistants read the record through the free Global law connector (MCP, `https://global-law.lexifina.com/mcp`); the first time, the chat gives you the link that adds it. Ask in English.

**Host it yourself easily.** All it takes is git and Python, and the tools run on your machine:

```sh
git clone --depth 1 https://github.com/lexifina/global-law && cd global-law
python3 tools/countries.py add belize/national/acts
python3 tools/law.py show 2026-01-01 belize/national/acts/cap/4/98.md
```

Opened in Claude Code, Cursor, VS Code or Codex, the clone also starts a local MCP server with the same tools ([MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md)).

## Dates

Each commit is dated at noon, Belize time (UTC-6), and carries its day in its `In-force:` trailer:

- for the Chapters and subsidiary instruments of the Revised Edition, 31 December 2020, the edition's as-at date: not the day any section took effect, which the edition does not print;
- for an Act, the day of assent, when an Act comes into force unless it sets another day (Interpretation Act, Chapter 1, s. 41); 22 with no readable assent date are dated by the day gazetted. A later commencement set in the Act or left to an order is not read;
- for a statutory instrument, the day gazetted, when it has the force of law unless it names another day (Chapter 1, s. 21(h)); 27 with no readable Gazette date are dated by the day made.

The Chapters and subsidiary instruments are credited to the publisher, `Laws of Belize (Attorney General's Ministry)`, since without an earlier text no line can be credited to an amending law; each Act and statutory instrument is credited to itself (`act-2021-6@agm-gov-bz.invalid`).

## How it is checked

- `tools/build/check_words.py` compares the letters and digits of every law, read from its PDF by a separate extractor that shares no code with the parser, with the files in git.
- Every commit's trailers parse, and there are no merges and no dates that go backwards or after the build date.
- The build is deterministic: two builds from the same PDFs gave the same HEAD. [`data/source-sha256.tsv`](data/source-sha256.tsv) holds the sha256 of every PDF it read, and [`REPRODUCE.md`](REPRODUCE.md) the steps and checks.
- [vulnerabilities/](vulnerabilities/): possible drafting mistakes in this law, found by global-law's detectors and checked by hand. Not run yet.

## What it does not show

- **Any text before the Revised Edition 2020.** The Ministry publishes no earlier consolidation, so no Chapter has a history before 31 December 2020.
- **The Chapters as amended since 2020.** The Acts and instruments that amend them are here as made, not applied.
- **Statutory instruments published only as scans.** Of the 1,077 listed for 2020 to 2026, 235 scans with no text layer, 20 that open as a web page and 4 with no readable date are not built ([`data/si-not-built.csv`](data/si-not-built.csv)); instruments before 2020 are published only within the Revised Edition.
- **Text the PDFs do not carry as readable text**, such as schedules in a font with no usable text mapping, scanned pages and pictures: the 588 rows of [`data/issues.csv`](data/issues.csv).
- **Case law**, and the Senior Courts' Practice Directions of 2025 listed with the subsidiary laws.

## Sources

| Source | Kind | Past versions | Notes |
| --- | --- | --- | --- |
| [Laws of Belize](https://agm.gov.bz/laws) (Attorney General's Ministry) | Official legislation site | no: one consolidation, the Revised Edition 2020 | One PDF per law: the Chapters and subsidiary laws of the edition, the Acts of 2021 to 2026 and the statutory instruments of 2020 to 2026; the margin cites each amending law by number and year only |

## Licence

See [`LICENSE`](LICENSE). The Laws of Belize site states no licence ("All Rights Reserved"), and the Copyright Act (Chapter 252) excludes no legislation and gives the State copyright in works made under the Government's direction or control (s. 25(4)), so no legal basis for republishing the texts was found ([`SOURCES.md`](SOURCES.md)). Lexifina's own contributions (tools, file arrangement, commit messages) are CC0 1.0.

No AI model wrote or changed legal text, and none runs in the build or the checks; the scripts were written by an AI model (see [`REPRODUCE.md`](REPRODUCE.md)).

## Visualisations

- [visualisations/](visualisations/): charts drawn from this repository. Not drawn yet.

## More

From [lexifina/global-law](https://github.com/lexifina/global-law):

- [FEATURES.md](https://github.com/lexifina/global-law/blob/main/FEATURES.md): every feature, and what every corpus must support (`git blame`, `law.py`, the MCP tools)
- [FAQ.md](https://github.com/lexifina/global-law/blob/main/FAQ.md): questions and answers · [CONTRIBUTING.md](https://github.com/lexifina/global-law/blob/main/CONTRIBUTING.md): proposing changes · [MCP.md](https://github.com/lexifina/global-law/blob/main/MCP.md): the MCP server · [REPRODUCE.md](https://github.com/lexifina/global-law/blob/main/REPRODUCE.md): how it was built · [CHANGELOG.md](https://github.com/lexifina/global-law/blob/main/CHANGELOG.md)
- [FRESHNESS.md](https://github.com/lexifina/global-law/blob/main/FRESHNESS.md): how current each corpus is · [Monitoring](https://github.com/lexifina/global-law/tree/main/monitoring): whether updates are running · [WATCHING.md](https://github.com/lexifina/global-law/blob/main/WATCHING.md): how each official source is watched for changes
- [performance/](https://github.com/lexifina/global-law/tree/main/performance): how fast the tools are, measured
- [visualisations/](https://github.com/lexifina/global-law/tree/main/visualisations): charts and bridges across the world's law
- [Vulnerabilities](https://github.com/lexifina/global-law/tree/main/vulnerabilities): mistakes in legislation as published
