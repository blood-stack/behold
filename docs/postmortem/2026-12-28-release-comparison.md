# Verifying the first public download

The published SHA256SUMS check passed, then an ad hoc comparison exited 2.
The command ran inside a nested download directory and traversed one parent
too many to reach target/behold. No release files changed. A memory search
for “cmp relative path release download no such file” identified path
discovery guidance. Listing both files from the repository root located
two 666,016-byte executables. Verify them using a root-relative comparison.

The release check now resolves the build from the script location and the
download from the caller's directory. Both the root and nested-directory
checks passed. The check rejected a different file. The downloaded executable
reported behold 0.1.0. No replacement upload was necessary.
