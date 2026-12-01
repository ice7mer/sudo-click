#!/usr/bin/env python3
"""Linux App Manager: list installed apps (apt/flatpak/snap/pacman),
uninstall with one click, and run common commands in a real terminal window."""
import shlex
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk

# (button label, command, tool that must exist) -- edit freely
QUICK = [
    ("apt update", "sudo apt update", "apt"),
    ("apt upgrade", "sudo apt update && sudo apt upgrade -y", "apt"),
    ("apt autoremove", "sudo apt autoremove -y", "apt"),
    ("apt clean", "sudo apt clean", "apt"),
    ("flatpak update", "flatpak update -y", "flatpak"),
    ("snap refresh", "sudo snap refresh", "snap"),
    ("pacman -Syu", "sudo pacman -Syu", "pacman"),
]

# (terminal, flag before the command) -- first one installed wins
TERMINALS = [
    ("x-terminal-emulator", "-e"), ("gnome-terminal", "--"), ("konsole", "-e"),
    ("xfce4-terminal", "-x"), ("kitty", ""), ("alacritty", "-e"), ("xterm", "-e"),
]
SNAP_BASES = {"core", "core18", "core20", "core22", "core24", "bare", "snapd"}


def sh(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.splitlines()
    except (OSError, subprocess.TimeoutExpired):
        return []


def run_in_terminal(cmd):
    """Open a terminal, run cmd, keep the window open so sudo can ask for a password."""
    script = f'{cmd}; echo; read -rp "Finished. Press Enter to close..."'
    for term, flag in TERMINALS:
        if shutil.which(term):
            subprocess.Popen([term] + ([flag] if flag else []) + ["bash", "-c", script])
            return
    messagebox.showerror("No terminal", "No terminal emulator found (gnome-terminal, konsole, xterm...).")


def list_apps():
    """Return [(name, source, uninstall_command)]."""
    q, apps = shlex.quote, []
    if shutil.which("apt-mark"):  # manually installed only; the full list is thousands of libs
        apps += [(n, "apt", f"sudo apt remove {q(n)}") for n in sh(["apt-mark", "showmanual"])]
    if shutil.which("flatpak"):
        for line in sh(["flatpak", "list", "--app", "--columns=name,application"]):
            name, _, appid = line.partition("\t")
            if appid:
                apps.append((name, "flatpak", f"flatpak uninstall {q(appid)}"))
    if shutil.which("snap"):
        for line in sh(["snap", "list"])[1:]:
            name = line.split()[0] if line.split() else ""
            if name and name not in SNAP_BASES:
                apps.append((name, "snap", f"sudo snap remove {q(name)}"))
    if shutil.which("pacman"):
        apps += [(n, "pacman", f"sudo pacman -Rns {q(n)}") for n in sh(["pacman", "-Qeq"])]
    return sorted(apps, key=lambda a: a[0].lower())


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Linux App Manager")
        self.geometry("760x560")
        self.apps = []

        top = ttk.Frame(self)
        top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text="Search:").pack(side="left")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.fill())
        ttk.Entry(top, textvariable=self.search).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(top, text="Refresh", command=self.reload).pack(side="left")

        self.tree = ttk.Treeview(self, columns=("name", "source", "act"), show="headings")
        for col, text, w in (("name", "Application", 380), ("source", "Installed via", 130), ("act", "", 150)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor="w")
        sb = ttk.Scrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y", pady=(0, 6))
        self.tree.pack(fill="both", expand=True, padx=(8, 0), pady=(0, 6))
        self.tree.bind("<ButtonRelease-1>", self.on_click)

        quick = ttk.LabelFrame(self, text="Quick commands")
        quick.pack(side="bottom", fill="x", padx=8, pady=6)
        row = ttk.Frame(quick)
        row.pack(fill="x", padx=4, pady=4)
        for label, cmd, tool in QUICK:
            if shutil.which(tool):
                ttk.Button(row, text=label, command=lambda c=cmd: run_in_terminal(c)).pack(side="left", padx=2)
        custom = ttk.Frame(quick)
        custom.pack(fill="x", padx=4, pady=(0, 4))
        self.cmd = tk.StringVar()
        entry = ttk.Entry(custom, textvariable=self.cmd)
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        entry.bind("<Return>", lambda _: self.run_custom())
        ttk.Button(custom, text="Run in terminal", command=self.run_custom).pack(side="left")

        self.reload()

    def reload(self):
        self.apps = list_apps()
        self.fill()

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        term = self.search.get().lower()
        for i, (name, src, _) in enumerate(self.apps):
            if term in name.lower():
                self.tree.insert("", "end", iid=str(i), values=(name, src, "Uninstall"))

    def on_click(self, event):
        row = self.tree.identify_row(event.y)
        if row and self.tree.identify_column(event.x) == "#3":
            name, _, cmd = self.apps[int(row)]
            if messagebox.askyesno("Uninstall", f"Uninstall {name}?\n\n{cmd}"):
                run_in_terminal(cmd)

    def run_custom(self):
        cmd = self.cmd.get().strip()
        if cmd:
            run_in_terminal(cmd)


if __name__ == "__main__":
    App().mainloop()
