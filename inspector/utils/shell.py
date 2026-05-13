import subprocess

def run(cmd):
    p = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        shell=True
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.strip())
    return p.stdout.strip()