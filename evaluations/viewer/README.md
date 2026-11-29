# Local evidence workbench

Run `python3 evaluations/viewer/server.py` from the repository, then open
http://127.0.0.1:4290 . Python 3.9+, Node.js 20+ and Git history are required.
No SDK keys or management credentials are used.

The three allowlisted commands show the historical merged sandbox diff, run
current offline sandbox tests, and reproduce the exact merged application from
Git into a temporary local release. The last check starts two localhost-only
processes, reads behavior/revision over HTTP, and stops them. Each process reports its own OS-assigned port, so unrelated listeners cannot
supply the readback. It fails if expected history is unavailable. It is not a production
deployment, universal consumer discovery or archive tool. Diff/release are bound
to the real cleanup merge 9cfb1b0, not invented from UI labels.

This utility wraps real commands and displays their actual stdout/stderr. It
must only be run on a trusted checkout. It binds to localhost, accepts only
same-origin POST execution, has no arbitrary command input and never mutates
Flagsmith. Do not expose it through a tunnel or public host.
