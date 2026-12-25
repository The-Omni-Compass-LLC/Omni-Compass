# SPDX-License-Identifier: LicenseRef-OmniCompass-Evaluation-1.0
# Copyright (c) 2026 Dubra Software Inc. / The Omni-Compass LLC. All rights reserved.
# Evaluation and Simulation use only; any commercialization, monetization or other use requires a signed, paid
# Omni-Compass Enterprise License or, for a pilot, a signed, paid pilot agreement. See LICENSE, NOTICE and DISCLOSURES.md.
# All patents, copyrights and trademarks filed in the USA. www.omni-compass.com
"""A manager in a network of its own, as a pod has, so two managers that both bind a fixed port (the
cluster-proportional-autoscaler's health server and Knative's stats server both take :8080, written in their code) run
side by side on one machine. Called by standard/more_managers_local.py.

  outside   a relay listens on a Unix socket and joins each connection to the stack's API server (127.0.0.1:PORT)
  inside    `python3 podnet_local.py inside SOCKET PORT -- COMMAND...` run under `unshare -n` (a new network namespace):
            it brings the namespace's loopback up, listens on 127.0.0.1:PORT and joins each connection to the Unix
            socket, then runs COMMAND; the manager reaches the API server at the same address as in its kubeconfig and
            binds its own ports where nothing else is
"""
from __future__ import annotations

import fcntl
import os
import signal
import socket
import struct
import subprocess
import sys
import threading


def _pipe(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        for s in (a, b):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def _join(a, b):
    threading.Thread(target=_pipe, args=(a, b), daemon=True).start()
    threading.Thread(target=_pipe, args=(b, a), daemon=True).start()


def outside(sock_path, port):
    """The relay beside the API server: every connection on the Unix socket joined to 127.0.0.1:port."""
    if os.path.exists(sock_path):
        os.unlink(sock_path)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(sock_path)
    srv.listen(64)

    def serve():
        while True:
            c, _ = srv.accept()
            try:
                up = socket.create_connection(("127.0.0.1", port))
            except OSError:
                c.close()
                continue
            _join(c, up)
    threading.Thread(target=serve, daemon=True).start()
    return srv


def _loopback_up():
    SIOCGIFFLAGS, SIOCSIFFLAGS, IFF_UP = 0x8913, 0x8914, 0x1
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        req = struct.pack("16sH", b"lo", 0)
        flags = struct.unpack("16sH", fcntl.ioctl(s.fileno(), SIOCGIFFLAGS, req))[1]
        fcntl.ioctl(s.fileno(), SIOCSIFFLAGS, struct.pack("16sH", b"lo", flags | IFF_UP))


def inside(sock_path, port, cmd):
    _loopback_up()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen(64)

    def serve():
        while True:
            c, _ = srv.accept()
            u = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                u.connect(sock_path)
            except OSError:
                c.close()
                continue
            _join(c, u)
    threading.Thread(target=serve, daemon=True).start()
    p = subprocess.Popen(cmd, preexec_fn=_die_with_parent)

    def forward(sig, _frame):   # the arm's stop reaches the manager itself, never only this launcher (25 December: the
        if p.poll() is None:    # manager outlived its arm, orphaned, when the launcher died on the arm's SIGTERM)
            p.send_signal(sig)
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, forward)
    return p.wait()


def _die_with_parent():
    """In the manager's process before it starts: if this launcher dies anyway (SIGKILL), the kernel stops the manager too."""
    import ctypes
    PR_SET_PDEATHSIG = 1
    ctypes.CDLL(None, use_errno=True).prctl(PR_SET_PDEATHSIG, signal.SIGTERM)


def spawn(arm, name, cmd, api_port, deploy=None):
    """Run cmd as arm.spawn would, in a network of its own reaching only the stack's API server. The relay beside the API
    server is made once; a restart by the manager host (deploy) runs the manager again in a new network of its own."""
    # a Unix socket's path holds at most 107 bytes and a runner's work path can be longer (25 December, on GitHub:
    # "AF_UNIX path too long"): the socket sits in the machine's temporary directory, named by the arm and the manager
    import hashlib
    import tempfile
    sock = os.path.join(tempfile.gettempdir(),
                        "omni-pn-" + hashlib.sha256(str(arm.work / name).encode()).hexdigest()[:16] + ".sock")
    arm._podnet = getattr(arm, "_podnet", []) + [outside(sock, api_port)]
    # a new network namespace needs root: GitHub's runner is not root and has sudo without a password
    pre = [] if os.geteuid() == 0 else ["sudo", "env", f"PATH={os.environ.get('PATH', '')}"]

    def wrap(c):
        return [*pre, "unshare", "-n", sys.executable, os.path.abspath(__file__), "inside", sock, str(api_port), "--", *c]
    return arm.spawn(name, cmd, deploy=deploy, wrap=wrap)


if __name__ == "__main__" and len(sys.argv) > 4 and sys.argv[1] == "inside":
    sep = sys.argv.index("--")
    sys.exit(inside(sys.argv[2], int(sys.argv[3]), sys.argv[sep + 1:]))
