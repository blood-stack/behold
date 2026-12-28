# Build `behold` and `beholdcore`

## Objective

Build a single-binary Blood syntax viewer, streamer and interactive pager. Provide a pure `beholdcore` library, verified `banger` compatibility and reproducible benchmarks against `bat`, `cat` and `less`.

Keep the supplied v1 feature set, nine-card structure, security requirements and test minimums.

## 1. Grounded preflight

Local inspection found several differences from the metaprompt.

| Component | Observed | Decision |
|---|---|---|
| `behold` | Empty directory, no Git repository | Initialize `main` during implementation |
| GitHub | `blood-stack` exists, `behold` not found | Target public `blood-stack/behold` |
| Blood | `0.0.22` and `0.0.25` installed | Build app on `0.0.25`, test core on both |
| `banger` | Committed `0.0.22`, uncommitted `0.0.25` | Preserve existing edits |
| Clang | `clang-19` 19.1.1, no unversioned `clang` | Provide `scripts/cc` |
| `bat` | 0.23.0, `batcat` 0.24.0 | Benchmark installed versions explicitly |
| `cat` / `less` | 9.4 / 590 | Available |
| Benchmark tools | hyperfine 1.18.0, tmux 3.4, Python 3.12.3, GNU time | Available |

The [bat 0.27.0 release](https://github.com/sharkdp/bat/releases/tag/v0.27.0) provides the sanitization reference. Benchmark its builtin pager only when a compatible executable is available.

**Important integration correction.** Local `banger` at `0e9e3cb` routes most languages through `bbat`. It captures subprocess output before trimming to 512 KiB. Files above 2 MiB currently bypass highlighting entirely.

Supporting the `bat` command alone will miss most previews.

## 2. Day-0 gates

Complete these gates before generating executable feature cards.

- [x] **G1 — Compatibility.** Initialize the repository, save `plans/behold.md`, pin the app toolchain and compile a minimal shared core under both installed versions. Record compiler output, source revisions and compatibility findings in `docs/toolchain-notes.md`.
- [x] **G2 — API verification.** Compile small probes for `tui.Runtime`, `tui.TestApp`, terminal lifecycle, resize, bounded stdin, positional reads, broken pipes, mapping and byte scanning. Verify dependency locking and clean-checkout builds. Record working signatures in `docs/blood-apis.md`.
- [x] **G3 — Corpus.** Implement deterministic fixture generation with fixed seeds, exact byte sizes, line counts and hashes. Include every requested language sample and adversarial case. Record tool versions and methodology in `docs/bench-spec.md`.
- [x] **G4 — Performance.** Measure release startup, first output byte, highlighted prefix completion and first interactive frame. Compare equivalent operations against the installed rivals. Record raw samples, phase timings and bottlenecks.

Use buffered positional reads initially. Blood `0.0.25` exposes `std.sys.Stdio.write_out_no_sigpipe` and `std.sys.Fs.mmap_ro_fd`. Validate both experimentally before relying on them.

Keep `native/` absent unless profiling demonstrates an unavoidable pure-Blood gap exceeding 20%.

## 3. Architecture and behavior

### `beholdcore`

Pure Blood with no environmental or operating-system capabilities.

- Use checked `u64` offsets, byte views and compact styled spans.
- Index incrementally with 64-line checkpoints. Preserve CRLF, missing final newline and partial UTF-8 sequences across chunks.
- Store lexer state at checkpoints. Construct missing checkpoints progressively during first traversal. Subsequent jumps reuse established state.
- Implement all requested language families through shared byte-scanning routines and language-specific rules. Include Blood, `rc.conf`, filename and shebang detection.
- Provide `detect_lang`, `highlight_prefix`, `highlight_window` and `emit_sgr` using verified Blood types.
- Apply bounded operation budgets with resumable progress for indexing, highlighting and search.
- Implement literal smart-case search, exact-case override, bidirectional wrapping, visible match spans and progressive counts.
- Keep navigation, command entry, search editing, help, file switching and display toggles in a pure pager state machine.

### `behold`

- Read 64 KiB initially. Paint visible rows and one screen of lookahead before scanning the remainder.
- Continue indexing in bounded slices between input events. Prioritize navigation and cancel superseded search work.
- Support the complete requested CLI, including negative and context ranges, stdin, multiple files and preview limits.
- Default unformatted redirected output to byte-identical streaming. Sanitize terminal output and explicitly highlighted previews by default.
- Treat `--max-bytes` as a source-byte budget. Distinguish source limits from emitted ANSI byte limits.
- Stop quietly with exit zero on broken stdout pipes. Propagate unrelated I/O errors.
- Use ANSI16 and transparent backgrounds by default. Provide dark/light truecolor themes, Unicode symbols and optional Nerd Font icons.
- Implement all listed keybindings. Reserve `h` and `l` for horizontal navigation, `H` and `F1` for help.
- Clear the terminal on entry unless `-X` applies. Verify terminal restoration after normal exit, interruption and termination.

### `banger` compatibility

Support both observed invocation families, including `--`, `--line-range`, `-r` and `-pp`.

Validate output using the actual `bangercore.parse_sgr` return type, `Vec<Vec<Span>>`. Test ANSI16 foreground colors, truecolor, bold, italic and resets.

Deliver `docs/banger-integration.md` with a tested minimal patch that:

- Prefers `behold` for supported source languages.
- Preserves `bjq` and `bmd` specialist routes.
- Passes explicit source and row limits.
- Retains existing fallback behavior when `behold` is unavailable.
- Demonstrates direct `beholdcore` embedding with cancellation.

Keep sibling repository changes outside the default delivery scope.

## 4. Execution waves

Create isolated worktrees beneath `.worktrees/` after establishing the initial repository. Run independent cards concurrently within each wave.

| Wave | Card | Required passing tests |
|---|---|---:|
| 1 | `scaffold-gates` | types 8 |
| 2 | `buffer-sanitize` | buffer 14, sanitize 10 |
| 2 | `syntax` | syntax 24 |
| 2 | `search` | search 14 |
| 3 | `pager-core` | pager 20 |
| 4 | `cli-stream` | CLI 12 |
| 4 | `tui` | TUI 10 |
| 5 | `banger-wire` | compatibility 8 |
| 6 | `bench-tune` | All benchmark tracks and PTY checks |

**Minimum 120 tests.** Every card starts with a failing behavioral test. Require fresh type checking, linting and `scripts/check` evidence before integration.

Workers commit explicit owned paths only. The orchestrator integrates each wave, reruns combined checks, updates the plan with evidence and handles publication.

## 5. Benchmarks and acceptance

| Track | Measurement |
|---|---|
| A — Plain streaming | Byte equality, elapsed time, throughput and peak RSS |
| B — Highlighted previews | First byte, matched source prefixes, externally truncated output, full output and RSS |
| C — Interactive paging | First painted frame, page-down p95, EOF jump, search highlight p95 and RSS |
| D — Footprint | Stripped binary sizes and source line counts |

Use at least ten launches and twenty interactive samples per applicable measurement. Run private tmux sessions at `160×45`, with additional `80×24` compatibility captures.

Separate first-run observations from warmed runs. Never label uncontrolled filesystem cache state as cold. Verify equivalent visible content and actual syntax highlighting before comparing performance.

Publish machine-readable results through `scripts/bench --json` and document measurements, losses, unsupported comparisons and optimizations in `bench/RESULTS.md`.

Final acceptance requires:

- Both compiler versions passing the pure-core suite.
- All requested language families covered by representative tests.
- No runtime exit `101` across adversarial fixtures.
- Verified first frame before EOF indexing on huge files.
- Clean broken-pipe exits and terminal restoration.
- Successful real `banger` parser compatibility tests.
- A reproducible release build and installed `behold` executable.
- README, smoke tests, integration guide and benchmark evidence matching shipped behavior.

## Assumptions and remaining risks

Default to public `blood-stack/behold`, Blood `0.0.25` for the app, dual-version core compatibility and integration documentation without modifying sibling repositories.

The first uncached jump may require scanning earlier content to establish lexer state. Benchmark that cost separately from repeated jumps.

## Implementation record

- [x] Initialize empty main. Preserve all sibling changes, including banger's README, installer and workspace.
- [x] Scaffold and prove G1–G4 before feature work.
- [x] Buffer and sanitization, syntax, search.
- [x] Pager state, CLI streaming and interactive terminal.
- [x] Check banger in a disposable copy. Measure and install the release.

Run scripts/check and scripts/bench --json from a fresh checkout, then follow docs/smoke-tests.md.
One low-effort worker was requested after approval. Serialize worker assignments,
verify the combined result in main and keep the same acceptance thresholds.
Rollback by reverting the corresponding commits and restoring the previous installed binary.

### Scaffold evidence

The initial commit was 205e22e. See docs/toolchain-notes.md, docs/blood-apis.md
and docs/bench-spec.md. scripts/check returned 0 with 12 tests on 0.0.25,
8 on 0.0.22, zero lint findings and a release build. The clean-copy check
passed. Both Python test drivers initially reported missing executables.
python3 tests/corpus.py and python3 tests/bench.py --baseline then returned
0. bench/day0.json holds the eleven raw samples. Reproduce that baseline
only at the scaffold revision by copying target/behold to target/day0/behold.
The day-zero executable handles trusted benchmark inputs only. Do not install it.

The separate metaprompt was unavailable. Follow the approved behavior,
banger argument families and representative language fixtures. The user
declined to provide an additional list. Document shipped options and gaps.

### Implementation and verification

Scaffold commit f198137 recorded the day-zero gates. One isolated worker
handled Blood development in sequence. The orchestrator integrated the
owned files directly, added cross-chunk and range fixes, verified the combined
tree and retired the worktree. The published integration combines the
dependent cards so the release CLI, pager, evidence and guides stay together.

| Card | Evidence |
|---|---|
| scaffold-gates | Eight checked offset cases and four host API probes |
| buffer-sanitize | 16 buffer cases and 11 sanitization cases |
| syntax | 39 tests including 37 language, filename and shebang examples |
| search | 14 cases including cross-budget hits and wrapping |
| pager-core | 24 pure navigation, edit and toggle cases |
| cli-stream | 28 black-box cases including raw bytes, EPIPE and /dev/full |
| tui | 15 PTY tests including both signals, search repeat, resize and first paint |
| banger-wire | 12 real-parser, embedding and patch tests using banger 0e9e3cb |
| bench-tune | Four tracks in bench/results.json, reviewed in bench/RESULTS.md |

RED evidence included missing core symbols, wrong prefix rows on the probe,
7/12 failing integration cases and a missing alternate-screen transition.
The one-byte lexer test found missing state at line 64. Focused stream tests
also caught duplicate numbering, relative end ranges, CRLF styling, U+061C,
and a split block-comment opener. All passed after the fixes.

Final scripts/check exited 0 with no lint findings, 116 Blood tests on 0.0.25,
112 pure tests repeated on 0.0.22, 28 CLI tests, 15 PTY tests and 12 parser
tests. That is 171 distinct tests. All 51 fixtures completed full highlighted
output with exit 0. python3 tests/corpus.py and python3 tests/bench.py against
both JSON files passed. git apply --check passed in the sibling without
changing it. The three protected files retained their original changes.

A clean source export passed scripts/check before the full-corpus sweep was
made a permanent CLI test. scripts/install, that clean build and the measured
release produced SHA-256 4155b4e7edb13f8001293afd7d739f12338fee95d3eacf43d1e11e9b9ca0e6c7.
The installed version printed behold 0.1.0, binary output matched cmp, and
the three-row preview showed ANSI keywords and comments in fish.

### Review and rollback

The verified list in README.md defines this delivery. The absent metaprompt
prevents exact parity checks against any additional flags or languages.
The pager retains indexed source bytes and the 128 MiB benchmark reached
166,436 KiB RSS. Negative stdin ranges buffer input. The lexer uses shared
rules and has no full grammar parser. Compare equivalent visible content,
not token counts. The installed bat versions lack the requested builtin
pager. No banger installation or source change was made. No previous Behold
binary was present. Remove the installed executable to uninstall or rebuild
a reviewed release. Do not install the day-zero probe.
