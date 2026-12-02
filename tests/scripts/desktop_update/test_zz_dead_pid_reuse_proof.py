"""TEMPORARY wine2e proof (never merged): does the next process get a reaped pid, and does the
pinned _dead_pid stop it? Writes counts to <repo>/dead-pid-proof.txt for the workflow to print."""
from __future__ import annotations

from pathlib import Path
import subprocess
import sys

import pytest

from tests.scripts.desktop_update.windows_handoff_support import ROOT, _dead_pid


def _reaped_pid() -> int:   # origin/main's helper
    proc = subprocess.Popen([sys.executable, '-c', 'pass'])
    proc.wait()
    return proc.pid


def _reuse_hits(make_dead, rounds: int, spawns: int) -> int:
    hits = 0
    for _ in range(rounds):
        dead = make_dead()
        kids = [subprocess.Popen(['cmd', '/c', 'exit']) for _ in range(spawns)]
        hits += any(k.pid == dead for k in kids)
        for k in kids:
            k.wait()
    return hits


@pytest.mark.platforms('windows')
def test_reaped_pid_reuse_vs_pinned() -> None:
    rounds, spawns = 150, 8
    reaped = _reuse_hits(_reaped_pid, rounds, spawns)
    pinned = _reuse_hits(_dead_pid, rounds, spawns)
    Path(ROOT / 'dead-pid-proof.txt').write_text(
        f'rounds={rounds} spawns/round={spawns} reaped_reused={reaped} pinned_reused={pinned}\n', encoding='utf-8')
    assert pinned == 0
