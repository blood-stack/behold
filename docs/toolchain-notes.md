# Blood compatibility

Run `scripts/check` from a fresh checkout with both Blood versions installed.
It prepares dependencies, checks and lints the application and core, tests
both, repeats core tests in a temporary older workspace and builds the release.
Clang 19 and LLD 19 worked on Linux. Set `BEHOLD_CLANG` to override discovery.

The day-zero probe ran against these installations and source tags.

| Compiler output | Upstream Git revision |
|---|---|
| blood 0.0.22 (#22a8a91f, store vintage #97d9c993) | 0d07ddcf89721ce27cff19f8a346029fc0f28937 |
| blood 0.0.25 (store vintage #e480e909) | 427981f4d5a53da52eaa1f70b75170bd23c2de46 |

The eight offset tests first failed with `unbound_name: bounded_end`.
Both compilers then reported `executed=8 passed=8 failed=0`. The older
workspace needs explicit `BLOOD_TOOLCHAIN=0.0.22` because the launcher refuses
implicit checkout pins below 0.0.24. The application stays on 0.0.25.

The dependency lock is the full upstream commit in `scripts/build`.
It archives six workspace packages from a local Blood clone (`BLOOD_SOURCE`)
or clones the release tag and archives the same commit. The compiler rejected
the alternate location `target/pkg/tui` because upstream batch globs require
`pkg/tui`. The generated package tree stays outside version control.
A clean source-only copy with no prior package directory passed check, lint,
12 application and core tests, eight older core tests and the release build.
