# Present Behold on GitHub

Make the public repository useful to a Linux developer deciding whether
to install the viewer. Check the published page, capture the release, then
verify GitHub metadata, links and the first versioned download.

- [x] Verify public admin access, empty topics, no homepage or release,
  matching 0.1.0 manifests and a clean checkout at f725f32.
- [x] Scan the source tree, review the default GitHub card and run Blink.
- [x] Capture the pager and preview in a private X display. Check the
  social image at full size and 400 px. Keep product output unmodified.
- [x] Revise the README, About and topics. Leave app behavior, visibility,
  homepage and licensing unchanged.
- [x] Verify the archive, release notes, links, image paths and staged
  privacy scan. Prepare v0.1.0 for publication from the verified commit.

## Scope and verification

Use the installed executable and the flags documented in its help. Build
and test via scripts/check. Compare the binary to the measured SHA-256 and
run the unpacked binary. Check relative asset paths and GitHub's rendered
README. Verify metadata through the GitHub API and compare the release tag
to main. A tracked social PNG needs a separate settings upload. Do not claim
activation based on the repository file.

The existing About was “Syntax viewer, streamer and terminal pager written
in Blood”. Restore it and remove only newly added topics to roll back metadata.
Revert the presentation commit for a source rollback. Leave published tags
intact. There is no project license or live demo to advertise.

## Review notes

- scripts/check passed 116 Blood tests, 28 CLI, 15 terminal and 12 banger
  checks. The 112 core cases also passed on 0.0.22. Lint found no issues.
- The two xterm captures show a search for s.query and a six-line preview.
  The card uses a separate, unmodified capture of a Python file. At 400 px
  both deploy matches remain legible. The PNG is 1280×640 and 78,530 bytes.
  GitHub initially served its automatic 1200×600 card. Chrome was signed out,
  so the custom upload remains a separate owner action.
- The GitHub API returned the new About and ten topics. None were removed.
  All local README links and both example outputs passed direct checks.
  This repository has no scripts/readme helper.
- The Linux x86-64 archive includes dependency notices. sha256sum -c
  succeeded. An isolated install printed behold 0.1.0 and matched the
  benchmarked executable byte for byte. The final delivery checks compare
  the published tag, download, rendered README and Blink audit.

## Publication checks

- [x] GitHub main and the v0.1.0 tag both resolved to 19718e4 at publication.
  The release is public. SHA256SUMS verified the downloaded archive, and
  scripts/verify-release confirmed its executable matches the local build.
  The follow-up only adds verification instructions, the comparison helper
  and its incident record. Keep v0.1.0 at its original commit.
- [x] Chrome showed both README captures and the Linux release. The three
  hosted PNGs and README matched the committed files. The final About is
  “Preview code by line or byte. Pipe files unchanged. Built in Blood.”
  Blink saw the updated text and GitHub's generated 1200×600 PNG. Four
  platforms may shorten the generated title. The proposed 1280×640 card
  still requires a signed-in upload in GitHub Settings.
