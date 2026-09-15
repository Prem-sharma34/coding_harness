import os
import signal
import subprocess

from tools.paths import inside

DEFAULT_TIMEOUT_S = 30
MAX_TIMEOUT_S = 120
MAX_CHARS = 10_000


def run_bash(working_directory, command, cwd=".", timeout=None):
    if not str(command or "").strip():
        return "Error: command is required"

    target, err = inside(working_directory, cwd or ".")
    if err:
        return err
    if not target.is_dir():
        return f'Error: "{cwd}" is not a directory'

    timeout_s = DEFAULT_TIMEOUT_S if timeout is None else float(timeout)
    if timeout_s <= 0:
        return "Error: timeout must be > 0"
    timeout_s = min(timeout_s, MAX_TIMEOUT_S)

    try:
        proc = subprocess.Popen(
            ["bash", "-c", command],
            cwd=str(target),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
    except OSError as exc:
        return f"Error: failed to start command: {exc}"

    timed_out = False
    try:
        stdout, stderr = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        timed_out = True
        _kill_group(proc)
        stdout, stderr = proc.communicate()

    stdout, trunc_out = _tail(stdout or "", MAX_CHARS)
    stderr, trunc_err = _tail(stderr or "", MAX_CHARS)
    exit_code = proc.returncode if proc.returncode is not None else -1
    return (
        f"exit_code: {exit_code}\n"
        f"timed_out: {str(timed_out).lower()}\n"
        f"truncated: {str(trunc_out or trunc_err).lower()}\n"
        f"\nstdout:\n{stdout}"
        f"\nstderr:\n{stderr}"
    )


def _kill_group(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    try:
        proc.kill()
    except OSError:
        pass


def _tail(text, limit):
    if len(text) <= limit:
        return text, False
    return text[-limit:], True
