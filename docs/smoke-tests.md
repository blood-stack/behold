# Release smoke checks

Build and install with `scripts/install` from the project root. Generate the
inputs with `scripts/fixtures`. Use a terminal with at least 80 columns.

## Stream and preview

**Action** Run `behold target/corpus/binary | cmp - target/corpus/binary`.

**Expected** Silent success. Redirection preserves every byte.

**Action** Run `behold -pp --color=always --max-bytes 2048 -r 1:3 -- target/corpus/medium.py`.

**Expected** Three colored Python rows starting at row_0000000. The shell
prompt has its usual style after the preview.

**Action** Run `behold -pp --color=always target/corpus/controls`.

**Expected** Control characters appear as replacement glyphs. No terminal
title change, clipboard operation or screen erase occurs.

## Interactive paging

**Action** Run `behold target/corpus/huge.py target/corpus/sample.blood`.
Press Space, g, then type `/row_0001214` and press Enter. Resize the pane,
press G, then ] and H. Press q twice.

**Expected** The first page appears while the row count is still growing.
The match is visible in reverse video. The final row is row_2097151.
The second file shows a Blood function. Help closes on the first q.
The second exits and restores the previous screen and normal input.

**Action** Repeat with `-X` and quit with Ctrl-C.

**Expected** The current screen stays in use and shell input is restored.
The automated PTY suite also sends external SIGINT and SIGTERM and compares
termios before and after each session.

## Regression and timings

**Action** Run `scripts/check` with a sibling banger clone or set
`BANGER_SOURCE` first. Then run `scripts/bench --json`.

**Expected** Both Blood versions pass the core suite. CLI, terminal and
banger checks pass. A missing clone prints a skip notice. Benchmarks emit
one JSON document on stdout and progress on stderr.

## Verify a release download

**Action** Download the Linux archive and SHA256SUMS from the same GitHub
release, verify the checksum and extract the archive as described in the
release notes. Build the matching source with the same Blood toolchain.
From the repository root run `scripts/verify-release PATH_TO_EXTRACTED_BEHOLD`
with the path to the extracted executable.

**Expected** A byte-for-byte match prints the local version and exits zero.
A mismatch exits nonzero before running either binary. Different toolchain
builds can produce different bytes, so compare the published checksum first.
