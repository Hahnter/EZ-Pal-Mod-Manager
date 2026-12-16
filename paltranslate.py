"""Translate the app from inside it.

The Translate window lists every line of the app in English next to a box
for the translation. Translators pick their language by name, type, and
press Enter; each line is saved to %LOCALAPPDATA%\\PalModManager\\lang as
they go. Nobody has to open, copy, rename or edit a file by hand.
"""

import tkinter as tk
from tkinter import messagebox

import pallang
from pallang import tr
from palui import (BG, SURFACE, RAISED, LINE, TEXT, DIM, FAINT, ACCENT, GOOD,
                   WARN, ON_ACCENT, Window, button, checkbox, open_in_explorer)

DONE, TODO = "✓ ", "•  "


def _one_line(text, width=64):
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 1] + "…"


class TranslateWindow(Window):
    """First a language list, then the line-by-line editor."""

    def __init__(self, app, code=None):
        super().__init__(app, tr("Translate the app"),
                         tr("Type the translation for each line. Your work is "
                            "saved as you go, and lines you skip stay in English."),
                         size="980x660", scroll=False)
        self.minsize(820, 520)
        self.code = None
        self.boxes = {}
        self.close_btn = button(self.foot, tr("Close"), self.destroy, "ghost",
                                app.f_small, (14, 7))
        self.close_btn.pack(side="right")
        if code and pallang.valid_code(code):
            native = {c.lower(): n for c, n, _ in pallang.COMMON}
            self._open(code, pallang.available().get(code)
                       or native.get(code.lower(), code))
        else:
            self._choose()

    # --------------------------------------------------------- choose
    def _choose(self):
        for w in self.body.winfo_children():
            w.destroy()
        body = tk.Frame(self.body, bg=SURFACE)
        body.pack(fill="both", expand=True, padx=22, pady=16)
        tk.Label(body, text=tr("Which language are you translating into?"),
                 bg=SURFACE, fg=TEXT, font=self.app.f_head).pack(anchor="w")

        existing = pallang.available()
        self.choices = []
        for code, name in existing.items():
            if code != pallang.ENGLISH:
                self.choices.append((code, name, tr("continue")))
        known = {c.lower() for c, _, _ in self.choices}
        for code, native, english in pallang.COMMON:
            if code.lower() not in known:
                self.choices.append((code, native, english))

        lb = tk.Listbox(body, bg=RAISED, fg=TEXT, selectbackground=ACCENT,
                        selectforeground=ON_ACCENT, relief="flat",
                        highlightthickness=0, activestyle="none",
                        font=self.app.f_body, exportselection=False, height=12)
        for code, name, note in self.choices:
            lb.insert("end", f"  {name}   ·   {note}")
        lb.pack(fill="both", expand=True, pady=(10, 8))
        lb.bind("<Double-Button-1>", lambda _e: self._start_picked())
        lb.bind("<Return>", lambda _e: self._start_picked())
        self.choice_list = lb

        other = tk.Frame(body, bg=SURFACE)
        other.pack(fill="x", pady=(4, 0))
        tk.Label(other, text=tr("Not in the list? Name:"), bg=SURFACE, fg=DIM,
                 font=self.app.f_small).pack(side="left")
        self.other_name = tk.StringVar()
        self.other_code = tk.StringVar()
        for var, width in ((self.other_name, 22), (None, 0), (self.other_code, 8)):
            if var is None:
                tk.Label(other, text=tr("Code:"), bg=SURFACE, fg=DIM,
                         font=self.app.f_small).pack(side="left", padx=(12, 0))
                continue
            tk.Entry(other, textvariable=var, width=width, bg=RAISED, fg=TEXT,
                     insertbackground=TEXT, relief="flat",
                     font=self.app.f_body).pack(side="left", padx=6, ipady=3)
        tk.Label(other, text=tr("(2 letters, like fi or el)"), bg=SURFACE,
                 fg=FAINT, font=self.app.f_small).pack(side="left")

        self.start_btn = button(self.foot, tr("Start translating"), self._start,
                                "primary", self.app.f_name, (16, 7))
        self.start_btn.pack(side="right", padx=(0, 8))

    def _start_picked(self):
        sel = self.choice_list.curselection()
        if sel:
            code, name, _ = self.choices[sel[0]]
            self._open(code, name)

    def _start(self):
        if self.choice_list.curselection():
            self._start_picked()
            return
        name, code = self.other_name.get().strip(), self.other_code.get().strip()
        if not name and not code:
            self.status.config(text=tr("Pick a language from the list first."), fg=WARN)
            return
        if not pallang.valid_code(code):
            self.status.config(text=tr("The code is the short name for the "
                                       "language: 2 or 3 letters, like fi."), fg=WARN)
            return
        self._open(code, name or code)

    # --------------------------------------------------------- editor
    def _open(self, code, name):
        if getattr(self, "start_btn", None):
            self.start_btn.destroy()
            self.start_btn = None
        tmpl = pallang.template()
        self.english = tmpl["strings"]
        self.notes = tmpl["notes"]
        self.keys = list(self.english)
        saved_name, who, self.done = pallang.load_translation(code)
        self.code, self.forms = code, pallang.forms(code)
        self.lang_name = tk.StringVar(value=saved_name or name)
        self.translator = tk.StringVar(value=who)
        self.only_todo = tk.BooleanVar(value=False)
        self.search = tk.StringVar()
        self.current = None
        self.status.config(text="")

        for w in self.body.winfo_children():
            w.destroy()
        top = tk.Frame(self.body, bg=SURFACE)
        top.pack(fill="x", padx=22, pady=(12, 6))
        tk.Label(top, text=tr("Language name:"), bg=SURFACE, fg=DIM,
                 font=self.app.f_small).pack(side="left")
        tk.Entry(top, textvariable=self.lang_name, width=18, bg=RAISED, fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=self.app.f_body).pack(side="left", padx=(6, 16), ipady=3)
        tk.Label(top, text=tr("Your name (for credit):"), bg=SURFACE, fg=DIM,
                 font=self.app.f_small).pack(side="left")
        tk.Entry(top, textvariable=self.translator, width=18, bg=RAISED, fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=self.app.f_body).pack(side="left", padx=6, ipady=3)
        self.progress = tk.Label(top, text="", bg=SURFACE, fg=GOOD,
                                 font=self.app.f_name)
        self.progress.pack(side="right")

        main = tk.Frame(self.body, bg=SURFACE)
        main.pack(fill="both", expand=True, padx=22, pady=(4, 12))
        left = tk.Frame(main, bg=SURFACE, width=380)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Frame(main, bg=LINE, width=1).pack(side="left", fill="y", padx=14)
        self.right = tk.Frame(main, bg=SURFACE)
        self.right.pack(side="left", fill="both", expand=True)

        bar = tk.Frame(left, bg=SURFACE)
        bar.pack(fill="x")
        tk.Entry(bar, textvariable=self.search, bg=RAISED, fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=self.app.f_body).pack(side="left", fill="x", expand=True, ipady=4)
        checkbox(bar, self.only_todo, SURFACE, self.app.f_small, tr("Only untranslated"),
                 self._refill).pack(side="left", padx=(8, 0))
        self.search.trace_add("write", lambda *_: self._refill())
        frame = tk.Frame(left, bg=RAISED)
        frame.pack(fill="both", expand=True, pady=(8, 0))
        self.lines = tk.Listbox(frame, bg=RAISED, fg=TEXT, selectbackground=ACCENT,
                                selectforeground=ON_ACCENT, relief="flat",
                                highlightthickness=0, activestyle="none",
                                font=self.app.f_small, exportselection=False)
        sb = tk.Scrollbar(frame, command=self.lines.yview)
        self.lines.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.lines.pack(side="left", fill="both", expand=True)
        self.lines.bind("<<ListboxSelect>>", lambda _e: self._select_from_list())

        self.close_btn.config(text=tr("Save and close"))
        button(self.foot, tr("Use it now"), self._use_now, "primary",
               self.app.f_name, (16, 7)).pack(side="right", padx=(0, 8))
        button(self.foot, tr("Show file (to share)"), self._show_file, "quiet",
               self.app.f_small, (12, 7)).pack(side="right", padx=(0, 8))
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self._refill()
        first = next((k for k in self.keys if k not in self.done), self.keys[0])
        self._show(first)

    def _is_done(self, key):
        value = self.done.get(key)
        if isinstance(value, dict):
            return all(value.get(f) for f, _ in self.forms)
        return bool(value)

    def _refill(self):
        needle = self.search.get().strip().lower()
        self.shown = []
        for key in self.keys:
            done = self._is_done(key)
            if self.only_todo.get() and done and key != self.current:
                continue
            if needle:
                said = self.done.get(key)
                said = " ".join(said.values()) if isinstance(said, dict) else (said or "")
                if needle not in key.lower() and needle not in said.lower():
                    continue
            self.shown.append(key)
        self.lines.delete(0, "end")
        for key in self.shown:
            self.lines.insert("end", (DONE if self._is_done(key) else TODO) + _one_line(key))
            if self._is_done(key):
                self.lines.itemconfig("end", fg=DIM)
        self._mark_current()
        total = len(self.keys)
        count = sum(self._is_done(k) for k in self.keys)
        self.progress.config(text=tr("{done} of {total} lines translated",
                                     done=count, total=total))

    def _mark_current(self):
        self.lines.selection_clear(0, "end")
        if self.current in self.shown:
            i = self.shown.index(self.current)
            self.lines.selection_set(i)
            self.lines.see(i)

    def _select_from_list(self):
        sel = self.lines.curselection()
        if sel and self.shown[sel[0]] != self.current:
            if self._keep():
                self._show(self.shown[sel[0]])
            else:
                self._mark_current()

    def _show(self, key):
        self.current = key
        for w in self.right.winfo_children():
            w.destroy()
        english = self.english[key]
        wrap = 470
        tk.Label(self.right, text=tr("English"), bg=SURFACE, fg=FAINT,
                 font=self.app.f_small).pack(anchor="w")
        if isinstance(english, dict):
            shown = "\n".join(f"{f}:  {v}" for f, v in english.items())
        else:
            shown = english
        tk.Label(self.right, text=shown, bg=SURFACE, fg=TEXT, font=self.app.f_body,
                 wraplength=wrap, justify="left").pack(anchor="w", pady=(2, 8))
        if key in self.notes:
            tk.Label(self.right, text=tr("Note: {note}", note=self.notes[key]),
                     bg=SURFACE, fg=DIM, font=self.app.f_small, wraplength=wrap,
                     justify="left").pack(anchor="w", pady=(0, 8))
        if "{" in key:
            tk.Label(self.right, text=tr("Copy the parts in curly braces exactly. "
                                         "The app puts a name or number there."),
                     bg=SURFACE, fg=DIM, font=self.app.f_small, wraplength=wrap,
                     justify="left").pack(anchor="w", pady=(0, 8))

        self.boxes = {}
        saved = self.done.get(key)
        if isinstance(english, dict):
            for form, examples in self.forms:
                nums = ", ".join(str(n) for n in examples)
                hint = (tr("Your translation (used for every number)")
                        if len(self.forms) == 1 else
                        tr("Your translation for numbers like {numbers}", numbers=nums))
                tk.Label(self.right, text=hint,
                         bg=SURFACE, fg=ACCENT, font=self.app.f_small).pack(anchor="w")
                value = saved.get(form, "") if isinstance(saved, dict) else (saved or "")
                self.boxes[form] = self._box(value, height=2)
        else:
            tk.Label(self.right, text=tr("Your translation"), bg=SURFACE, fg=ACCENT,
                     font=self.app.f_small).pack(anchor="w")
            lines = english.count("\n") + 1 + len(english) // 60
            value = saved if isinstance(saved, str) else ""
            self.boxes[""] = self._box(value, height=max(2, min(8, lines)))

        self.problem = tk.Label(self.right, text="", bg=SURFACE, fg=WARN,
                                font=self.app.f_small, wraplength=wrap, justify="left")
        self.problem.pack(anchor="w", pady=(4, 6))
        nav = tk.Frame(self.right, bg=SURFACE)
        nav.pack(fill="x")
        button(nav, tr("Save and next"), lambda: self._step(1), "primary",
               self.app.f_name, (14, 6)).pack(side="left")
        button(nav, tr("Back"), lambda: self._step(-1), "ghost",
               self.app.f_small, (10, 6)).pack(side="left", padx=6)
        button(nav, tr("Copy the English"), self._copy_english, "ghost",
               self.app.f_small, (10, 6)).pack(side="left")
        tk.Label(self.right, text=tr("Enter saves and goes to the next line. "
                                     "Shift+Enter starts a new line in the box."),
                 bg=SURFACE, fg=FAINT, font=self.app.f_small, wraplength=wrap,
                 justify="left").pack(anchor="w", pady=(10, 0))
        self._mark_current()
        next(iter(self.boxes.values())).focus_set()

    def _box(self, value, height):
        box = tk.Text(self.right, height=height, wrap="word", bg=RAISED, fg=TEXT,
                      insertbackground=TEXT, relief="flat", font=self.app.f_body,
                      padx=8, pady=6, undo=True)
        box.insert("1.0", value)
        box.pack(fill="x", pady=(2, 8))
        box.bind("<Return>", lambda _e: (self._step(1), "break")[1])
        box.bind("<Shift-Return>", lambda _e: None)
        box.bind("<Tab>", lambda e: (e.widget.tk_focusNext().focus_set(), "break")[1])
        return box

    def _copy_english(self):
        english = self.english[self.current]
        for form, box in self.boxes.items():
            text = english if isinstance(english, str) else \
                english.get("one" if form == "one" else "other", "")
            box.delete("1.0", "end")
            box.insert("1.0", text)

    def _read(self):
        values = {f: b.get("1.0", "end-1c").strip("\n") for f, b in self.boxes.items()}
        return values[""] if "" in values else values

    def _keep(self):
        """Save the line on screen. False (and a message) if it would break."""
        if self.current is None:
            return True
        value, english = self._read(), self.english[self.current]
        if isinstance(value, dict):
            pairs = [(english.get("one" if f == "one" else "other", ""), v)
                     for f, v in value.items()]
        else:
            pairs = [(english, value)]
        for eng, text in pairs:
            why = pallang.check_line(eng, text)
            if why:
                self.problem.config(text=why)
                return False
        before = self.done.get(self.current)
        if isinstance(value, dict):
            value = {f: v for f, v in value.items() if v}
        if value:
            self.done[self.current] = value
        else:
            self.done.pop(self.current, None)
        if self.done.get(self.current) != before:
            self._save()
        return True

    def _save(self):
        try:
            pallang.save_translation(self.code, self.lang_name.get().strip() or self.code,
                                     self.translator.get().strip(), self.done)
        except OSError as exc:
            messagebox.showerror("EZ Pal Mod Manager", str(exc), parent=self)
            return False
        self.status.config(text=tr("Saved"), fg=DIM)
        return True

    def _step(self, by):
        if not self._keep():
            return
        self._refill()
        order = self.shown if self.current in self.shown else self.keys
        i = order.index(self.current) if self.current in order else -1
        if by > 0 and self.only_todo.get():
            later = [k for k in order[i + 1:] if not self._is_done(k)]
            target = later[0] if later else None
        else:
            j = i + by
            target = order[j] if 0 <= j < len(order) else None
        if target is None:
            self.status.config(text=tr("That was the last line."), fg=GOOD)
            return
        self._show(target)
        if self.only_todo.get():
            self._refill()

    def _finish(self):
        """Keep the line on screen and the name fields before leaving."""
        if self.code is None:
            return True
        if not self._keep():
            return False
        return self._save()

    def _use_now(self):
        if self._finish():
            code = self.code
            super().destroy()
            self.app.set_language(code, reload=True)

    def _show_file(self):
        if self._finish():
            open_in_explorer(pallang.own_file(self.code))
            messagebox.showinfo(
                "EZ Pal Mod Manager",
                tr("This is your translation. To share it, send this file to the "
                   "mod's author or post it on the mod page. Anyone can use it "
                   "with Load language file."), parent=self)

    def destroy(self):
        if self.code is not None and not self._finish():
            if not messagebox.askyesno(
                    "EZ Pal Mod Manager",
                    tr("The line on screen has a problem and won't be saved. "
                       "Close anyway?"), parent=self):
                return
        super().destroy()
