# Reproducing the measurements

Build the release with `scripts/build`, generate data with `scripts/fixtures` and
run `scripts/bench --json` on Linux. Save stdout to a file. Progress goes to
stderr. Run `python3 tests/corpus.py` to compare two independently generated
manifests with the actual bytes. The generated fixtures occupy about 134 MiB.

## Inputs

The tracked [manifest](../bench/manifest.json) fixes each name, SHA-256, byte
length and logical line count (LF count plus a nonempty unterminated tail).
The random input uses Python 3.12 Random seed 1214. Other cases are fixed.
Numbered Python rows occupy exactly 64 bytes including LF. The 1 MiB input
contains 16,384 rows and the 128 MiB input contains 2,097,152. The corpus
also exercises split UTF-8 and CRLF, long lines, terminal controls, invalid
encodings, a missing final LF, multiline comments, language names and shebangs.
The benchmark checks fixture hashes before starting.

## Protocol

- The first of eleven launches is reported separately. Subsequent ten are
  repeated measurements. Filesystem cache state is uncontrolled. Report the
  median of repeats. For actions retain the first observation, then report
  nearest-rank p95 over twenty more, with first and repeat EOF jumps separate.
- Track A streams the 1 MiB source through a pipe drained by Python. Verify
  every byte in a separate capture. Timing includes process creation, pipe
  transfer and exit. First byte is observed on an unbuffered one-byte read.
  GNU time measures peak RSS in separate launches to a null sink to avoid
  inheriting the Python parent's peak from wait4.
- Track B checks the first 45 source rows and the whole source against
  ANSI-stripped output. Require color and preserve trailing spaces. External
  truncation closes the reader at 16,384 **emitted** bytes. Different styles
  can cover different source lengths there. Do not compare it as equal work.
- Track C runs private tmux servers with a 160×45 pane, then checks 80×24.
  Clock from direct pane respawn through named rows appearing in capture-pane.
  The measurements include subprocess and tmux polling overhead. Read Linux
  process counters at paint and after navigation. Send Space, search for
  successively later numbered rows, then G and g. Measure visible content,
  including styled search results. No global tmux options or sessions change.
- Track D strips copies in a temporary directory. Count application and
  library Blood source lines including comments and manifests, excluding tests
  and dependencies. Rival source trees are unnecessary for executable sizes.

## Day-zero release probe

The scaffold measurement in [day0.json](../bench/day0.json) used Linux x86-64,
Ryzen 5 5500, Python 3.12.3, tmux 3.4, GNU time, cat 9.4, less 590, bat 0.23.0
and batcat 0.24.0. Hyperfine 1.18.0 was available. The custom harness separates
first byte and complete output. The probe read at most 64 KiB before painting,
colored only the first token of each line and displayed 45 lines even on
smaller terminals. It was a startup and I/O experiment on trusted input.
There was no functional search, responsive layout or complete lexer at this stage.

| Operation | Probe median ms | Comparison median ms |
|---|---:|---|
| Stream first byte / exit | 0.88 / 1.58 | cat 1.41 / 3.03 |
| Prefix first byte / exit | 0.73 / 0.83 | bat 8.28 / 12.18, batcat 12.52 / 17.89 |
| 160×45 paint | 19.06 | less 24.32 |

The first run revealed substantial shell startup cost. Direct exec removed
that variable. Polling dominates the probe frame timing. The narrow lexer
makes these numbers unsuitable for rating release highlighting quality.
No evidence here justifies a native accelerator. Neither installed bat has
the requested 0.27 builtin pager.
