# Previewing source in banger

Build Behold, run the compatibility check and review [the optional patch](banger.patch).
The check extracts two files from a pinned banger commit into a temporary
workspace. Your banger checkout and its installed executable stay unchanged.

## Reproduce the check

From Behold, run `scripts/build` and `scripts/check-banger`. By default the
second command reads Git objects from `../banger`. Set `BANGER_SOURCE` to any
clone containing [0e9e3cb](https://github.com/blood-stack/banger/commit/0e9e3cb9af34036f812830f254b36c0e557eee39).
The check compiles the original `core/types.blood` and patched
`core/textprev.blood` with Blood 0.0.25. It uses the real
`bangercore.parse_sgr([u8]) -> Vec<Vec<Span>>`. The twelve tests cover both
command families, exact foreground values, style flags and reset, a large
source, specialist routing, fallback, and direct embedding. Small shell
stand-ins identify which fallback program ran. The highlighted bytes come
from the release binary.

Both of these commands work with a literal filename after `--`.

```sh
behold -pp --color=always -r 1:45 -- example.py
behold --color=always --style=plain --paging=never --line-range 1:45 -- example.py
```

## Optional routing change

Review the patch against the pinned revision before applying it in a banger
clone. Use `git apply --check /path/to/behold/docs/banger.patch` there.
Applying it and rebuilding banger are separate opt-in steps.

- The existing binary check runs first. Existing bbat and bat source routes
  and extensionless scripts try Behold before the old size cutoff. JSON and
  Markdown keep the existing specialist and size policies.
- The subprocess gets `--max-bytes 524288` and `--max-lines` equal to the
  visible rows plus one. The extra row tells banger when to show truncation.
  Missing tools, timeouts and nonzero exits follow the previous route.
- These are source limits. Color expands the output. Banger still captures
  the child stdout before applying its 512 KiB parser limit. For a strict
  capture-memory budget, embed the library or drain the pipe incrementally.
  The pre-existing ten-second timeout remains in force.

## Embedding with cancellation

Add Behold's `core` directory as a workspace member named `beholdcore` and
a dependency on that package. Keep a generation number in the caller. Drop
the old window when the selection changes. This example uses a zero byte
budget to cancel the next slice. The running call never needs OS access.

```blood
let b = src.view_of()
let lang = beholdcore.detect_lang("x.blood", b)
let first = beholdcore.highlight_prefix(b, lang, 8)
let cancelled = beholdcore.highlight_window(b, lang, first.end, first.state, 0)
assert cancelled.end == first.end && cancelled.spans.len() == 0
let next = beholdcore.highlight_window(b, lang, first.end, first.state, 32)
let output = beholdcore.emit_sgr(b, next, "ansi")
let lines: Vec<Vec<Span>> = parse_sgr(output.view_of())
```

The compiled example lives in [the compatibility suite](../tests/banger.blood).
For arbitrary input split at complete UTF-8 and token boundaries. Use
`complete_bytes` and `chunk_end` with the previous lexer state to retain an
incomplete suffix. For jumps use `LineIndex.index_syntax` with the growing
source view, then `offset` and `state_at` for the desired zero-based row.
