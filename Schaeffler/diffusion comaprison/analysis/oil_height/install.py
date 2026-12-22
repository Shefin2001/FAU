"""Installer for the oil-height plotter. Works the same on Windows, Linux and macOS.

Run it once per computer, with any Python you have:
    python install.py          (Windows; or: py install.py)
    python3 install.py         (Linux / openSUSE; on NHR@FAU first: module load python)

What it does:
 1. checks the Python running it is 3.9 or newer; if not, it looks for a newer
    Python on this computer and restarts itself with that one;
 2. makes a private environment ".venv" in this folder (the system Python is not touched);
 3. installs the libraries from requirements.txt into it;
 4. checks that they import, and prints the versions.

No internet? On a connected computer run:  pip download -r requirements.txt -d wheels
and copy the "wheels" folder next to this file. The installer then installs from there.

Options:
    --fresh    delete an existing .venv first and install again
"""
import os
import shutil
import subprocess
import sys

MIN = (3, 9)
HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, ".venv")
REQ = os.path.join(HERE, "requirements.txt")
WHEELS = os.path.join(HERE, "wheels")
IS_WIN = os.name == "nt"
VPY = os.path.join(VENV, "Scripts", "python.exe") if IS_WIN else os.path.join(VENV, "bin", "python")


def fail(msg):
    print("\nERROR: " + msg)
    sys.exit(1)


def run(cmd):
    print("  > " + " ".join('"%s"' % c if " " in c else c for c in cmd))
    rc = subprocess.call(cmd)
    if rc != 0:
        fail("the command above failed (exit code %d)." % rc)


def version_of(cmd):
    """(major, minor) of a Python command, or None if it does not run."""
    try:
        out = subprocess.check_output(cmd + ["-c", "import sys; print('%d %d' % sys.version_info[:2])"],
                                      stderr=subprocess.DEVNULL, timeout=30)
        major, minor = out.decode().split()
        return int(major), int(minor)
    except Exception:
        return None


def find_newer_python():
    """Look for a Python >= MIN on this computer; return its command list or None."""
    cands = []
    if IS_WIN and shutil.which("py"):
        cands += [["py", "-3.%d" % m] for m in range(14, MIN[1] - 1, -1)]
    for m in range(14, MIN[1] - 1, -1):
        exe = shutil.which("python3.%d" % m)
        if exe:
            cands.append([exe])
    for name in ("python3", "python"):
        exe = shutil.which(name)
        if exe:
            cands.append([exe])
    for cmd in cands:
        v = version_of(cmd)
        if v and v >= MIN:
            return cmd, v
    return None, None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)  # keep our messages in order with pip's output
    fresh = "--fresh" in sys.argv[1:]
    here_v = sys.version_info[:2]
    print("Python running this installer: %s (%d.%d)" % (sys.executable, here_v[0], here_v[1]))

    # 1. right Python version (restart with a newer one if needed)
    if here_v < MIN:
        if os.environ.get("OIL_INSTALL_RESTARTED"):
            fail("still no Python %d.%d or newer." % MIN)
        print("This Python is older than %d.%d - looking for a newer one ..." % MIN)
        cmd, v = find_newer_python()
        if not cmd:
            fail("no Python %d.%d or newer found on this computer.\n"
                 "  Windows:   install it from https://www.python.org/downloads/\n"
                 "  openSUSE:  sudo zypper install python311\n"
                 "  NHR@FAU:   module load python" % MIN)
        print("Found Python %d.%d: %s - restarting the installer with it." % (v[0], v[1], " ".join(cmd)))
        env = dict(os.environ, OIL_INSTALL_RESTARTED="1")
        sys.exit(subprocess.call(cmd + [os.path.abspath(__file__)] + sys.argv[1:], env=env))

    # 2. private environment
    if fresh and os.path.isdir(VENV):
        print("Removing the old .venv ...")
        shutil.rmtree(VENV)
    if not os.path.exists(VPY):
        print("Creating private environment: " + VENV)
        try:
            import venv
            venv.EnvBuilder(with_pip=True, clear=True).create(VENV)
        except Exception as e:
            fail("could not create the environment (%s).\n"
                 "  Debian/Ubuntu: sudo apt install python3-venv\n"
                 "  openSUSE:      sudo zypper install python3-pip" % e)
    else:
        print("Using existing environment: " + VENV + "   (use --fresh to rebuild it)")

    # 3. libraries
    if os.path.isdir(WHEELS):
        print("Installing from the local 'wheels' folder (offline) ...")
        run([VPY, "-m", "pip", "install", "--no-index", "--find-links", WHEELS, "-r", REQ])
    else:
        print("Installing the libraries (needs internet) ...")
        run([VPY, "-m", "pip", "install", "--upgrade", "pip"])
        run([VPY, "-m", "pip", "install", "-r", REQ])

    # 4. check
    run([VPY, "-c", "import numpy, h5py, plotly, matplotlib; "
                    "print('OK  numpy', numpy.__version__, '| h5py', h5py.__version__, "
                    "'| plotly', plotly.__version__, '| matplotlib', matplotlib.__version__)"])

    plots = os.path.join(HERE, "oil_plots.py")
    print("\nInstalled. Run the plotter with any Python, for example:")
    print('  python "%s" "path/to/case-1.000000.dat.h5"' % plots)
    print('  python "%s" "path/to/results_folder"' % plots)
    print("(oil_plots.py switches to the .venv by itself.)")


if __name__ == "__main__":
    main()
