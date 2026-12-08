import tkinter as tk
from tkinter import messagebox, simpledialog


class Node:
    def __init__(self, name, is_dir=False, parent=None):
        self.name = name
        self.is_dir = is_dir
        self.parent = parent
        self.children = {} if is_dir else None
        self.content = "" if not is_dir else None


class VFSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VFS Simulator")
        self.root.geometry("700x450")

        # Inisialisasi struktur VFS
        self.vfs_root = Node("/", is_dir=True)
        self.current_dir = self.vfs_root
        self.selected_file = None

        self._build_ui()
        self.refresh_list()

    def _build_ui(self):
        # Bagian Atas: Navigasi Path
        top_frame = tk.Frame(self.root, padx=10, pady=8)
        top_frame.pack(fill=tk.X)

        self.btn_up = tk.Button(top_frame, text="⬆ Kembali (..)", command=self.go_up)
        self.btn_up.pack(side=tk.LEFT, padx=(0, 10))

        self.lbl_path = tk.Label(top_frame, text="Path: /", font=("Consolas", 11, "bold"))
        self.lbl_path.pack(side=tk.LEFT)

        # Bagian Tengah: Split Kiri (Daftar File) & Kanan (Editor Teks)
        main_frame = tk.Frame(self.root, padx=10, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Panel Kiri: Explorer
        left_frame = tk.Frame(main_frame, width=260)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        tk.Label(left_frame, text="Direktori & File (Klik 2x untuk buka):").pack(anchor="w")

        self.listbox = tk.Listbox(left_frame, font=("Consolas", 10), width=32)
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.listbox.bind("<Double-Button-1>", self.on_double_click)

        # Tombol Aksi
        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(fill=tk.X)

        tk.Button(btn_frame, text="+ Folder", command=self.create_folder).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        tk.Button(btn_frame, text="+ File", command=self.create_file).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        tk.Button(btn_frame, text="Hapus", command=self.delete_item, fg="red").pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # Panel Kanan: Editor Isi File
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.lbl_editor = tk.Label(right_frame, text="Editor File: (Belum ada file dipilih)", font=("Arial", 10, "bold"))
        self.lbl_editor.pack(anchor="w")

        self.text_editor = tk.Text(right_frame, font=("Consolas", 10), state=tk.DISABLED)
        self.text_editor.pack(fill=tk.BOTH, expand=True, pady=5)

        self.btn_save = tk.Button(right_frame, text="Simpan Isi File", command=self.save_file, state=tk.DISABLED)
        self.btn_save.pack(anchor="e")

    def get_current_path(self):
        if self.current_dir == self.vfs_root:
            return "/"
        path = []
        curr = self.current_dir
        while curr != self.vfs_root:
            path.append(curr.name)
            curr = curr.parent
        return "/" + "/".join(reversed(path))

    def refresh_list(self):
        self.lbl_path.config(text=f"Path: {self.get_current_path()}")
        self.listbox.delete(0, tk.END)

        # Urutkan folder di atas, file di bawah
        items = sorted(self.current_dir.children.values(), key=lambda x: (not x.is_dir, x.name))
        for node in items:
            prefix = "[DIR]  " if node.is_dir else "[FILE] "
            self.listbox.insert(tk.END, prefix + node.name)

    def go_up(self):
        if self.current_dir.parent:
            self.current_dir = self.current_dir.parent
            self.reset_editor()
            self.refresh_list()

    def on_double_click(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return

        item_text = self.listbox.get(selection[0])
        name = item_text.replace("[DIR]  ", "").replace("[FILE] ", "")
        target = self.current_dir.children.get(name)

        if target:
            if target.is_dir:
                self.current_dir = target
                self.reset_editor()
                self.refresh_list()
            else:
                self.selected_file = target
                self.lbl_editor.config(text=f"Editor File: {target.name}")
                self.text_editor.config(state=tk.NORMAL)
                self.text_editor.delete("1.0", tk.END)
                self.text_editor.insert("1.0", target.content)
                self.btn_save.config(state=tk.NORMAL)

    def create_folder(self):
        name = simpledialog.askstring("Buat Folder", "Masukkan nama folder:")
        if name:
            name = name.strip()
            if name in self.current_dir.children:
                messagebox.showerror("Error", f"'{name}' sudah ada.")
                return
            self.current_dir.children[name] = Node(name, is_dir=True, parent=self.current_dir)
            self.refresh_list()

    def create_file(self):
        name = simpledialog.askstring("Buat File", "Masukkan nama file (misal: catatan.txt):")
        if name:
            name = name.strip()
            if name in self.current_dir.children:
                messagebox.showerror("Error", f"'{name}' sudah ada.")
                return
            self.current_dir.children[name] = Node(name, is_dir=False, parent=self.current_dir)
            self.refresh_list()

    def delete_item(self):
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("Peringatan", "Pilih file atau folder yang ingin dihapus.")
            return

        item_text = self.listbox.get(selection[0])
        name = item_text.replace("[DIR]  ", "").replace("[FILE] ", "")

        if messagebox.askyesno("Konfirmasi", f"Yakin ingin menghapus '{name}'?"):
            if self.selected_file and self.selected_file.name == name:
                self.reset_editor()
            del self.current_dir.children[name]
            self.refresh_list()

    def save_file(self):
        if self.selected_file:
            self.selected_file.content = self.text_editor.get("1.0", tk.END).rstrip("\n")
            messagebox.showinfo("Sukses", f"File '{self.selected_file.name}' berhasil disimpan di memori.")

    def reset_editor(self):
        self.selected_file = None
        self.lbl_editor.config(text="Editor File: (Belum ada file dipilih)")
        self.text_editor.config(state=tk.NORMAL)
        self.text_editor.delete("1.0", tk.END)
        self.text_editor.config(state=tk.DISABLED)
        self.btn_save.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = VFSApp(root)
    root.mainloop()