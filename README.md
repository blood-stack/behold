# Behold

A Linux terminal pager that highlights source code and preserves the original bytes in a pipe.

![Behold searching its own Blood source for s.query, with numbered lines, highlighted matches and a running count](assets/search.png)

When you’re tracing a bug, open a file and jump between matches without
waiting for the whole file to be indexed. When you’re building a file
manager, use the same executable to preview the first 45 lines with a hard
limit on source bytes.

## Tech stack and why

- **Blood** builds the viewer and pager into a single executable. It runs
  without a separate highlighter, pager or language server.
- **[beholdcore](core/)** keeps the lexer, search and navigation independent
  of file and terminal access. An embedding app can supply its own byte
  slices and stop work between windows.
- **[Blood’s terminal package](docs/blood-apis.md)** handles key events,
  resizing and terminal restoration. Python drives a real pseudoterminal
  in [the regression suite](tests/terminal.py).

## Quick start

Download the [Linux x86-64 release](https://github.com/blood-stack/behold/releases/latest)
and follow the checksum and installation steps there, or [build from source](#build-from-source).
From this checkout, open the search implementation with line numbers.

```sh
behold --theme dark -n core/search.blood
```

Type `/s.query` and press Enter to reproduce the search above. Press `n`
for the next match, `N` to go back and `q` to quit.

### Preview a range

Use `-pp` to skip the pager and `-r` to select lines. This example prints
the first six lines of Behold’s offset helper.

```sh
behold -pp --theme dark -r 1:6 core/types.blood
```

![A terminal prints six highlighted lines from core/types.blood and returns to the shell prompt](assets/preview.png)

For a file manager, force color even when stdout is a pipe. This command
reads at most 512 KiB of source and displays at most 45 lines. ANSI codes
can make the output larger than the source budget.

```sh
behold -pp --color=always --max-bytes 524288 -r 1:45 -- app/main.blood
```

### Pipe the original bytes

Without formatting flags, redirected output contains the original bytes.
This example combines two files without adding a separator.

```sh
behold app/main.blood core/search.blood > combined.blood
```

## Build from source

Install Blood 0.0.25, Git, tar, Clang 19 and LLD. From the repository root,
run the installer and verify the executable.

```sh
scripts/install
"$HOME/.local/bin/behold" --version
```

The installer builds `target/behold`, copies it to `$HOME/.local/bin` and
compares the bytes. Add that directory to PATH. Set `PREFIX` for a different
installation prefix, or use `scripts/build` to build without installing.

The build extracts six packages from a [pinned Blood revision](docs/toolchain-notes.md).
Set `BLOOD_SOURCE` to a local Git clone for offline builds. Otherwise the
build can clone the tag into the ignored target directory.

## Choose the output

Behold opens a pager when stdin and stdout are terminals and the inputs
are named files. Piped input, a filename of `-`, partial line ranges and
redirected output use the streaming path. Run `behold --help` for all options.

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

Ranges accept `5`, `2:5`, `:5`, `5:`, `-5:` (last five), `5:+2` (5 through
7) and `5::2` (two lines of context on either side of 5). Relative ranges
need a counting pass on a file and buffer the selected source budget on
stdin. Use a byte limit with unbounded input.

Unformatted redirected output preserves arbitrary bytes. Terminal output,
numbered output and explicit color previews replace unsafe controls, invalid
UTF-8 and bidi overrides. CRLF displays as LF. ANSI styling can increase
output size. A closed stdout pipe exits successfully. Other I/O failures
return 1 and invalid options return 2.

## Navigate

Press `H` or F1 in the pager to see the shortcuts.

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

Search treats punctuation literally. A capital ASCII letter enables exact
case. Lowercase queries fold ASCII case by default. A plus sign after the
line count means indexing is still underway. Match counts update as scanning
progresses. File contents are never modified.

## Coverage and limits

The shared lexer recognizes Blood, C-family languages, Rust, Go, Python,
JavaScript and TypeScript, shell and fish, SQL, markup, CSS, configuration,
diffs, Markdown and other [tested examples](core/syntax_tests.blood).
It recognizes rc.conf, Makefile, Dockerfile and common shebangs. Rules are
lexical. Embedded languages, complex strings and nested comments can differ
from full language grammars. Split tokens can lose styling.

The pager reads 64 KiB first, builds 64-line checkpoints and continues in
bounded slices. It retains the bytes read. Memory grows with file size.
The first jump to the end may wait for indexing. Subsequent jumps reuse
saved offsets and lexer state. On the [128 MiB
benchmark](bench/RESULTS.md), the pager peaked at about 163 MiB of memory.
Use `--max-bytes` when you only need a preview.

## Verify and integrate

Run `scripts/check` with both Blood 0.0.25 and 0.0.22 installed and Python
3.12 available. The older compiler runs the pure core. The application and
PTY checks use 0.0.25. An available sibling banger checkout enables twelve
additional [parser and routing checks](docs/banger-integration.md).
Set `BANGER_SOURCE` if the clone is elsewhere. The check uses a temporary
copy and leaves the original checkout alone.

- [Manual smoke checks](docs/smoke-tests.md)
- [Blood API notes](docs/blood-apis.md)
- [Benchmark procedure](docs/bench-spec.md) and [results](bench/RESULTS.md)
- [Implementation and verification record](plans/behold.md)

## License

Behold has no declared project license. The release archive includes
Blood’s license and third-party notices in `blood-notices/`.
