#!/usr/bin/env python3
"""mac-guard: keep a macOS machine responsive during heavy video work (Remotion renders, ffmpeg, demucs, whisper).

  mac_guard.py status                    pressure, swap, free memory, free disk, biggest processes, safe render concurrency
  mac_guard.py preflight [--disk-gb 10]  exit 0 = safe to start heavy work, 1 = not safe (reason printed); prints KONKURENSI=<n>
  mac_guard.py run [opts] -- CMD ...     run CMD under a watchdog (see below); exit code = CMD's, 75 = stopped by the guard
  mac_guard.py fix-browser [DIR ...]     finish Remotion's Chrome extraction (see below); default DIR = current folder
  mac_guard.py env                       print `export` lines for the Mac toolchain (eval "$(tools/mac-guard/mac_guard.py env)")

Mac toolchain (applied by `run`, printed by `env`): the repo's shell scripts were written for Linux. On macOS they need
GNU coreutils + findutils first in PATH (date -d, stat -c, df --output, timeout, nproc, find -printf; BSD find fails
SILENTLY there and render.sh would render a stale bundle), the `setsid` shim in tools/mac-guard/bin, and bash >= 4.4
(/bin/bash 3.2 aborts on empty arrays under set -u): a CMD ending in .sh is started with Homebrew bash.
MG_PY / PYTHON default to ~/.venvs/skill-development/bin/python when it exists.
Install once: brew install coreutils findutils flock bash.

Remotion browser on macOS: Remotion downloads Chrome Headless Shell per project into node_modules/.remotion, but its
unzip stops after the first files on this Mac (seen with Node 26), then every still/render fails with "No browser found".
`fix-browser` re-extracts the downloaded zip with macOS `ditto`; `run` does this before starting (current folder and
folder arguments) and again after a failed CMD, then tells you to rerun.

Watchdog (`run`), checked every --interval s:
  - caffeinate keeps the Mac awake while CMD runs (lid open; closing the lid still sleeps it).
  - KONKURENSI is set to the safe value (free memory / --gb-per-tab) unless the caller already set it.
  - Pause: kernel pressure level 4 (critical), or free disk below --min-disk-gb (swap files need disk)
    -> the whole process tree of CMD (Remotion's detached Chrome included) gets SIGSTOP; memory stops growing.
  - Resume: pressure back to <= 2 and disk OK for --resume-after s -> SIGCONT.
  - Paused longer than --max-pause s -> tree gets TERM then KILL, exit 75: rerun with a lower KONKURENSI or close apps.
  - Swap above --warn-swap-gb only logs a warning: macOS rarely shrinks swap, so pausing on swap alone would never resume.
Log: ~/Library/Logs/mac-guard.log (also printed with prefix [mac-guard]). macOS notification on pause/stop.
Only Python stdlib + macOS tools (sysctl, vm_stat, ps, caffeinate, osascript); no venv needed.
"""
import argparse, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

LOG = Path.home() / "Library/Logs/mac-guard.log"
LEVEL = {1: "normal", 2: "warning", 4: "critical"}


def sh(*a):
    try:
        return subprocess.run(a, capture_output=True, text=True, timeout=10).stdout
    except Exception:
        return ""


def log(msg, notify=False):
    line = f"[mac-guard] {time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    try:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        with LOG.open("a") as f:
            f.write(time.strftime("%F ") + line + "\n")
    except OSError:
        pass
    if notify:
        sh("osascript", "-e", f'display notification "{msg[:180]}" with title "mac-guard"')


