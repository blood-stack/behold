# Repository preflight

The repository visibility probe stopped at argument validation. The wrapper
rejected the underlying CLI's --json option. A memory search for “gh-axi repo
view unknown flag --json” found no applicable incident. The wrapper help
lists a positional repository. That syntax returned public visibility for
blood-stack/banger and REPO_NOT_FOUND for blood-stack/behold. No changes
were made by either probe. Use the wrapper's native output during publication.
