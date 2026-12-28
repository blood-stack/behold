# Blood API probes

Run `scripts/check` to exercise the API tests in `app/api_tests.blood`.
These calls were checked against the 0.0.25 distribution on Linux.

- `std.os.args()` excludes the executable. A single filename has index zero.
- `std.sys.Fs.open(path, .Read)?` returns an owned descriptor. Use
  `defer std.sys.close_quiet(move fd)`. The call
  `std.sys.Fs.read_at(fd, offset, count, mut bytes)?` appends to the
  destination and returns the byte count as `u64`.
- `std.sys.Fs.mmap_ro_fd(fd)?` returns a `std.ReadMap`. Its view agreed
  with a positional read at offset one. Release with `std.ReadMap.close(move mapping)?`.
  Positional reads avoid faults when another process truncates the file.
- `std.bytes.find_byte(view, from, to, byte)` returns the matching offset
  or the exclusive end. Both versions implement this operation.
- `std.sys.Stdio.read_in_max(mut bytes, count)?` consumes at most the specified
  number of bytes. The baseline pager used one byte.
- `std.sys.Stdio.write_out_no_sigpipe(view)?` returned an I/O error with
  stdout connected to a pipe whose reader had already closed. The probe
  exited 1 through its catch handler, proving it survived SIGPIPE. The final
  writer must treat only `.BrokenPipe` as successful termination.
- `tui.TestApp.new<u8>(80, 24)` creates a harness with a
  `tui.Runtime<u8>` in `.rt`. Both support `.resize(cols, rows)`.
  The harness decoded a single key after resizing to 160×45 and back.
- `terminal.host_open_fds(input, output, options)` returns a linear host.
  Invalid descriptors produced an inactive host with nonzero close status.
  `terminal.Host.close(move host)` consumes it. Live sessions use
  `terminal.Host.open_options(options)`, `.size()`, `.write(view)` and
  `.read(deadline_ns, mut buffer)`. A zero deadline waits indefinitely.
