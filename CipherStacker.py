import tkinter as tk
from tkinter import ttk, messagebox
import string

# -----------------------------
# Cipher Logic (Model)
# -----------------------------
ALPHABET = string.ascii_uppercase

class CipherLogic:
    """Handles the mathematical logic for encryption and decryption."""
    
    @staticmethod
    def caesar(text, shift, decrypt=False):
        if decrypt:
            shift = -shift
        
        result = []
        for char in text.upper():
            if char in ALPHABET:
                idx = (ALPHABET.index(char) + shift) % 26
                result.append(ALPHABET[idx])
            else:
                result.append(char)
        return "".join(result)

    @staticmethod
    def vigenere(text, key, decrypt=False):
        result = []
        key = key.upper()
        key_indices = [ALPHABET.index(k) for k in key if k in ALPHABET]
        
        if not key_indices:
            return text 

        key_len = len(key_indices)
        key_pos = 0

        for char in text.upper():
            if char in ALPHABET:
                shift = key_indices[key_pos % key_len]
                if decrypt:
                    shift = -shift
                
                idx = (ALPHABET.index(char) + shift) % 26
                result.append(ALPHABET[idx])
                key_pos += 1
            else:
                result.append(char)
        return "".join(result)

    @staticmethod
    def stack_cipher(text, caesar_shift, vigenere_key, decrypt=False):
        if decrypt:
            step1 = CipherLogic.vigenere(text, vigenere_key, decrypt=True)
            return CipherLogic.caesar(step1, caesar_shift, decrypt=True)
        else:
            step1 = CipherLogic.caesar(text, caesar_shift, decrypt=False)
            return CipherLogic.vigenere(step1, vigenere_key, decrypt=False)

# -----------------------------
# GUI Application (View/Controller)
# -----------------------------
class CipherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cipher Stacker Pro - Terminal Mode")
        self.root.geometry("600x500")
        
        # 1. Set Root Background
        self.root.configure(bg="black")
        
        # 2. Configure grid weight for responsiveness
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # 3. Setup Custom Styles
        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam') 
        
        BG_COLOR = "black"
        FG_COLOR = "cyan"
        ACCENT_COLOR = "#004444" 

        # Global Config
        style.configure(".", background=BG_COLOR, foreground=FG_COLOR, font=("Consolas", 10))
        
        # Frame and Label
        style.configure("TFrame", background=BG_COLOR)
        style.configure("TLabel", background=BG_COLOR, foreground=FG_COLOR)
        
        # Button Styles
        style.configure("TButton", 
                        background=BG_COLOR, 
                        foreground=FG_COLOR, 
                        bordercolor=FG_COLOR,
                        focuscolor=FG_COLOR,
                        lightcolor=BG_COLOR,
                        darkcolor=BG_COLOR)
        
        style.map("TButton",
                  background=[("active", ACCENT_COLOR), ("pressed", FG_COLOR)],
                  foreground=[("pressed", BG_COLOR)])

        # Entry Styles - Added fieldbackground for the internal text area
        style.configure("TEntry", 
                        fieldbackground=BG_COLOR, 
                        foreground=FG_COLOR, 
                        insertcolor=FG_COLOR,
                        bordercolor=FG_COLOR,
                        lightcolor=BG_COLOR,
                        darkcolor=BG_COLOR)

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky="nsew")
        main_frame.columnconfigure(1, weight=1) # Allow entry boxes to expand

        # --- Input Section ---
        ttk.Label(main_frame, text="MESSAGE:").grid(row=0, column=0, sticky="w", pady=5)
        self.entry_message = ttk.Entry(main_frame)
        self.entry_message.grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        ttk.Label(main_frame, text="CAESAR SHIFT:").grid(row=1, column=0, sticky="w", pady=5)
        self.entry_caesar = ttk.Entry(main_frame)
        self.entry_caesar.grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        ttk.Label(main_frame, text="VIGENÈRE KEY:").grid(row=2, column=0, sticky="w", pady=5)
        self.entry_vigenere = ttk.Entry(main_frame)
        self.entry_vigenere.grid(row=2, column=1, sticky="ew", pady=5, padx=5)

        # --- Button Section ---
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="ENCRYPT", command=self.run_encrypt).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="DECRYPT", command=self.run_decrypt).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="CLEAR", command=self.clear_fields).pack(side="left", padx=10)

        # --- Output Section ---
        ttk.Label(main_frame, text="RESULT:").grid(row=4, column=0, sticky="w")
        
        self.output_text = tk.Text(
            main_frame, 
            height=8, 
            font=("Consolas", 11),
            bg="black", 
            fg="cyan", 
            insertbackground="cyan",
            selectbackground="cyan",
            selectforeground="black",
            relief="flat",
            highlightbackground="#004444",
            highlightcolor="cyan",
            highlightthickness=1
        )
        self.output_text.grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)
        self.output_text.config(state="disabled")

    def get_inputs(self):
        msg = self.entry_message.get().strip()
        v_key = self.entry_vigenere.get().strip()
        c_key_str = self.entry_caesar.get().strip()

        if not msg or not v_key or not c_key_str:
            messagebox.showwarning("ERROR", "ALL FIELDS REQUIRED.")
            return None

        try:
            c_key = int(c_key_str)
            return msg, c_key, v_key
        except ValueError:
            messagebox.showerror("ERROR", "CAESAR SHIFT MUST BE AN INTEGER.")
            return None

    def display_result(self, text):
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, text)
        self.output_text.config(state="disabled")

    def run_encrypt(self):
        data = self.get_inputs()
        if data:
            msg, c_key, v_key = data
            result = CipherLogic.stack_cipher(msg, c_key, v_key, decrypt=False)
            self.display_result(result)

    def run_decrypt(self):
        data = self.get_inputs()
        if data:
            msg, c_key, v_key = data
            result = CipherLogic.stack_cipher(msg, c_key, v_key, decrypt=True)
            self.display_result(result)

    def clear_fields(self):
        self.entry_message.delete(0, tk.END)
        self.entry_caesar.delete(0, tk.END)
        self.entry_vigenere.delete(0, tk.END)
        self.display_result("")

if __name__ == "__main__":
    root = tk.Tk()
    # Set the icon color/theme at the OS level if possible
    app = CipherApp(root)
    root.mainloop()