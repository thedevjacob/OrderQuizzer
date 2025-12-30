import tkinter as tk
from tkinter import ttk
import random

correct_order = [
    "Early World",
    "Patriarchs",
    "Egypt & Exodus",
    "Wilderness / Desert Wanderings",
    "Conquest & Judges",
    "United Kingdom (Royal Kingdom)",
    "Divided Kingdom",
    "Exile",
    "Return",
    "Maccabean Period",
    "Messianic Fulfillment",
    "The Church",
]

bg = "#0b1020"
panel = "#101a33"
text = "#e8ecff"
muted = "#a9b3da"
accent = "#6ea8ff"
border = "#26335c"
good = "#29d391"
bad = "#ff5c7c"

font_title = ("Segoe UI", 16, "bold")
font_h2 = ("Segoe UI", 12, "bold")
font_body = ("Segoe UI", 11)
font_small = ("Segoe UI", 10)


class Slot(tk.Frame):
    def __init__(self, master, index, expected_text, on_clear, on_drag_start, on_drag_move, on_drag_end, *args, **kwargs):
        super().__init__(master, bg=bg, *args, **kwargs)
        self.index = index
        self.expected_text = expected_text
        self.on_clear = on_clear
        self.on_drag_start = on_drag_start
        self.on_drag_move = on_drag_move
        self.on_drag_end = on_drag_end

        self.border_frame = tk.Frame(self, bg=border, bd=0, highlightthickness=2, highlightbackground=border)
        self.border_frame.pack(fill="x", pady=6)

        inner = tk.Frame(self.border_frame, bg=panel)
        inner.pack(fill="x", padx=2, pady=2)

        self.num_label = tk.Label(inner, text=f"{index + 1:02d}", fg=muted, bg=panel, font=font_small)
        self.num_label.pack(side="left", padx=(10, 8), pady=10)

        self.text_var = tk.StringVar(value="empty")
        self.text_label = tk.Label(inner, textvariable=self.text_var, fg=text, bg=panel, font=font_body)
        self.text_label.pack(side="left", padx=6, pady=10)

        self.clear_btn = tk.Label(inner, text="✕", fg=muted, bg=panel, font=("Segoe UI", 11, "bold"))
        self.clear_btn.pack(side="right", padx=12)
        self.clear_btn.bind("<Button-1>", lambda e: self.clear())

        self.current_word = None
        self.drag_started_here = False

        for w in (self, self.border_frame, inner, self.num_label, self.text_label):
            w.slot_obj = self
            w.bind("<Button-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)
            w.bind("<ButtonRelease-1>", self._drag_end)

        self.set_empty()

    def _drag_start(self, e):
        if self.current_word:
            self.drag_started_here = True
            self.on_drag_start(self.current_word, ("slot", self.index), e.x_root, e.y_root)

    def _drag_move(self, e):
        if self.current_word:
            self.on_drag_move(e.x_root, e.y_root)

    def _drag_end(self, e):
        if self.drag_started_here:
            self.on_drag_end(e.x_root, e.y_root)
        self.drag_started_here = False

    def set_border(self, color):
        self.border_frame.configure(highlightbackground=color)

    def set_empty(self):
        self.text_var.set("empty")
        self.current_word = None

    def apply_outline(self, show_answers):
        if not self.current_word:
            self.set_border(border)
            return
        if not show_answers:
            self.set_border(accent)
            return
        if self.current_word == self.expected_text:
            self.set_border(good)
        else:
            self.set_border(bad)

    def place_word(self, word, show_answers):
        self.current_word = word
        self.text_var.set(word)
        self.apply_outline(show_answers)

    def clear(self):
        word = self.current_word
        self.set_empty()
        self.set_border(border)
        if word:
            self.on_clear(word)


class DraggableWord(tk.Frame):
    def __init__(self, master, word, on_drag_start, on_drag_move, on_drag_end, *args, **kwargs):
        super().__init__(master, bg=panel, *args, **kwargs)
        self.word = word
        self.on_drag_start = on_drag_start
        self.on_drag_move = on_drag_move
        self.on_drag_end = on_drag_end

        self.configure(highlightthickness=2, highlightbackground=border)

        self.label = tk.Label(self, text=word, fg=text, bg=panel, font=font_body)
        self.label.pack(padx=12, pady=8)

        for w in (self, self.label):
            w.bind("<Button-1>", self._start)
            w.bind("<B1-Motion>", self._move)
            w.bind("<ButtonRelease-1>", self._end)

    def _start(self, e):
        self.on_drag_start(self.word, ("bank", None), e.x_root, e.y_root)

    def _move(self, e):
        self.on_drag_move(e.x_root, e.y_root)

    def _end(self, e):
        self.on_drag_end(e.x_root, e.y_root)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bible Periods Ordering Quiz")
        self.geometry("980x640")
        self.minsize(900, 600)
        self.configure(bg=bg)

        self.dragging_word = None
        self.drag_origin = None
        self.drag_ghost = None
        self.show_answers = True

        self.word_to_slot = {w: None for w in correct_order}
        self.slot_to_word = {i: None for i in range(len(correct_order))}

        header = tk.Frame(self, bg=bg)
        header.pack(fill="x", padx=24, pady=(20, 10))

        tk.Label(header, text="Order the Periods", fg=text, bg=bg, font=font_title).pack(side="left")

        btns = tk.Frame(header, bg=bg)
        btns.pack(side="right")

        self._make_button(btns, "Shuffle Bank", self.shuffle_bank).pack(side="left", padx=6)
        self.toggle_btn = self._make_button(btns, "Show Answers: On", self.toggle_answers)
        self.toggle_btn.pack(side="left", padx=6)
        self._make_button(btns, "Reset", self.reset).pack(side="left", padx=6)

        content = tk.Frame(self, bg=bg)
        content.pack(fill="both", expand=True, padx=24, pady=14)

        bank_panel = tk.Frame(content, bg=bg)
        bank_panel.pack(side="left", fill="y", padx=(0, 16))

        tk.Label(bank_panel, text="Word Bank", fg=text, bg=bg, font=font_h2).pack(anchor="w")

        self.bank_card = tk.Frame(bank_panel, bg=panel, highlightthickness=1, highlightbackground=border)
        self.bank_card.pack(fill="y", expand=True, pady=(10, 0))

        bank_hint = tk.Label(
            bank_panel,
            text="Drag a word to a slot. \nX to remove word or drag to bank.",
            fg=muted,
            bg=bg,
            font=font_small,
            justify="left",
        )
        bank_hint.pack(anchor="w", pady=(10, 0))

        slots_panel = tk.Frame(content, bg=bg)
        slots_panel.pack(side="left", fill="both", expand=True)

        tk.Label(slots_panel, text=f"Slots (1 → {len(correct_order)})", fg=text, bg=bg, font=font_h2).pack(anchor="w")

        self.slots_canvas = tk.Canvas(slots_panel, bg=bg, highlightthickness=0)
        self.slots_canvas.pack(fill="both", expand=True, pady=(10, 0))

        scrollbar = ttk.Scrollbar(slots_panel, orient="vertical", command=self.slots_canvas.yview)
        scrollbar.place(relx=1.0, rely=0.12, relheight=0.88, anchor="ne")
        self.slots_canvas.configure(yscrollcommand=scrollbar.set)

        self.slots_frame = tk.Frame(self.slots_canvas, bg=bg)
        self.slots_window = self.slots_canvas.create_window((0, 0), window=self.slots_frame, anchor="nw")

        self.slots_frame.bind("<Configure>", self._on_slots_configure)
        self.slots_canvas.bind("<Configure>", self._on_canvas_configure)

        self.slots = []
        for i, expected in enumerate(correct_order):
            slot = Slot(
                self.slots_frame,
                i,
                expected,
                self.return_to_bank,
                self.drag_start,
                self.drag_move,
                self.drag_end,
            )
            slot.pack(fill="x", padx=4)
            self.slots.append(slot)

        self.bank_order = correct_order[:]
        random.shuffle(self.bank_order)
        self.bank_chips = {}
        self._create_bank_chips()
        self.update_bank_view()

        self.bind_all("<MouseWheel>", self._on_mousewheel)

    def _make_button(self, parent, label, cmd):
        b = tk.Label(parent, text=label, fg=text, bg="#1b2a52", font=font_small, padx=12, pady=8)
        b.configure(cursor="hand2")
        b.bind("<Enter>", lambda e: b.configure(bg="#223564"))
        b.bind("<Leave>", lambda e: b.configure(bg="#1b2a52"))
        b.bind("<Button-1>", lambda e: cmd())
        return b

    def _on_mousewheel(self, e):
        try:
            self.slots_canvas.yview_scroll(int(e.delta / 120), "units")
        except tk.TclError:
            pass

    def _on_slots_configure(self, _e):
        self.slots_canvas.configure(scrollregion=self.slots_canvas.bbox("all"))

    def _on_canvas_configure(self, e):
        self.slots_canvas.itemconfigure(self.slots_window, width=e.width - 16)

    def toggle_answers(self):
        self.show_answers = not self.show_answers
        self.toggle_btn.configure(text=f"Show Answers: {'On' if self.show_answers else 'Off'}")
        self.refresh_outlines()

    def refresh_outlines(self):
        for slot in self.slots:
            slot.apply_outline(self.show_answers)

    def _create_bank_chips(self):
        for w in correct_order:
            chip = DraggableWord(self.bank_card, w, self.drag_start, self.drag_move, self.drag_end)
            self.bank_chips[w] = chip

    def update_bank_view(self):
        for child in self.bank_card.winfo_children():
            child.pack_forget()

        for w in self.bank_order:
            if self.word_to_slot[w] is None:
                self.bank_chips[w].pack(fill="x", padx=12, pady=8)

    def drag_start(self, word, origin, x_root, y_root):
        self.dragging_word = word
        self.drag_origin = origin
        self._create_ghost(x_root, y_root)

    def drag_move(self, x_root, y_root):
        if self.drag_ghost:
            self.drag_ghost.geometry(f"+{x_root + 8}+{y_root + 8}")

    def drag_end(self, x_root, y_root):
        if not self.dragging_word:
            self._destroy_ghost()
            return

        word = self.dragging_word
        target_slot = self._slot_under_pointer(x_root, y_root)
        over_bank = self._is_over_bank(x_root, y_root)

        self.dragging_word = None
        self.drag_origin = None
        self._destroy_ghost()

        if target_slot is not None:
            self.after_idle(lambda: self.drop_into_slot(word, target_slot.index))
        elif over_bank:
            self.after_idle(lambda: self.return_to_bank(word))

    def _is_over_bank(self, x_root, y_root):
        w = self.winfo_containing(x_root, y_root)
        while w is not None:
            if w == self.bank_card:
                return True
            w = w.master
        return False

    def _create_ghost(self, x_root, y_root):
        self._destroy_ghost()
        self.drag_ghost = tk.Toplevel(self)
        self.drag_ghost.overrideredirect(True)
        self.drag_ghost.attributes("-topmost", True)
        self.drag_ghost.configure(bg=bg)

        chip = tk.Frame(self.drag_ghost, bg=panel, highlightthickness=2, highlightbackground=accent)
        chip.pack()
        tk.Label(chip, text=self.dragging_word, fg=text, bg=panel, font=font_body).pack(padx=12, pady=8)
        self.drag_ghost.geometry(f"+{x_root + 8}+{y_root + 8}")

    def _destroy_ghost(self):
        if self.drag_ghost:
            try:
                self.drag_ghost.destroy()
            except tk.TclError:
                pass
        self.drag_ghost = None

    def _slot_under_pointer(self, x_root, y_root):
        w = self.winfo_containing(x_root, y_root)
        while w is not None:
            if hasattr(w, "slot_obj"):
                return w.slot_obj
            w = w.master
        return None

    def drop_into_slot(self, word, slot_index):
        current_slot = self.word_to_slot.get(word)
        if current_slot is not None:
            self._remove_word_from_slot(current_slot)

        existing = self.slot_to_word.get(slot_index)
        if existing:
            self.word_to_slot[existing] = None

        self.slot_to_word[slot_index] = word
        self.word_to_slot[word] = slot_index
        self.slots[slot_index].place_word(word, self.show_answers)

        self.update_bank_view()
        self.refresh_outlines()

    def _remove_word_from_slot(self, slot_index):
        word = self.slot_to_word.get(slot_index)
        if word:
            self.word_to_slot[word] = None
        self.slot_to_word[slot_index] = None
        self.slots[slot_index].set_empty()
        self.slots[slot_index].apply_outline(self.show_answers)

    def return_to_bank(self, word):
        slot_index = self.word_to_slot.get(word)
        if slot_index is not None:
            self._remove_word_from_slot(slot_index)
        self.update_bank_view()
        self.refresh_outlines()

    def reset(self):
        for w in correct_order:
            self.word_to_slot[w] = None
        for i in range(len(self.slots)):
            self.slot_to_word[i] = None
            self.slots[i].set_empty()
            self.slots[i].apply_outline(self.show_answers)

        self.bank_order = correct_order[:]
        random.shuffle(self.bank_order)
        self.update_bank_view()
        self.refresh_outlines()

    def shuffle_bank(self):
        remaining = [w for w in self.bank_order if self.word_to_slot[w] is None]
        random.shuffle(remaining)
        used = [w for w in self.bank_order if self.word_to_slot[w] is not None]
        self.bank_order = remaining + used
        self.update_bank_view()


if __name__ == "__main__":
    App().mainloop()
