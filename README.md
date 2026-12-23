<p align="center">
  <a href="https://bearingquest.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/BearingQuest/questcast/master/docs/readme/bearing-quest-lockup-on-dark.svg">
      <img alt="Bearing Quest" src="https://raw.githubusercontent.com/BearingQuest/questcast/master/docs/readme/bearing-quest-lockup-on-light.svg" width="220">
    </picture>
  </a>
</p>

<h1 align="center">QuestCast</h1>

<p align="center">
  Daily X and LinkedIn post drafts from one recent source, in your voice.<br>
  Part of the <a href="https://bearingquest.com">Bearing Quest</a> project family.
</p>

<p align="center">
  <a href="https://github.com/BearingQuest/questcast/actions/workflows/ci.yml"><img alt="CI status" src="https://github.com/BearingQuest/questcast/actions/workflows/ci.yml/badge.svg?branch=master"></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/BearingQuest/questcast"><img alt="OpenSSF Scorecard" src="https://api.scorecard.dev/projects/github.com/BearingQuest/questcast/badge"></a>
  <a href="https://github.com/BearingQuest/questcast/blob/master/LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-1B365D"></a>
  <a href="https://pypi.org/project/questcast/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/questcast"></a>
  <img alt="Python 3.13 or newer" src="https://img.shields.io/badge/python-3.13+-1B365D">
</p>

Pick a technology topic, and this finds one noteworthy recent item on it and
drafts two social posts from that same source: a short one for X and a longer,
opinionated one for LinkedIn. By default it runs on Groq's free tier, where one
call both searches the web and writes the posts. Anthropic's Claude, or any
OpenAI-compatible endpoint, can be swapped in with a flag, and RSS feeds you
choose can replace the web search.

> [!IMPORTANT]
> Human-in-the-loop by default. Nothing is published unless you click Post yourself in X's compose box or LinkedIn's post box (`--post`, `--post-linkedin` and `--post-all` only open them); read each draft first.

The posts sound like *you* because of a profile file you write once and keep
outside this repo. That file is the whole idea: the code is a small harness,
and the profile is where the topics, the voice, the point of view, and the
guardrails live.

## How it works

<img alt="Terminal demo: qc --help, then qc --list-topics showing a three-topic menu from a made-up profile." src="https://raw.githubusercontent.com/BearingQuest/questcast/master/docs/readme/demo.gif" width="720">

```mermaid
flowchart LR
  subgraph Mac["Your computer"]
    PR["Author profile<br/>(outside the repo)"] --> T["Topic menu"]
    T --> RUN["qc"]
    RUN --> DR["drafts.md and run.log"]
    DR --> YOU{"You review"}
  end
  RUN <-->|"one search-and-write call<br/>(or RSS feeds you choose)"| API["Groq, Anthropic or<br/>OpenAI-compatible API"]
  YOU -. "Post on X / Post on LinkedIn links" .-> PUB["X / LinkedIn"]
```

Each run:

1. Asks which topic to cover — a numbered menu from your profile's `## Topics`
   section, or a built-in catalog of common IT areas. `--topic` skips the
   prompt, `--random-topic` rolls the dice.
2. Searches the web for a substantive recent item in that area, filtered by
   your **beat**: what counts as a good find, what to exclude, who it is for.
   With `--search rss` it chooses from your feeds' newest entries instead.
3. Skips anything already used, by URL or by title, tracked in `history.json`.
4. Writes two posts from that one source. The X version reports; the LinkedIn
   version argues — it takes a position, says what the item does not solve,
   and ends with a question worth answering.
5. Prints both drafts and appends them to `drafts.md` with the topic, source,
   and a one-line rationale for the pick.
6. Logs the outcome, success or failure, to `run.log`.

## Requirements

