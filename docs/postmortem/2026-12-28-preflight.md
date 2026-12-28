# Repository preflight

The repository visibility probe stopped at argument validation. The wrapper
rejected the underlying CLI's --json option. A memory search for “gh-axi repo
view unknown flag --json” found no applicable incident. The wrapper help
lists a positional repository. That syntax returned public visibility for
blood-stack/banger and REPO_NOT_FOUND for blood-stack/behold. No changes
were made by either probe. Use the wrapper's native output during publication.

A clean run also exposed two harness assumptions. The shell opens redirected
output before the generator creates target. Redirect only after creating the
directory, or use the generator's own manifest. The corpus test passed twice.
The first frame probe failed before measuring a pane because tmux 3.4 rejects
respawn-pane -P. Verify the installed command signature and read pane_pid
through display-message instead.

No relevant memory match for “tmux respawn-pane unknown flag”. The corrected
160×45 launch worked. The 45-line probe scrolled row 1 off an 80×24 pane,
leaving rows 22–44. Record that baseline limitation and keep the small-pane
assertion for the real pager.

The corrected baseline and tests/bench.py --baseline both passed. Invoking
the pane program as separate arguments also eliminated shell startup from
the timed region. The revised first frame read 69,684 process bytes including
loader activity. GNU time separately measures peak RSS because a forked
Python parent's high-water mark distorted the initial wait4 readings.
