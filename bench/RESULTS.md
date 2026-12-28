# Behold release measurements

Run `scripts/bench --json` after building the release. The [raw samples](results.json)
include the binary SHA-256. The [method](../docs/bench-spec.md) describes the corpus,
verification and timer boundaries. These numbers come from a shared Linux x86-64
host with a Ryzen 5 5500. Scheduling noise and tmux subprocesses affect latency.
The first observation is separate from the ten repeated launches. None of the
observations establishes a cold cache.

## A. Byte-preserving output

All 1,048,576 bytes matched. Values after the first column of measurements are
medians of the ten repeats. GNU time measured RSS in separate runs.

| Tool | First run ms | First byte ms | Exit ms | MiB/s | Peak KiB |
|---|---:|---:|---:|---:|---:|
| Behold | 1.27 | 0.71 | 1.26 | 797 | 2,304 |
| GNU cat 9.4 | 3.61 | 1.77 | 3.67 | 274 | 1,920 |

This short transfer includes process launch and a Python pipe reader. It
cannot establish sustained disk throughput. Cat used less memory.

## B. Highlighted Python

Both the 45-row prefix and full 1 MiB file matched the source after removing
SGR. Every output had color. The lexers produce different amounts of styling.
For 45 rows Behold emitted 5,175 bytes and both bat versions emitted 18,180.
The smaller amount of markup and simpler lexical rules contribute to the gap.

| Tool | Prefix first run ms | First byte ms | Prefix exit ms | External cut ms | Full exit ms | Full peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| Behold | 16.01 | 3.35 | 4.15 | 6.98 | 16.00 | 2,560 |
| bat 0.23.0 | 11.25 | 8.16 | 12.62 | 43.78 | 1,070.84 | 8,768 |
| batcat 0.24.0 | 70.47 | 32.83 | 49.43 | 34.15 | 1,782.89 | 11,968 |

External cut closes the pipe after 16 KiB of output. It exercises downstream
cancellation at unequal source positions. No RSS was sampled for that cut.
Behold's first prefix launch took longer than bat 0.23.0's first launch.

## C. 128 MiB interactive file

The first G was sent immediately after the last startup capture. Each
subsequent action group includes twenty repeated observations. Times are ms.

| Tool | First frame run | Median frame | First G | Repeat G p95 | Page p95 | Search p95 | Peak KiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Behold | 60.92 | 99.78 | 596.11 | 18.12 | 16.69 | 31.17 | 166,436 |
| less 590 | 49.36 | 36.73 | 23.39 | 22.93 | 32.30 | 26.97 | 2,672 |

All Behold frames were observable before the process had read the full input.
The 80×24 compatibility captures also displayed the requested rows. Both
pagers navigated to the final numbered line and visibly styled search hits.
Less displayed plain Python. Its startup, first end jump, search p95 and
peak memory were better here. Neither installed bat has the 0.27 builtin
pager, so there is no comparison for that mode.

Behold retains the indexed source, which explains most of the memory cost.
It scans for lexer state during the first traversal, skips span allocation
during indexing, and records offsets and states every 64 lines. Later jumps
can start at an existing checkpoint. Rendering advances the previous row's
lexer state instead of replaying the whole block for every visible row.
A bounded source cache is the main remaining opportunity. No native
accelerator was added.

## D. Footprint

| Executable | Stripped bytes |
|---|---:|
| Behold | 666,016 |
| bat | 5,467,224 |
| batcat | 5,289,400 |
| cat | 39,384 |
| less | 194,952 |

The Behold build contains 971 non-test Blood lines including manifests.
Comparable source trees for the installed rivals were not measured. The
binary is larger than cat and less and smaller than both bat executables.
