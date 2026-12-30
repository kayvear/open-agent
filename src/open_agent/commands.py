"""Runs one command that the user has already approved."""

import os
import signal
import subprocess
import threading

TIME_LIMIT = 60  # seconds
KEEP = 5_000  # how much we keep from the start of the output, and again from the end
PRIVATE = {"OPENROUTER_API_KEY"}  # never passed to a command


def stop(process):
    """Stop a command and what it started. It has its own process group, so this can't stop us."""
    try:
        if hasattr(os, "killpg"):
            os.killpg(process.pid, signal.SIGKILL)
        else:  # Windows
            process.kill()
    except (ProcessLookupError, PermissionError):  # nothing left to stop
        pass


def run(command, folder):
    """Return (exit code, output). The exit code is None if the command ran out of time."""
    process = subprocess.Popen(
        command,
        shell=True,
        cwd=folder,
        env={name: value for name, value in os.environ.items() if name not in PRIVATE},
        stdin=subprocess.DEVNULL,  # so it can't wait for typing, or take ours
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    timed_out = threading.Event()

    def out_of_time():
        timed_out.set()
        stop(process)

    timer = threading.Timer(TIME_LIMIT, out_of_time)
    timer.start()
    start, end, size = b"", b"", 0
    try:
        # Keep only the start and end as we go, so endless output can't fill the memory.
        while chunk := process.stdout.read1(65_536):
            size += len(chunk)
            room = KEEP - len(start)
            start += chunk[:room]
            end = (end + chunk[room:])[-KEEP:]
        code = process.wait()
    finally:  # also after Ctrl-C
        timer.cancel()
        stop(process)  # anything it left running in the background
        process.stdout.close()
        process.wait()

    left_out = size - len(start) - len(end)
    middle = f"\n[Shortened: {left_out} bytes left out here.]\n".encode() if left_out else b""
    return None if timed_out.is_set() else code, (start + middle + end).decode("utf-8", errors="replace")
