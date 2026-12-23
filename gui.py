"""Tkinter GUI for unlockd. Thin wrapper over runner/report/ledger — no new logic.

Run: python -m unlockd.gui
"""
from __future__ import annotations
import contextlib
import io
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from unlockd import report, runner
from unlockd.ledger import Ledger


class _QueueWriter(io.TextIOBase):
    """Redirect target for print() inside the worker thread -> GUI queue."""

    def __init__(self, q: queue.Queue):
        self.q = q

    def write(self, s: str) -> int:
        if s:
            self.q.put(s)
        return len(s)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("unlockd")
        self.geometry("860x600")
        self.led = Ledger()
        self.out_q: queue.Queue[str] = queue.Queue()
        self.busy = False
        self._build()
        self.after(100, self._drain_queue)

    # ---- layout ----------------------------------------------------
    def _build(self):
        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")

        ttk.Label(top, text="Serial:").grid(row=0, column=0, sticky="w")
        self.serial = tk.StringVar()
        ttk.Entry(top, textvariable=self.serial, width=30).grid(row=0, column=1, sticky="w", padx=(4, 16))

        self.keep_data = tk.BooleanVar(value=True)
        self.screen_dead = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="keep data (no wipe)", variable=self.keep_data,
                         command=self._sync_wipe).grid(row=0, column=2, sticky="w")
        ttk.Checkbutton(top, text="screen dead", variable=self.screen_dead).grid(
            row=0, column=3, sticky="w", padx=(10, 0))

        btns = ttk.Frame(self, padding=(10, 0))
        btns.pack(fill="x")
        self.btn_probe = ttk.Button(btns, text="Probe", command=self._on_probe)
        self.btn_probe.pack(side="left")
        self.btn_start = ttk.Button(btns, text="Start", command=self._on_start)
        self.btn_start.pack(side="left", padx=6)
        ttk.Separator(btns, orient="vertical").pack(side="left", fill="y", padx=6)
        ttk.Label(btns, text="Run #:").pack(side="left")
        self.run_id = tk.StringVar()
        ttk.Entry(btns, textvariable=self.run_id, width=8).pack(side="left", padx=4)
        ttk.Button(btns, text="Resume", command=self._on_resume).pack(side="left")
        ttk.Button(btns, text="Report", command=self._on_report).pack(side="left", padx=6)

        self.status = ttk.Label(self, text="idle", padding=(10, 4), foreground="#555")
        self.status.pack(fill="x")

        self.log = tk.Text(self, wrap="word", state="disabled", font=("Consolas", 10))
        self.log.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log.tag_config("warn", foreground="#b05a00")
        self.log.tag_config("err", foreground="#b00020")

    def _sync_wipe(self):
        pass  # keep_data / allow_wipe are mutually exclusive, enforced at call time

    # ---- helpers -----------------------------------------------------
    def _append(self, text: str):
        self.log.configure(state="normal")
        tag = "err" if "halt" in text.lower() or "corrupt" in text.lower() else (
            "warn" if "low confidence" in text.lower() else None)
        self.log.insert("end", text, tag or ())
        self.log.see("end")
        self.log.configure(state="disabled")

    def _drain_queue(self):
        try:
            while True:
                self._append(self.out_q.get_nowait())
        except queue.Empty:
            pass
        self.after(100, self._drain_queue)

    def _set_busy(self, busy: bool, status: str):
        self.busy = busy
        self.status.config(text=status)
        state = "disabled" if busy else "normal"
        self.btn_probe.config(state=state)
        self.btn_start.config(state=state)

    def _run_bg(self, fn, done_status: str):
        if self.busy:
            return
        self._set_busy(True, "running\u2026")

        def worker():
            try:
                with contextlib.redirect_stdout(_QueueWriter(self.out_q)):
                    fn()
            except Exception as e:  # surface instead of crashing the GUI
                self.out_q.put(f"\nerror: {e}\n")
            finally:
                self.out_q.put("\n")
                self.after(0, lambda: self._set_busy(False, done_status))

        threading.Thread(target=worker, daemon=True).start()

    # ---- actions -------------------------------------------------
    def _on_probe(self):
        serial = self.serial.get().strip()
        if not serial:
            messagebox.showwarning("unlockd", "enter a serial first")
            return
        self._append(f"\n> probe --serial {serial}\n")
        self._run_bg(lambda: print(runner.probe_only(self.led, serial)), "probe done")

    def _on_start(self):
        serial = self.serial.get().strip()
        if not serial:
            messagebox.showwarning("unlockd", "enter a serial first")
            return
        keep_data = self.keep_data.get()
        allow_wipe = not keep_data
        if allow_wipe and not messagebox.askyesno(
                "unlockd", "This run may wipe data if no safe path is found. Continue?"):
            return
        self._append(f"\n> start --serial {serial} "
                      f"{'--keep-data' if keep_data else '--allow-wipe'}"
                      f"{' --screen-dead' if self.screen_dead.get() else ''}\n")
        self._run_bg(
            lambda: runner.start(self.led, serial, keep_data, allow_wipe,
                                  self.screen_dead.get(), True),
            "start finished")

    def _on_resume(self):
        rid = self.run_id.get().strip()
        if not rid.isdigit():
            messagebox.showwarning("unlockd", "enter a numeric run id to resume")
            return
        self._append(f"\n> resume --run {rid}\n")
        self._run_bg(lambda: runner.resume(self.led, int(rid)), "resume finished")

    def _on_report(self):
        rid = self.run_id.get().strip()
        if not rid.isdigit():
            messagebox.showwarning("unlockd", "enter a numeric run id for the report")
            return
        self._append(f"\n> report --run {rid}\n")
        self._append(report.render(self.led, int(rid), False) + "\n")


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
