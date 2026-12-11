"""Tkinter UI for Huffman & LZ77 file compressor."""
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from compressor import compress_file as compress_huffman, decompress_file as decompress_huffman
from lz77 import LZ77


def compress_lz77(src, dst=None):
    dst = dst or src + ".lz77"
    lz = LZ77()
    lz.compress(src, dst)
    orig_size = os.path.getsize(src)
    comp_size = os.path.getsize(dst)
    saved = (1 - comp_size / orig_size) * 100 if orig_size else 0.0
    
    # Verification check
    temp_restored = src + ".tmp_verify"
    lz.decompress(dst, temp_restored)
    verified = False
    if os.path.exists(temp_restored):
        with open(src, "rb") as f1, open(temp_restored, "rb") as f2:
            verified = (f1.read() == f2.read())
        os.remove(temp_restored)

    return {
        "source": src,
        "output": dst,
        "original": orig_size,
        "compressed": comp_size,
        "saved_percent": saved,
        "verified": verified
    }

def decompress_lz77(src, dst=None):
    if dst is None:
        base = src[:-5] if src.endswith(".lz77") else src
        root, ext = os.path.splitext(base)
        dst = root + "_restored" + ext
    lz = LZ77()
    lz.decompress(src, dst)
    comp_size = os.path.getsize(src)
    orig_size = os.path.getsize(dst)
    return {
        "source": src,
        "output": dst,
        "original": orig_size,
        "compressed": comp_size,
        "saved_percent": 0.0,
        "verified": True
    }


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("File Compression Suite (Huffman & LZ77)")
        self.geometry("580x300")
        self.resizable(False, False)

        self.path = tk.StringVar()
        self.algo = tk.StringVar(value="Huffman")
        self.result = tk.StringVar(value="Choose a file and algorithm to begin.")

        frame = ttk.Frame(self, padding=15)
        frame.pack(fill="both", expand=True)

        # File selection
        ttk.Label(frame, text="File path:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.path, width=50).grid(row=1, column=0, sticky="we")
        ttk.Button(frame, text="Browse...", command=self.browse).grid(row=1, column=1, padx=(8, 0))

        # Algorithm Selection Dropdown
        ttk.Label(frame, text="Compression Algorithm:").grid(row=2, column=0, sticky="w", pady=(10, 2))
        algo_dropdown = ttk.Combobox(frame, textvariable=self.algo, values=["Huffman", "LZ77"], state="readonly", width=15)
        algo_dropdown.grid(row=3, column=0, sticky="w")

        # Action Buttons
        buttons = ttk.Frame(frame)
        buttons.grid(row=4, column=0, columnspan=2, sticky="w", pady=(15, 0))
        ttk.Button(buttons, text="Compress", command=self.compress).pack(side="left")
        ttk.Button(buttons, text="Decompress", command=self.decompress).pack(side="left", padx=8)

        # Output / Results Label
        ttk.Label(frame, textvariable=self.result, justify="left", wraplength=540).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=15)
        frame.columnconfigure(0, weight=1)

    def browse(self):
        p = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[("All supported", "*.txt;*.huf;*.lz77"), ("Text files", "*.txt"), ("Huffman", "*.huf"), ("LZ77", "*.lz77"), ("All files", "*.*")])
        if p:
            self.path.set(p)

    def _run(self, action):
        p = self.path.get().strip()
        if not os.path.isfile(p):
            messagebox.showerror("Error", "Please choose an existing file.")
            return
        self.config(cursor="watch")
        self.update_idletasks()
        try:
            return action(p)
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            self.config(cursor="")

    def compress(self):
        selected_algo = self.algo.get()
        if selected_algo == "Huffman":
            action = compress_huffman
        else:
            action = compress_lz77

        s = self._run(lambda p: action(p))
        if s:
            self.result.set(
                f"Algorithm:   {selected_algo}\n"
                f"Original:    {s['original']:,} bytes\n"
                f"Compressed:  {s['compressed']:,} bytes\n"
                f"Space saved: {s['saved_percent']:.1f}%\n"
                f"Round-trip:  {'passed' if s['verified'] else 'FAILED'}\n"
                f"Saved to:    {s['output']}"
            )

    def decompress(self):
        p = self.path.get().strip()
        if p.endswith(".lz77") or (self.algo.get() == "LZ77" and not p.endswith(".huf")):
            action = decompress_lz77
            algo_used = "LZ77"
        else:
            action = decompress_huffman
            algo_used = "Huffman"

        s = self._run(action)
        if s:
            self.result.set(
                f"Algorithm:  {algo_used}\n"
                f"Restored:   {s['original']:,} bytes\n"
                f"Saved to:   {s['output']}"
            )


if __name__ == "__main__":
    App().mainloop()
