"""Lecture des processus dans /proc, partagée par cpu.py et mem.py (popups eww).

Pas de dépendance (pas de psutil) : tout vient de /proc/<pid>/{stat,statm,cmdline}.
"""
import os

PAGE_SIZE = os.sysconf("SC_PAGE_SIZE")
# interpréteurs : on affiche plutôt le script lancé (« python3 cpu.py » → « cpu.py »)
INTERPRETERS = {"python", "python3", "bash", "sh", "dash", "zsh", "node", "perl", "ruby", "lua"}
SHELLS = {"bash", "sh", "dash", "zsh"}
# « sh -c "cd … && make" » : un builtin en tête n'est pas un nom utile → on garde le shell
SHELL_BUILTINS = {"cd", "source", ".", "exec", "eval", "export", "set", "builtin", "command", "{", "("}


def is_interpreter(name):
    return name.rstrip("0123456789.") in INTERPRETERS


def pids():
    return [int(d) for d in os.listdir("/proc") if d.isdigit()]


def cpu_ticks(pid):
    """Temps CPU consommé (user + system) en ticks, ou None si le processus a disparu."""
    try:
        with open(f"/proc/{pid}/stat") as f:
            data = f.read()
    except OSError:
        return None
    # le nom (champ 2) est entre parenthèses et peut contenir des espaces
    fields = data[data.rindex(")") + 2:].split()
    return int(fields[11]) + int(fields[12])  # utime, stime


def rss_bytes(pid):
    try:
        with open(f"/proc/{pid}/statm") as f:
            return int(f.read().split()[1]) * PAGE_SIZE
    except (OSError, IndexError, ValueError):
        return 0


def describe(pid):
    """(nom court, ligne de commande complète) d'un processus.

    Le nom vient de comm (nom donné par le noyau) : certaines applis (Electron,
    Chrome, Firefox…) réécrivent leur argv, qui ne donne alors plus rien de lisible.
    comm est tronqué à 15 caractères : on prend le nom complet dans argv[0] quand il
    le prolonge, et le script lancé pour les interpréteurs (« python3 cpu.py » → « cpu.py »).
    """
    try:
        with open(f"/proc/{pid}/comm") as f:
            comm = f.read().strip()
    except OSError:
        comm = "?"
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            argv = [a.decode(errors="replace") for a in f.read().split(b"\0") if a]
    except OSError:
        argv = []
    if not argv:  # thread noyau ou processus zombie
        return comm, f"[{comm}]"

    name = comm
    exe = os.path.basename(argv[0].split(" ", 1)[0])
    if len(comm) == 15 and exe.startswith(comm):
        name = exe
    cmd = " ".join(argv)
    if is_interpreter(name):
        if len(argv) > 2 and argv[1] == "-c":
            # sh -c "ninja …" → ninja ; python -c "…" → on garde « python3 »
            words = argv[2].split()
            if name.rstrip("0123456789.") in SHELLS and words and words[0] not in SHELL_BUILTINS:
                return os.path.basename(words[0]), cmd
            return name, cmd
        script = next((a for a in argv[1:] if not a.startswith("-")), None)
        return (os.path.basename(script) if script else name), cmd
    # sous-processus renommé (« Web Content » de Firefox…) : préfixe avec l'appli,
    # sauf interpréteurs et binaires au nom sans lettre (versions : « 2.1.334 »)
    try:
        app = os.path.basename(os.readlink(f"/proc/{pid}/exe")).removesuffix("-bin")
    except OSError:
        app = ""
    if (app and any(ch.isalpha() for ch in app) and not is_interpreter(app)
            and not name.lower().startswith(app.lower()[:15])):
        name = f"{app} · {name}"
    return name, cmd


def human(nbytes):
    """Taille lisible : 512M, 1.4G…"""
    for unit, size in (("G", 1 << 30), ("M", 1 << 20), ("K", 1 << 10)):
        if nbytes >= size:
            value = nbytes / size
            return f"{value:.1f}{unit}" if value < 10 else f"{value:.0f}{unit}"
    return f"{nbytes}B"
