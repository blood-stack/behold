# Behold

Read a source file in a terminal, pipe its original bytes into another tool,
or render a bounded, highlighted preview. One Linux executable handles all
three. The pure Blood library `beholdcore` also works without a terminal.

```sh
behold app/main.blood
behold -pp --color=always --max-bytes 524288 -r 1:45 -- app/main.blood
behold app/main.blood core/search.blood > combined.blood
```

## Build and install

Install Blood 0.0.25, Git, tar, Clang 19 and LLD. Run `scripts/install` from
the checkout. It builds a release at `target/behold`, installs it under
`$HOME/.local/bin` and compares the installed bytes. Override `PREFIX` to
choose another installation prefix. Put its bin directory on PATH.

The build extracts six packages from a [pinned Blood revision](docs/toolchain-notes.md).
Set `BLOOD_SOURCE` to a local Git clone for offline builds. Otherwise the
build can clone the tag into the ignored target directory. The executable
does not invoke bat, less, a shell or a language server.

## Choose the output

With a file and both terminal descriptors attached, Behold opens a pager.
Piped input, a filename of `-`, line selections and redirected output use
the streaming path. Concatenation inserts no extra separators. Explicit
ranges with both endpoints omitted or spanning the entire file can still page.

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
Use a preview limit for very large files. The first end jump may wait for
indexing. Subsequent jumps reuse saved offsets and lexer state.

## Verify and integrate

Run `scripts/check` with both Blood 0.0.25 and 0.0.22 installed and Python
3.12 available. The older compiler runs the pure core. The application and
PTY checks use 0.0.25. An available sibling banger checkout enables twelve
additional [parser and routing checks](docs/banger-integration.md).

- [Manual smoke checks](docs/smoke-tests.md)
- [Blood API notes](docs/blood-apis.md)
- [Benchmark procedure](docs/bench-spec.md) and [results](bench/RESULTS.md)
- [Implementation and verification record](plans/behold.md)
