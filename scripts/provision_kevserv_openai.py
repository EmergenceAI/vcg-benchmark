"""Provision the authorized OpenAI credential over SSH stdin without logging it."""
import os
import shlex
import subprocess

key = os.environ.get("OPENAI_API_KEY", "").strip()
if not key:
    raise RuntimeError("OPENAI_API_KEY is missing from the local environment")
remote = """
import os, pathlib, sys
os.umask(0o077)
key = sys.stdin.read().strip()
if not key:
    raise RuntimeError('empty credential input')
directory = pathlib.Path('/home/nair.203/.config/vcg-benchmark')
directory.mkdir(parents=True, exist_ok=True, mode=0o700)
path = directory / 'openai-key-20260910'
try:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    if path.read_text() != key:
        raise RuntimeError('existing credential differs; not overwritten')
else:
    with os.fdopen(fd, 'w') as stream:
        stream.write(key)
os.chmod(path, 0o600)
assert path.read_text() == key
print('credential provisioned and verified; mode=0600; source=OPENAI_API_KEY')
"""
proc = subprocess.run(["ssh", "kevserv", "python3 -c " + shlex.quote(remote)],
                      input=key, text=True, capture_output=True, timeout=60)
del key
if proc.returncode:
    raise RuntimeError("credential provisioning failed: " + proc.stderr)
print(proc.stdout.strip())
