# Behold

**A Linux terminal pager that highlights source code, searches without pre-indexing, and still
preserves the original bytes in a pipe.**

[Install](#build-from-source) · [Release build](https://github.com/blood-stack/behold/releases/latest) · [Options](#choose-the-output) · [Notes](docs/blood-apis.md) · [Plan](plans/behold.md) · [License](#license)

![Behold searching its own Blood source for s.query, with numbered lines, highlighted matches and a running count](assets/search.png)
*A real session searching `core/search.blood` for `s.query`: numbered lines, highlighted matches and a
match count that keeps climbing as the file is scanned.*

## Why it exists

When you are tracing a bug, you want a file open and matches a keypress away, not a whole-repo index
first. When you are building a file manager, you want the same executable to preview the first 45
lines under a hard byte cap. Behold is both: it lexes as it reads, retains the bytes it read for
search, and hands back an untouched stream when the output is redirected.

## First minute

From this checkout, open the search implementation with line numbers:

```sh
behold --theme dark -n core/search.blood
```

Type `/s.query` and press Enter to reproduce the screenshot above. Press `n` for the next match, `N`
to go back, `q` to quit. `H` or F1 lists every shortcut.

### Preview a range

`-pp` skips the pager; `-r` selects lines. This prints the first six lines of Behold's offset helper.

```sh
behold -pp --theme dark -r 1:6 core/types.blood
```

![A terminal prints six highlighted lines from core/types.blood and returns to the shell prompt](assets/preview.png)
*Six highlighted lines from `core/types.blood`, then back to the shell prompt.*

For a file manager, force color even when stdout is a pipe. This reads at most 512 KiB of source and
shows at most 45 lines; ANSI codes can make the output larger than the source budget.

```sh
behold -pp --color=always --max-bytes 524288 -r 1:45 -- app/main.blood
```

### Pipe the original bytes

Without formatting flags, redirected output contains the original bytes. This joins two files with
no separator.

```sh
behold app/main.blood core/search.blood > combined.blood
```

## Tech stack and why

| Layer | Where it lives | Why |
|---|---|---|
| **Blood 0.0.25** | `app/`, `core/` | The viewer and pager are one native executable: no separate highlighter, pager or language server. |
| **beholdcore** | [`core/`](core/) | The lexer, search and navigation stay independent of file and terminal access. An embedding app can supply its own byte slices and stop work between windows. |
| **Blood's terminal package** | [`docs/blood-apis.md`](docs/blood-apis.md) | Key events, resizing and terminal restoration come from the toolchain's own package. |
| **Python 3.12** | [`tests/terminal.py`](tests/terminal.py) | The regression suite drives a real pseudoterminal instead of mocking one. |

## Choose the output

Behold opens a pager when stdin and stdout are terminals and the inputs are named files. Piped input,
a filename of `-`, partial line ranges and redirected output use the streaming path. Run
`behold --help` for all options.

| Option | Behavior |
|---|---|
| `-p`, `-pp`, `--plain`, `--paging=never` | Stream without entering the pager |
| `--pager`, `--paging=always` | Page when both descriptors are terminals and the input is a file |
| `-X` | Stay on the current screen without clearing it on entry |
| `--color=auto\|always\|never` | Use syntax color on terminals by default. NO_COLOR disables automatic color |
| `--theme ansi\|dark\|light` | Transparent ANSI16 or one of two truecolor palettes |
| `-l LANG`, `--language LANG` | Override detection with a language key such as py, rs, blood or text |
| `-n`, `--style=numbers` | Prefix line numbers. Use `--style=plain` to omit them |
| `-r RANGE`, `--line-range RANGE` | Select one-based inclusive source rows |
| `--max-bytes N` | Read at most N source bytes per input, before selecting rows |
| `--max-lines N` | Show at most N selected lines per input |
| `--wrap=character`, `--icons`, `--case-sensitive` | Start with wrapping, a Nerd Font icon or exact search |
| `--` | End option parsing, including for names starting with a dash |

Ranges accept `5`, `2:5`, `:5`, `5:`, `-5:` (last five), `5:+2` (5 through 7) and `5::2` (two lines
of context on either side of 5). Relative ranges need a counting pass on a file and buffer the
selected source budget on stdin — use a byte limit with unbounded input.

Unformatted redirected output preserves arbitrary bytes. Terminal output, numbered output and
explicit color previews replace unsafe controls, invalid UTF-8 and bidi overrides; CRLF displays as
LF; ANSI styling can increase output size. A closed stdout pipe exits successfully, other I/O
failures return 1, and invalid options return 2.

## Navigate

| Keys | Action |
|---|---|
| j / k, arrows, Enter | Scroll one row |
| Space / b, Page Down / Page Up | Move a page |
| d / u | Move half a page |
| g / G, Home / End, :42 Enter | First page, last page, or a line |
| h / l, 0 | Scroll horizontally or return to the left edge |
| / or ?, Enter, n / N | Search forward or backward, then repeat or reverse |
| Backspace, Esc, c | Edit or cancel input, toggle exact case outside input |
| [ / ], :p / :n | Switch files |
| #, w, t | Toggle numbers, wrapping or theme |
| H, F1, q | Show help, dismiss help, or quit. :q also quits |

Search treats punctuation literally, a capital ASCII letter enables exact case, and lowercase
queries fold ASCII case by default. A plus sign after the line count means indexing is still
underway; match counts update as scanning progresses. File contents are never modified.

## Build from source

Install Blood 0.0.25, Git, tar, Clang 19 and LLD. From the repository root, run the installer and
verify the executable:

```sh
scripts/install
"$HOME/.local/bin/behold" --version
```

The installer builds `target/behold`, copies it to `$HOME/.local/bin` and compares the bytes. Add that
directory to PATH. Set `PREFIX` for a different installation prefix, or use `scripts/build` to build
without installing. The build extracts six packages from a
[pinned Blood revision](docs/toolchain-notes.md); set `BLOOD_SOURCE` to a local Git clone for offline
builds, otherwise it can clone the tag into the ignored target directory.

## Coverage and limits

The shared lexer recognizes Blood, C-family languages, Rust, Go, Python, JavaScript and TypeScript,
shell and fish, SQL, markup, CSS, configuration, diffs, Markdown and other
[tested examples](core/syntax_tests.blood). It recognizes rc.conf, Makefile, Dockerfile and common
shebangs. Rules are lexical: embedded languages, complex strings and nested comments can differ from
full language grammars, and split tokens can lose styling.

The pager reads 64 KiB first, builds 64-line checkpoints and continues in bounded slices. It retains
the bytes read, so memory grows with file size, and the first jump to the end may wait for indexing;
later jumps reuse saved offsets and lexer state. On the [128 MiB benchmark](bench/RESULTS.md) the
pager peaked at about 163 MiB of memory. Use `--max-bytes` when you only need a preview.

## Verify and integrate

Run `scripts/check` with both Blood 0.0.25 and 0.0.22 installed and Python 3.12 available. The older
compiler runs the pure core; the application and PTY checks use 0.0.25. An available sibling banger
checkout enables twelve additional [parser and routing checks](docs/banger-integration.md) — set
`BANGER_SOURCE` if the clone is elsewhere. The check uses a temporary copy and leaves the original
checkout alone.

- [Manual smoke checks](docs/smoke-tests.md)
- [Blood API notes](docs/blood-apis.md)
- [Benchmark procedure](docs/bench-spec.md) and [results](bench/RESULTS.md)
- [Implementation and verification record](plans/behold.md)

## License

Behold has no declared project license. The release archive includes Blood's license and third-party
notices in `blood-notices/`.