def mem():
    """Current memory state. free_gb = free + inactive + speculative + purgeable pages (what macOS can hand out)."""
    total = int(sh("sysctl", "-n", "hw.memsize") or 0)
    try:
        level = int(sh("sysctl", "-n", "kern.memorystatus_vm_pressure_level").strip() or 1)
    except ValueError:
        level = 1
    sw = sh("sysctl", "-n", "vm.swapusage").split()
    swap = {}
    for k in ("total", "used"):
        try:
            v = sw[sw.index(k) + 2]
            swap[k] = float(v[:-1]) / (1024 if v.endswith("M") else 1) if v[-1] in "MG" else float(v) / 2**30
        except (ValueError, IndexError):
            swap[k] = 0.0
    page, pages = 16384, {}
    for ln in sh("vm_stat").splitlines():
        if "page size of" in ln:
            page = int(ln.split("page size of")[1].split()[0])
        elif ":" in ln:
            k, v = ln.split(":", 1)
            try:
                pages[k.strip()] = int(v.strip().rstrip("."))
            except ValueError:
                pass
    freep = sum(pages.get(k, 0) for k in ("Pages free", "Pages inactive", "Pages speculative", "Pages purgeable"))
    disk = shutil.disk_usage(Path.home()).free / 2**30
    return {"level": level, "level_name": LEVEL.get(level, str(level)), "ram_gb": total / 2**30,
            "free_gb": freep * page / 2**30, "swap_used_gb": swap["used"], "swap_total_gb": swap["total"],
            "disk_free_gb": disk, "cpu": os.cpu_count() or 4}


def profile_k():
    p = Path(os.environ.get("RENDER_PROFILE", Path.home() / "work/render-profile.json"))
    try:
        d = json.loads(p.read_text())
        if d.get("host") in (os.uname().nodename, sh("hostname").strip()):
            return int(d.get("konkurensi"))
    except Exception:
        pass
    return None


