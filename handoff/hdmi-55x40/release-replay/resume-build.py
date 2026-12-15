#!/usr/bin/env python3
"""Resume the real BSP entry point with disk guard and durable status."""
import fcntl, json, os, pathlib, shutil, signal, subprocess, time

repo = pathlib.Path(__file__).resolve().parents[3]
work = pathlib.Path('/workspace/hdmi-release-build')
tools = pathlib.Path('/workspace/hdmi-host-tools/root')
work.mkdir(exist_ok=True)
lock = (work / 'supervisor.lock').open('w')
fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
# The original invocation predates this lock; do not compete with it.
for proc in pathlib.Path('/proc').iterdir():
    if not proc.name.isdigit() or int(proc.name) == os.getpid():
        continue
    try:
        args = (proc / 'cmdline').read_bytes().split(b'\0')
        if any(a.endswith(b'/build.sh') for a in args) and str(work).encode() in args:
            raise SystemExit('Existing BSP build active at PID ' + proc.name)
    except (FileNotFoundError, PermissionError, ProcessLookupError):
        pass
env = os.environ.copy()
env['PATH'] = str(tools / 'usr/bin') + ':' + env['PATH']
env['LD_LIBRARY_PATH'] = str(tools / 'usr/lib/x86_64-linux-gnu')
env['JOBS'] = '2'
status = work / 'supervisor-status.json'
def record(state, **extra):
    data = dict(state=state, updatedUtc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                repository=str(repo), buildRoot=str(work), freeBytes=shutil.disk_usage(work).free,
                manufacturingHold=True, **extra)
    tmp = status.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2) + '\n'); tmp.replace(status)
log = (work / 'supervised-build.log').open('ab')
p = subprocess.Popen(['sh', str(repo / 'software/am3354-cm4/build.sh'), str(work)],
                     cwd=repo, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
while p.poll() is None:
    if shutil.disk_usage(work).free < 3 * 1024**3:
        os.killpg(p.pid, signal.SIGTERM)
        try: p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL); p.wait()
        record('disk_guard_stopped', exitCode=p.returncode)
        raise SystemExit(75)
    record('running', pid=p.pid)
    time.sleep(15)
record('completed' if p.returncode == 0 else 'failed', exitCode=p.returncode)
raise SystemExit(p.returncode)