- Python 3.13 or newer
- macOS and Linux with Python 3.13+; iPhone via a-Shell with native search only (see
  [iPhone (a-Shell)](#iphone-a-shell))
- A free Groq API key — https://console.groq.com/keys
- Nothing else for the default setup: the `groq` and `openai-compat` providers
  use only the standard library. `--provider anthropic` needs the `anthropic`
  extra, pinned in `pyproject.toml`; see [Optional extras](#optional-extras).

## Install

Install the `qc` command from PyPI (Python 3.13 or newer; `uv` fetches it if
you don't have it):

```bash
uv tool install questcast
# or pipx:
pipx install --python python3.14 questcast
```

To check the provenance of what you install first, use a tagged release from
GitHub instead. Releases are listed at
https://github.com/BearingQuest/questcast/releases. The PyPI files are the same
files as the GitHub release, so `gh attestation verify` works on a file from
either.

```bash
# uv, from the tag (needs git):
uv tool install git+https://github.com/BearingQuest/questcast@v4.1.3
# pipx, from the tag:
pipx install --python python3.14 git+https://github.com/BearingQuest/questcast@v4.1.3

# or from the release's wheel:
uv tool install https://github.com/BearingQuest/questcast/releases/download/v4.1.3/questcast-4.1.3-py3-none-any.whl
pipx install --python python3.14 https://github.com/BearingQuest/questcast/releases/download/v4.1.3/questcast-4.1.3-py3-none-any.whl
```

**First run.** Create the data directory and a profile to fill in, and the key
file, private from the start. Don't put the key on a command line: it would
stay in your shell history.

```bash
qc init                            # creates ~/QuestCast and author_profile.md
(umask 077; touch ~/.qc_post_env)  # empty file, readable only by you
ls -l ~/.qc_post_env               # -rw-------
```

Open `~/.qc_post_env` in an editor and add one line, with your own key from
https://console.groq.com/keys:

```
GROQ_API_KEY=<your key>
```

Then fill in `## Beat` and `## Voice` in `~/QuestCast/author_profile.md`
(see [Setup](#setup), step 3) and run `qc`.

**Upgrade** to a new release by installing its tag over the old one:

```bash
uv tool install --reinstall git+https://github.com/BearingQuest/questcast@v<new version>
pipx install --force --python python3.14 git+https://github.com/BearingQuest/questcast@v<new version>
```

**Uninstall:**

```bash
uv tool uninstall questcast   # or: pipx uninstall questcast
```

Your data folder, profile and key file are not touched; delete them by hand
if you want them gone.

**Verify a download.** Each release's wheel, source archive and SBOM carry a
build-provenance attestation. For a file you downloaded from the release (not
for an install from git), check it with the GitHub CLI:

```bash
gh attestation verify questcast-4.1.3-py3-none-any.whl -R BearingQuest/questcast
```

## Setup

There are two ways to run it:

- **Installed, as the `qc` command.** See [Install](#install). Once installed,
  `qc init` creates your data directory and a profile to fill in, and `qc`
  takes the same flags as `daily_post.py` below.
- **From a clone of this repo**, with `python daily_post.py`. The steps below
  cover this path; every command works the same as `qc`.

**1. Virtual environment.** Required on Homebrew and modern-distro Pythons,
which block system-wide pip installs per PEP 668. Nothing needs installing for
the default provider:

```bash
python3 -m venv ~/.qc_post_venv
# only if you will use --provider anthropic, run from the clone:
~/.qc_post_venv/bin/pip install -e '.[anthropic]'
```

**2. API key**, in a protected file outside the repo:

```bash
(umask 077; touch ~/.qc_post_env)   # private from the start; ls -l shows -rw-------
```

Then open it in an editor and add `GROQ_API_KEY=<your key>`, so the key never
sits in your shell history. Use `ANTHROPIC_API_KEY` instead (from https://console.anthropic.com/settings/keys)
if you run `--provider anthropic`.

The script loads this at startup. An already-set environment variable wins,
which is handy for one-off overrides. The `export` prefix is optional but lets
the same file double as a shell-sourceable env file.

**3. Author profile — the important step.** Create it from the scaffold, then
fill it in:

```bash
~/.qc_post_venv/bin/python daily_post.py init    # installed: qc init
```

This creates the data directory (`~/QuestCast`, or `QC_POST_DATA_DIR`) with mode
700 if it doesn't exist, and copies `questcast/author_profile.example.md`
there as `author_profile.md`, with mode 600. It never overwrites an existing
profile: if one is there, it says so and exits without changing anything.

The scaffold explains each section:

| Section | What it does |
|---|---|
| `## Topics` | Your run-time menu of technology areas. Omit it to use the built-in catalog |
| `## Beat` | What makes an item worth posting *whatever* the topic: quality bar, exclusions, audience |
| `## Voice` | How you think and sound — your actual positions, plus real sentences you wrote |
| `## Experience` | Things you have really done that posts may reference, with a guardrail capping it at one per post |
| `## Never` | Hard rules: no employer names, no invented hands-on claims, whatever would misrepresent you |
| `## Hashtags` | A pool to draw from |
| `## Feeds` | RSS or Atom feed URLs, one per line. Used only with `--search rss` |

Beat and Voice are required. Spend your time on **Voice** — and especially on
pasting a handful of sentences you actually wrote. A description of your tone
produces competent generic prose; real samples give the model a cadence to
imitate. **Never** is what keeps a model trying to sound expert from inventing
credentials on your behalf.

Keep this file out of version control — it is personal, and it is already in
`.gitignore`.

## iPhone (a-Shell)

Dusten tested this on an iPhone, in [a-Shell](https://apps.apple.com/app/id1473805438) with its
Python 3.13. On 26 Nov 2026 he tested QuestCast 4.1.1: he installed the v4.1.1 wheel and ran
`qc --search native --random-topic --post-all`. X's app opened with the draft; back in a-Shell it
showed "Press Return to open LinkedIn's post box (Ctrl-C to skip)."; Return opened LinkedIn in
Safari with the draft filled in. On 28 Nov 2026 he tested the Shortcut below on QuestCast 4.1.2,
installed from PyPI. The earlier random-topic Shortcut was tested on 4.0.0 on 25 Nov 2026 (3.1.1
was tested first, the same day). It is tested, not supported: CI can't run a-Shell. iPad is
untested.

- **Install.** `pip install questcast`.
  The `qc` command then works in a-Shell. Verifying the download with `gh attestation verify`
  (see [Install](#install)) happens on a computer.
- **Settings.** Only `Documents` is writable in a-Shell, so QuestCast's default folders can't be
  created. Put two lines in `~/Documents/.profile`, which a-Shell runs when it opens:

  ```bash
  export QC_POST_DATA_DIR="$HOME/Documents/QuestCast"
  export QC_POST_ENV_FILE="$HOME/Documents/.qc_post_env"
  ```

  Then run `qc init`.
- **Key.** Create `~/Documents/.qc_post_env` in an editor (`vim`) with one line,
  `GROQ_API_KEY=<your key>`. Use a separate key for the phone, so it can be revoked on its own.
- **Profile.** Copy your `author_profile.md` into a-Shell's `Documents/QuestCast` (AirDrop or Files).
  Replace the example profile from `qc init` before your first run; it won't produce a draft.
- **Search.** Native only (`--search native`). a-Shell's Python has Expat 2.6.4, and `--search rss`
  needs 2.7.2 or newer to protect against entity-expansion attacks in feed XML. Keep a-Shell in
  front while it runs.
- **Shortcut.** In Shortcuts, add these actions in order:
  1. A List action with your topic names (from `qc --list-topics`, without the numbers).
  2. Choose from List.
  3. A Text action with these four lines, where the topic between the single quotes is Choose
     from List's output variable ("Selected Item" on current iOS):

     ```bash
     export QC_POST_DATA_DIR="$HOME/Documents/QuestCast"
     export QC_POST_ENV_FILE="$HOME/Documents/.qc_post_env"
     qc --search native --topic '<Selected Item>' --post-linkedin
     grep -o 'https://x.com/intent/tweet?text=[^)]*' $QC_POST_DATA_DIR/drafts.md | tail -1 | pbcopy
     ```

  4. a-Shell's Execute Command, with the Text as its input.

  When it runs, LinkedIn opens in Safari with the draft, and the X compose link is on the
  clipboard; pasting it into Safari opens X with the X draft. To put the Shortcut on the Home
  Screen, follow Apple's guide:
  https://support.apple.com/guide/shortcuts/add-a-shortcut-to-the-home-screen-apd735880972/ios
  `--random-topic` in place of `--topic '<Selected Item>'` still works for a one-tap random run.
  Notes from testing on 28 Nov:
  - a-Shell's command line doesn't support `&&`; put commands on separate lines.
  - a-Shell doesn't expand `$VARIABLES` inside double quotes in commands. Leave the path
    unquoted; it has no spaces.
  - iOS Smart Punctuation can turn `--` into a dash and `'` into curly quotes when you type in
    Shortcuts. Turn it off in Settings > General > Keyboard, or paste the text instead.
  - If `qc` fails (for example at Groq's daily limit), the copy line still runs and copies the
    previous draft's link. Don't paste after an error.
- **History.** The phone keeps its own history, so duplicate checks don't span the phone and a
  computer.
- **Post on X and LinkedIn.** On the iPhone, `--post` opens the X app with the draft,
  `--post-linkedin` opens LinkedIn in Safari with the text filled in, and `--post-all` opens X, then
  pauses with "Press Return to open LinkedIn's post box (Ctrl-C to skip)." before opening LinkedIn.
  iOS drops a second open made while a-Shell is in the background, which is why it pauses. A
  Shortcut has no terminal to answer on, so `--post-all` run from a Shortcut opens X and prints
  the LinkedIn link instead of pausing; the Shortcut above uses `--post-linkedin` and copies the
  X link. If a browser opens nowhere, QuestCast prints the full link on its own line.
  The links are always in `drafts.md`.

## Optional extras

The Anthropic SDK for `--provider anthropic` is an optional extra, `anthropic`,
so the default install stays standard library only. Its exact version is pinned
in `pyproject.toml`. Install it from the repo clone, the route matching how you
run it:

```bash
# Installed qc command:
uv tool install --reinstall '.[anthropic]'
# A repo clone's virtual environment:
~/.qc_post_venv/bin/pip install -e '.[anthropic]'
```

`uv tool install --reinstall` replaces the whole tool environment, so a later
`uv tool install --reinstall .` without the extra drops it. In the venv, `-e`
links the install to this clone: `daily_post.py` and the venv both use the
clone's code, so a `git pull` needs no reinstall unless the pin in
`pyproject.toml` changes.

## Usage

```bash
~/.qc_post_venv/bin/python daily_post.py
```

You get a topic menu, then both drafts print to the terminal and land in
`~/QuestCast/drafts.md`. Review, edit, post them yourself. Run whenever you like —
dedup makes irregular timing safe, and a second run the same day simply picks a
different item.

| Flag | Effect |
|---|---|
| *(none)* | Interactive topic menu, then draft both posts. The default |
| `--topic X` | Menu number, part of a menu entry, or free text not in the menu at all |
| `--random-topic` | Pick from the menu at random |
| `--list-topics` | Show the menu and exit |
| `--history` | Show the last 10 items used, with their topics |
| `--profile PATH` | Use a different profile file — handy for running more than one persona |
| `--provider NAME` | `groq`, `anthropic` or `openai-compat`. Default: `QC_POST_PROVIDER`, else `groq` |
| `--search SOURCE` | `native` or `rss`. Default: `QC_POST_SEARCH`, else `native` for `groq` and `anthropic`, `rss` for `openai-compat` |
| `--post` | Open X's compose box with the X draft filled in; nothing is posted until you click Post (see below) |
| `--post-linkedin` | Open LinkedIn's post box with the LinkedIn draft filled in; nothing is posted until you click Post (see below) |
| `--post-all` | Open both boxes, X first, then LinkedIn; the same as `--post --post-linkedin` |

For a shorter daily command, keep a wrapper outside the repo, e.g.
`~/QuestCast/qcpost.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail
exec "$HOME/.qc_post_venv/bin/python" "/path/to/daily_post.py" "$@"
```

`chmod +x` it once, then each day is `~/QuestCast/qcpost.sh` — and arguments pass
straight through, so `~/QuestCast/qcpost.sh --topic kubernetes` works too.

### Providers and search

| Provider | Model | Native search | Credential |
|---|---|---|---|
| `groq` (default) | `openai/gpt-oss-120b`, or `GROQ_MODEL` | Groq's `browser_search` tool | `GROQ_API_KEY` |
| `anthropic` | `claude-sonnet-4-6` | Anthropic's `web_search` tool | `ANTHROPIC_API_KEY` |
| `openai-compat` | `OPENAI_COMPAT_MODEL` | None; uses `--search rss` | `OPENAI_COMPAT_API_KEY`, if the service needs one |

`openai-compat` reaches Gemini, Cerebras or a local Ollama server with no code
change: set `OPENAI_COMPAT_BASE_URL` to the endpoint up to `/v1` (https only;
plain http is allowed for `localhost`) and `OPENAI_COMPAT_MODEL` to its model
name. A missing credential stops the run with the variable to set; the script
never falls back to another provider.

With `--search rss`, the script reads the feeds in your profile's `## Feeds`
section and the model chooses from their newest entries, without searching the
web. Feed text is passed to the model as clearly marked data, never as
instructions. Feeds must be `https://`; a feed that redirects to plain `http://`,
fails, or isn't valid RSS or Atom is logged to `run.log` and skipped, and the
run fails only if no feed has a new entry. RSS needs Python's Expat XML library
at 2.7.2 or newer, which current Python releases include; the script checks
and exits with both versions if it isn't.

**Groq free plan.** Whether the free plan allows `browser_search`, and whether
one search call fits its tokens-per-minute limit, is not published. If a
`--provider groq` run is refused or rate limited, run
`--provider groq --search rss` instead: Groq then only writes the posts, from
your feeds.

Environment variables (set them in `~/.qc_post_env` or the shell; a value already set in
the shell wins, and `QC_POST_ENV_FILE` works only from the shell). Only the
`QC_POST_*` names are read. An old `AI_POST_*` name stops the run; see
"Upgrading to 4.0" below:

| Variable | Default | Effect |
|---|---|---|
| `QC_POST_PROVIDER` | `groq` | Provider when `--provider` isn't given |
| `QC_POST_SEARCH` | `native` for `groq` and `anthropic`, `rss` for `openai-compat` | Search source when `--search` isn't given |
| `GROQ_API_KEY` | none | Groq key, from https://console.groq.com/keys |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Groq model |
| `ANTHROPIC_API_KEY` | none | Anthropic key, for `--provider anthropic` |
| `OPENAI_COMPAT_BASE_URL` | none | Endpoint up to `/v1`, for `--provider openai-compat` |
| `OPENAI_COMPAT_MODEL` | none | Model name, for `--provider openai-compat` |
| `OPENAI_COMPAT_API_KEY` | none | Key for that service; not needed for local Ollama |
| `QC_POST_PROVIDER_TIMEOUT` | `120` | Seconds to wait for a response. Applies to `groq` and `openai-compat` only; `anthropic` keeps its SDK's own timeout. Feed requests always time out after 15 seconds |
| `QC_POST_RSS_PER_FEED` | `3` | Newest entries taken from each feed with `--search rss` |
| `QC_POST_RSS_MAX_ENTRIES` | `20` | Most candidates sent to the model with `--search rss`, after the per-feed cap. Entries matching more of the topic's words go first, then newer ones. Lower it if Groq returns 413 |
| `QC_POST_TOKEN_BUDGET` | `7000` | Most estimated prompt tokens with `--search rss`. The lowest-ranked entries are dropped until the prompt fits, after the `QC_POST_RSS_MAX_ENTRIES` cap. See "Rate limits and progress" below |
| `QC_POST_RATE_LIMIT_WAIT` | `60` | Longest wait, in seconds, that `groq` and `openai-compat` will sit out on a 429 before retrying once. `0` turns the retry off |
| `QC_POST_DATA_DIR` | `~/QuestCast` | Where the profile, drafts, history and run log live |
| `QC_POST_ENV_FILE` | `~/.qc_post_env` | The key file loaded at startup. Read from the shell environment only: the file can't name its own location, so setting it inside the file has no effect |

### Rate limits and progress

Groq's free plan allows 8,000 tokens a minute. A run that hits that limit
gets HTTP 429 with a suggested wait. If the wait is at most
`QC_POST_RATE_LIMIT_WAIT` seconds (default 60), the run counts it down on
the terminal, for example "Groq's per-minute token limit: retrying in 27 s
(Ctrl+C to cancel)", and then sends the same request once more. A second
429, a longer wait (a daily limit, say) or no suggested wait stops with the
usual message, and nothing is saved. A 413 (one request over the limit on
its own) is never retried. `--provider anthropic` keeps its SDK's own retry
policy.

While a provider works on its answer, the run shows the seconds elapsed and
then how long it took. On a terminal the line updates in place; when output
goes to a file or a pipe, there is one line before and one after. Progress
goes to stderr only, never to `run.log`.

With `--search rss`, the run estimates the size of the whole prompt (UTF-8
bytes divided by 4, which tends to over-count a little) and drops the
lowest-ranked feed entries until it is within `QC_POST_TOKEN_BUDGET`. It
says so when it does, for example "Sending 6 of 20 feed entries to fit the
token budget". The profile's Beat, Voice, Experience, Never and Hashtags
sections go into every prompt, so a long profile leaves room for fewer
entries. If not even one entry fits, the run stops and gives the size of
those sections. After a `groq` or `openai-compat` run, the `OK` line in
`run.log` records the provider's token counts beside the estimate, for
example `tokens: prompt 5723, completion 812, total 6535, estimate 5890`,
so you can check the estimate against them. A `FAILED` line has them too
when the provider answered. With `--search native`, the estimate is of the
prompt before search, so the gap shows how much the search results added.

If a `groq` or `openai-compat` reply has no text, the `FAILED` line says
why as far as the reply shows: its `finish_reason`, how many characters of
reasoning it held, and how many tool calls, with their names. It never
holds the reasoning, the tool arguments or the prompt. Re-run, and if it
happens again, send that line.

### Post on X

Every run writes a Markdown link into that run's `drafts.md` entry, under `## X`:

```text
[Post on X](https://x.com/intent/tweet?text=...)
```

The screen doesn't print the link. After the drafts it prints one line saying the
compose links are in `drafts.md`, and that `--post`, `--post-linkedin` or `--post-all`
opens them.

The link is X's [web intent](https://docs.x.com/x-for-websites/post-button/guides/web-intent):
it opens the compose box with the draft filled in, source link included. You
edit it and click Post. `--post` opens that link in your browser for you, once,
after the drafts are saved and prints `Opened X's compose box.` If no browser
opens, QuestCast prints `No browser opened; to post on X, open this link:` and then
the full link on its own line, so you can copy it. QuestCast never posts to X itself and needs no X key: X's API
has no free tier for new developers, and a post with a URL costs $0.20
(`docs/decisions.md`). Because you post, the history records `posted_x` as
`false` for new runs.

### Post on LinkedIn

Every run writes a Markdown link into that run's `drafts.md` entry, under `## LinkedIn`:

```text
[Post on LinkedIn](https://www.linkedin.com/feed/?shareActive=true&text=...)
```

The link opens LinkedIn's post box with the draft filled in. You edit it and click
Post. `--post-linkedin` opens that link in your browser for you, once, after the
drafts are saved and prints `Opened LinkedIn's post box.`; `--post-all` opens the X
link and then this one. If no browser opens, QuestCast prints
`No browser opened; to post on LinkedIn, open this link:` and then the full link on
its own line, so you can copy it. QuestCast never posts to LinkedIn itself and needs no LinkedIn app, token or key.

LinkedIn documents a share plugin that takes a URL only
([share plugin](https://learn.microsoft.com/en-us/linkedin/consumer/integrations/self-serve/plugins/share-plugin)).
The `shareActive=true&text=` link is not documented, so LinkedIn could change it. If
LinkedIn opens an empty post box, the draft is on screen and in `drafts.md`: copy it
from there. Because you post, the history records `posted_linkedin` as `false` for
new runs.

### Optional: scheduling

Unattended runs need a topic, since there is no terminal to ask on — the script
says so rather than hanging:

```cron
0 8 * * * $HOME/.qc_post_venv/bin/python /path/to/daily_post.py --random-topic >> $HOME/QuestCast/cron.log 2>&1
```

Env-file loading means no key handling in the crontab. On laptops that sleep,
`anacron` (Linux) or `launchd` (macOS) give "run once a day whenever awake"
semantics instead.

## Files

In the repo:

| File | Purpose |
|---|---|
| `daily_post.py` | Runs the generator from a clone; a few lines that call the package |
| `questcast/` | The generator, as a package. Installed, it provides the `qc` command |
| `questcast/author_profile.example.md` | Scaffold that `qc init` copies; fill it in |
| `scripts/install-check.sh` | Builds and installs the package in a clean environment and checks `qc init` (`make install-check`) |
| `tests/` | Unit and acceptance tests, run with `make check`; no network needed |
| `docs/decisions.md` | Owner decisions and recorded departures |

In your data directory (`~/QuestCast` by default, override with
`QC_POST_DATA_DIR`):

| File | Purpose |
|---|---|
| `author_profile.md` | Your topics and voice. You write this; the script only reads it |
| `drafts.md` | Every draft generated, with date, topic, title, rationale, and the provider and search source used |
| `history.json` | URLs and titles already used — dedup across runs — with the provider, model and search source of each |
| `run.log` | One timestamped line per run, ending with the provider and search source |

## Development

The dev tools (pytest, pytest-cov, ruff, mypy, pip-audit) are pinned in
`uv.lock`, along with the optional `anthropic` extra; the script itself still
needs nothing beyond the standard library.
With [uv](https://docs.astral.sh/uv/) installed:

```bash
uv sync      # Python from .python-version, plus the dev tools from uv.lock
make check   # ruff check, ruff format --check, mypy, pytest with coverage
make audit   # pip-audit against the locked dependencies, optional extras included
make sbom    # CycloneDX SBOM of the default install's runtime dependencies, to build/sbom.cdx.json
make install-check  # build, check the wheel's extras, install into a clean venv, check qc --help and qc init, and that no xgp command is installed
make hooks  # point git at the committed .githooks; its pre-push hook runs gitleaks on the commits being pushed (needs brew install gitleaks)
```

### Security checks

Every pull request to master runs four more checks (`.github/workflows/security.yml`):
`gitleaks` scans the git history for secrets, `semgrep` runs the `p/default`
rules, `pip-audit` runs `make audit`, and `zizmor` audits the workflow files in
`.github` and fails on any finding. gitleaks and Semgrep findings also
appear in the repo's Security tab. `pip-audit (daily)` runs the same audit on
master every day, so an advisory against a locked version shows up between
pull requests. Both audits cover the optional extras. Dependabot proposes weekly updates for `uv.lock` and the
pinned actions.

`.claude/settings.json` holds the agent rules for Claude Code: it disables
auto and bypass-permissions modes; denies merges, PR reviews and comments,
force-pushes, amends, rebases, tags, publishing with `--post`,
`--post-linkedin` or `--post-all`, and edits to the frozen tests; and asks before every push,
`gh pr`, `gh api` and `python3` call. The rules match command text, so they
are a guardrail, not a sandbox. Only Dusten edits it.

Each push to master uploads the SBOM as a workflow artifact named
`sbom-<commit SHA>` (`.github/workflows/sbom.yml`, kept 90 days); download it
from that run on the Actions tab. It covers the default install only: the
optional `anthropic` extra and the dev tools are not in it.

Pushing a `v*` tag runs `.github/workflows/release.yml`, which builds the wheel
and the source archive, writes the same SBOM, attests all three and opens a
draft GitHub release; the release is published by hand. The release notes are
the tag's section of `CHANGELOG.md`.

## Design notes

**Why the topic is chosen per run rather than fixed.** A single hardcoded
subject produces a monotonous feed and burns through the good material in that
niche fast. Picking per run lets one profile cover a whole professional range,
and `--random-topic` keeps it varied without a decision every morning.

**Why a profile file instead of constants in the script.** Voice, guardrails,
topics, and beat are the parts that differ per person and change most often.
Keeping them in plain text means you can edit your voice without touching code,
run several personas off one script with `--profile`, and share the code
without sharing anything personal.

**Why LinkedIn drafts are flagged rather than truncated.** X posts are
hard-trimmed at a sentence boundary because the platform enforces the limit
anyway. A LinkedIn post trimmed from the end loses its closing question and
hashtags — the two things you least want to lose — so an overlong draft prints
a warning and its character count, and you shorten it during review.

**Why the experience guardrail is worded so bluntly.** A model asked to write
as an experienced practitioner will produce plausible-sounding credentials it
was never given. Capping references at one per post and forbidding anything
outside the list is what keeps the output honest — and it matters more once
topics vary, since some days will land outside your deepest expertise.

## Upgrading to 4.0

QuestCast was XGeneratePosts. 4.0 removes the old names: the `xgp` command (use `qc`), every
`AI_POST_*` setting, and the `~/XPosts` and `~/.ai_post_env` locations. They are never read
again. Instead `qc` stops, with exit status 1, before it reads your profile or writes
anything, so nobody silently loses history, a key or a provider choice. It stops when:

- an `AI_POST_<NAME>` setting is set, in the shell or in the key file, even if `QC_POST_<NAME>`
  is set too;
- `QC_POST_DATA_DIR` is unset, `~/XPosts` exists and `~/QuestCast` doesn't;
- `QC_POST_ENV_FILE` is unset, `~/.ai_post_env` exists and `~/.qc_post_env` doesn't.

One message lists every problem, with names and paths only, never values, and what to do
about each. `qc --help` still works. If both the old and the new folder (or key file) exist,
the new one is used and nothing is said. Nothing is moved for you. Run these once:

```bash
# 0. find anything scheduled that still uses the old paths, and update it after step 1
crontab -l 2>/dev/null | grep -n 'XPosts\|aipost\|AI_POST_'
grep -rl 'XPosts\|aipost\|AI_POST_' ~/Library/LaunchAgents 2>/dev/null

# 1. the data folder; refuses if ~/QuestCast already exists, because mv would nest it
if [ -e ~/QuestCast ]; then echo "~/QuestCast already exists: stop and merge by hand"; else mv ~/XPosts ~/QuestCast; fi

# 2. the key file; -n never overwrites an existing file, and mv keeps its mode
mv -n ~/.ai_post_env ~/.qc_post_env
ls -l ~/.qc_post_env ~/.ai_post_env 2>&1   # new file shows -rw-------; old one should be gone
```

Scripts kept in the data folder (such as a wrapper) move with it; update any paths and
`AI_POST_` names inside them, and in any cron or LaunchAgent entry found in step 0. A wrapper
called `aipost.sh` can be renamed `qcpost.sh`.

3. In your shell profile (and any cron or wrapper script), rename `AI_POST_` to
   `QC_POST_`, for example `AI_POST_PROVIDER` to `QC_POST_PROVIDER`. Do the same
   inside the key file if you set any there.
4. If you made a clone-path venv, recreate it as `~/.qc_post_venv` (step 1 of
   Setup). The old `~/.ai_post_venv` can then be deleted.
5. Use `qc` in place of `xgp`.

If you would rather keep the old folder or key file where it is, set `QC_POST_DATA_DIR` or
`QC_POST_ENV_FILE` to its path instead of moving it.

## Security notes

- API keys live in a `chmod 600` file in your home directory, never in the
  repo. `.gitignore` also excludes `.qc_post_env`, `.ai_post_env`, `*.env`, your profile, and
  all generated output. Error messages name the variable, never its value.
- Before any public push: `grep -riE "sk-ant|gsk_" .` should return nothing
  except placeholders: the examples in this README and the script, and the
  fake sentinel key in `tests/conftest.py`.
- Web pages and feed entries can contain text aimed at the model. Drafts are
  never published unless you click Post in X's compose box or LinkedIn's post box
  (`--post`, `--post-linkedin` and `--post-all` only open them), so read each one
  before posting.
- If a key is ever committed, deleting it later does not scrub git history —
  rotate the key.

## License

MIT