def safe_k(m, gb_per_tab, reserve_gb):
    """Render concurrency that fits in free memory. Capped by the bench profile (fastest measured) or cpu/2."""
    cap = profile_k() or max(1, m["cpu"] // 2)
    if m["level"] >= 4:
        return 1
    k = int(max(0.0, m["free_gb"] - reserve_gb) // gb_per_tab)
    if m["level"] >= 2:
        k = min(k, 2)
    # Floor 2: on the M2 bench, 2 tabs matched the fastest setting, and reclaimable memory under-reads compressed RAM.
    return max(min(2, cap), min(cap, k))


def top_procs(n=6):
    agg = {}
    for ln in sh("ps", "-axo", "rss=,comm=").splitlines():
        p = ln.strip().split(None, 1)
        if len(p) == 2 and p[0].isdigit():
            name = os.path.basename(p[1])
            agg[name] = agg.get(name, 0) + int(p[0]) / 1024 / 1024
    return sorted(agg.items(), key=lambda x: -x[1])[:n]


def tree(root):
    kids = {}
    for ln in sh("ps", "-axo", "pid=,ppid=").splitlines():
        p = ln.split()
        if len(p) == 2:
            kids.setdefault(int(p[1]), []).append(int(p[0]))
    out, todo = [], [root]
    while todo:
        pid = todo.pop()
        out.append(pid)
        todo.extend(kids.get(pid, []))
    return out


def signal_tree(root, sig):
    pids = tree(root)
    # STOP children first (a parent cannot respawn them meanwhile), CONT parents first.
    for pid in (reversed(pids) if sig == signal.SIGSTOP else pids):
        try:
            os.kill(pid, sig)
        except ProcessLookupError:
            pass
    return len(pids)


def show(m, a):
    print(f"pressure  : {m['level']} ({m['level_name']})")
    print(f"RAM       : {m['ram_gb']:.0f} GB, free/reclaimable {m['free_gb']:.1f} GB")
    print(f"swap      : {m['swap_used_gb']:.1f} / {m['swap_total_gb']:.1f} GB used")
    print(f"disk free : {m['disk_free_gb']:.0f} GB")
    print("biggest   : " + ", ".join(f"{n} {g:.1f}G" for n, g in top_procs()))
    print(f"KONKURENSI={safe_k(m, a.gb_per_tab, a.reserve_gb)}")


def preflight(m, a):
    why = []
    if m["level"] >= 4:
        why.append("memory pressure critical: close apps (browsers, other AI apps) first")
    if m["disk_free_gb"] < a.disk_gb:
        why.append(f"free disk {m['disk_free_gb']:.0f} GB < {a.disk_gb:.0f} GB: clean caches or move old files to Internxt")
    if m["free_gb"] < a.reserve_gb + a.gb_per_tab:
        why.append(f"only {m['free_gb']:.1f} GB reclaimable memory: render would start in swap; close apps")
    if m["swap_used_gb"] > a.warn_swap_gb:
        print(f"WARN swap {m['swap_used_gb']:.1f} GB used: a reboot before a long final render keeps it fast")
    for w in why:
        print("NOT SAFE " + w)
    print(f"KONKURENSI={safe_k(m, a.gb_per_tab, a.reserve_gb)}")
    return 1 if why else 0


HERE = Path(__file__).resolve().parent
BREW = Path("/opt/homebrew")


def mac_env(env):
    """Environment that makes the repo's Linux-written scripts behave on macOS (see module doc)."""
    env = dict(env)
    pre = [str(HERE / "bin")] + [str(BREW / f"opt/{f}/libexec/gnubin") for f in ("coreutils", "findutils")] + [str(BREW / "bin")]
    have = env.get("PATH", "").split(":")
    env["PATH"] = ":".join([d for d in pre if Path(d).is_dir() and d not in have] + have)
    venv = Path.home() / ".venvs/skill-development/bin/python"
    if venv.exists():
        env.setdefault("MG_PY", str(venv))
        env.setdefault("PYTHON", str(venv))
    return env


def missing_tools():
    need = {"coreutils": BREW / "opt/coreutils/libexec/gnubin/timeout", "findutils": BREW / "opt/findutils/libexec/gnubin/find",
            "flock": BREW / "bin/flock", "bash": BREW / "bin/bash"}
    return [k for k, v in need.items() if not v.exists()]


def fix_browser(roots):
    """Re-extract Remotion's Chrome Headless Shell zips whose executable is missing. Returns the fixed folders."""
    fixed, seen = [], set()
    pats = ["node_modules/.remotion/chrome-headless-shell/*.zip", "*/node_modules/.remotion/chrome-headless-shell/*.zip",
            "*/*/node_modules/.remotion/chrome-headless-shell/*.zip"]
    for r in roots:
        r = Path(r)
        if not r.is_dir():
            continue
        for pat in pats:
            for z in r.glob(pat):
                z = z.resolve()
                if z in seen:
                    continue
                seen.add(z)
                plat = z.stem.replace("chrome-headless-shell-", "")
                exe = z.parent / plat / z.stem / "chrome-headless-shell"
                if exe.exists():
                    continue
                if subprocess.run(["ditto", "-x", "-k", str(z), str(z.parent / plat)]).returncode == 0 and exe.exists():
                    fixed.append(str(z.parent))
                    log(f"Remotion browser extracted: {z.parent}")
    return fixed


def run(a):
    cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if not cmd:
        sys.exit("run needs a command after --")
    if cmd[0].endswith(".sh") and (BREW / "bin/bash").exists():
        cmd = [str(BREW / "bin/bash")] + cmd
    if missing_tools():
        log("WARN missing for repo shell scripts: brew install " + " ".join(missing_tools()))
    roots = [os.getcwd()] + [c for c in cmd[1:] if os.path.isdir(c)]
    fix_browser(roots)
    m = mem()
    env = mac_env(os.environ)
    if "KONKURENSI" not in env:
        env["KONKURENSI"] = str(safe_k(m, a.gb_per_tab, a.reserve_gb))
    log(f"start pressure={m['level_name']} free={m['free_gb']:.1f}G swap={m['swap_used_gb']:.1f}G "
        f"disk={m['disk_free_gb']:.0f}G KONKURENSI={env['KONKURENSI']}: {' '.join(cmd)[:160]}")
    child = subprocess.Popen(cmd, env=env, start_new_session=True)
    awake = subprocess.Popen(["caffeinate", "-i", "-w", str(child.pid)])
    paused_at, ok_since, stopped, warned = None, None, False, False

    def forward(sig, _f):
        signal_tree(child.pid, signal.SIGCONT)
        signal_tree(child.pid, sig)
    signal.signal(signal.SIGINT, forward)
    signal.signal(signal.SIGTERM, forward)

    while child.poll() is None:
        time.sleep(a.interval)
        if child.poll() is not None:
            break
        m = mem()
        bad = m["level"] >= a.pause_level or m["disk_free_gb"] < a.min_disk_gb
        if m["swap_used_gb"] > a.warn_swap_gb and not warned:
            log(f"swap {m['swap_used_gb']:.1f} GB > {a.warn_swap_gb:.0f} GB: Mac is slowing; lower KONKURENSI next run")
            warned = True
        if bad and paused_at is None:
            n = signal_tree(child.pid, signal.SIGSTOP)
            paused_at, ok_since = time.time(), None
            log(f"PAUSED {n} processes: pressure={m['level_name']} free={m['free_gb']:.1f}G "
                f"disk={m['disk_free_gb']:.0f}G. Close apps to let it continue.", notify=True)
        elif paused_at is not None:
            if not bad:
                ok_since = ok_since or time.time()
                if time.time() - ok_since >= a.resume_after:
                    signal_tree(child.pid, signal.SIGCONT)
                    log(f"RESUMED after {time.time() - paused_at:.0f}s (pressure={m['level_name']})")
                    paused_at, ok_since = None, None
            else:
                ok_since = None
            if paused_at is not None and time.time() - paused_at > a.max_pause:
                log(f"STOPPED: still under pressure after {a.max_pause:.0f}s paused. "
                    f"Rerun with KONKURENSI lower than {env['KONKURENSI']} or close apps.", notify=True)
                signal_tree(child.pid, signal.SIGCONT)
                signal_tree(child.pid, signal.SIGTERM)
                try:
                    child.wait(30)
                except subprocess.TimeoutExpired:
                    signal_tree(child.pid, signal.SIGKILL)
                stopped = True
                break
    rc = child.wait()
    awake.terminate()
    if rc and not stopped and fix_browser(roots):
        log("Remotion's browser was incomplete and is fixed now: rerun the same command")
    m = mem()
    log(f"end rc={75 if stopped else rc} pressure={m['level_name']} swap={m['swap_used_gb']:.1f}G")
    sys.exit(75 if stopped else rc)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["status", "preflight", "run", "env", "fix-browser"])
    ap.add_argument("dirs", nargs="*", help="fix-browser: folders to scan (default: current folder)")
    ap.add_argument("--disk-gb", type=float, default=10, help="preflight: minimum free disk (default 10)")
    ap.add_argument("--min-disk-gb", type=float, default=5, help="run: pause below this free disk (default 5)")
    ap.add_argument("--gb-per-tab", type=float, default=float(os.environ.get("MG_GB_PER_TAB", 0.7)),
                    help="memory per Remotion render tab, GB (default 0.7 or $MG_GB_PER_TAB)")
    ap.add_argument("--reserve-gb", type=float, default=3, help="memory kept for macOS + open apps (default 3)")
    ap.add_argument("--warn-swap-gb", type=float, default=6, help="log a warning above this swap use (default 6)")
    ap.add_argument("--pause-level", type=int, default=4, help="kernel pressure level that pauses (4 critical; 2 for tests)")
    ap.add_argument("--interval", type=float, default=3)
    ap.add_argument("--resume-after", type=float, default=15)
    ap.add_argument("--max-pause", type=float, default=300)
    argv, cmd = sys.argv[1:], []
    if "--" in argv:
        i = argv.index("--")
        argv, cmd = argv[:i], argv[i + 1:]
    a = ap.parse_args(argv)
    a.cmd = cmd
    if sys.platform != "darwin":
        print("mac-guard is for macOS; on Linux the render.sh guards apply")
        if a.mode == "run":
            cmd = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
            os.execvp(cmd[0], cmd)
        sys.exit(0)
    if a.mode == "fix-browser":
        print(f"fixed {len(fix_browser(a.cmd or a.dirs or [os.getcwd()]))} browser folder(s)")
    elif a.mode == "env":
        e = mac_env(os.environ)
        for k in ("PATH", "MG_PY", "PYTHON"):
            if k in e:
                print(f"export {k}='{e[k]}'")
    elif a.mode == "status":
        show(mem(), a)
        if missing_tools():
            print("missing   : brew install " + " ".join(missing_tools()))
    elif a.mode == "preflight":
        sys.exit(preflight(mem(), a))
    else:
        run(a)


if __name__ == "__main__":
    main()
