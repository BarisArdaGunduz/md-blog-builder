from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox
import webbrowser
import customtkinter as ctk

from generator.builder import render_markdown_file

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class MarkdownConverterApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Markdown → HTML Dönüştürücü")
        self.geometry("840x600")
        self.minsize(720, 480)

        self.last_html_path: Path | None = None
        self._build_ui()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Üst Panel: Dosya ve Çıktı Klasörü ---
        top_frame = ctk.CTkFrame(self)
        top_frame.grid(row=0, column=0, padx=16, pady=(16, 8), sticky="ew")
        top_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(top_frame, text="Markdown (.md):").grid(
            row=0, column=0, padx=(12, 8), pady=(12, 6), sticky="w"
        )
        self.file_entry = ctk.CTkEntry(
            top_frame, placeholder_text="Dönüştürülecek .md dosyasını seçin..."
        )
        self.file_entry.grid(row=0, column=1, padx=8, pady=(12, 6), sticky="ew")
        ctk.CTkButton(
            top_frame, text="Dosya Seç", width=120, command=self._select_md_file
        ).grid(row=0, column=2, padx=(8, 12), pady=(12, 6))

        ctk.CTkLabel(top_frame, text="Çıktı Klasörü:").grid(
            row=1, column=0, padx=(12, 8), pady=(6, 12), sticky="w"
        )
        self.out_entry = ctk.CTkEntry(top_frame)
        self.out_entry.insert(0, "dist")
        self.out_entry.grid(row=1, column=1, padx=8, pady=(6, 12), sticky="ew")
        ctk.CTkButton(
            top_frame, text="Klasör Seç", width=120, command=self._select_out_dir
        ).grid(row=1, column=2, padx=(8, 12), pady=(6, 12))

        # --- Orta Panel: Site Başlığı ve Aksiyon Butonları ---
        action_frame = ctk.CTkFrame(self)
        action_frame.grid(row=1, column=0, padx=16, pady=8, sticky="ew")
        action_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(action_frame, text="Sayfa Başlığı:").grid(
            row=0, column=0, padx=(12, 8), pady=10, sticky="w"
        )
        self.title_entry = ctk.CTkEntry(action_frame)
        self.title_entry.insert(0, "Teknik Notlar")
        self.title_entry.grid(row=0, column=1, padx=8, pady=10, sticky="ew")

        self.open_btn = ctk.CTkButton(
            action_frame,
            text="Tarayıcıda Aç",
            fg_color="#374151",
            hover_color="#1f2937",
            state="disabled",
            command=self._open_in_browser,
        )
        self.open_btn.grid(row=0, column=2, padx=(8, 6), pady=10)

        self.convert_btn = ctk.CTkButton(
            action_frame,
            text="HTML'e Dönüştür",
            command=self._convert_file,
        )
        self.convert_btn.grid(row=0, column=3, padx=(6, 12), pady=10)

        # --- Alt Orta Panel: Üretilen HTML Önizleme ---
        preview_frame = ctk.CTkFrame(self)
        preview_frame.grid(row=2, column=0, padx=16, pady=8, sticky="nsew")
        preview_frame.grid_columnconfigure(0, weight=1)
        preview_frame.grid_rowconfigure(0, weight=1)

        self.preview_box = ctk.CTkTextbox(preview_frame, font=("Consolas", 12))
        self.preview_box.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")
        self.preview_box.insert(
            "1.0",
            "Bir .md dosyası seçip 'HTML'e Dönüştür' butonuna basın.\n"
            "Üretilen HTML kodu burada görüntülenecektir.\n",
        )
        self.preview_box.configure(state="disabled")

        # --- Durum Çubuğu ---
        self.status_label = ctk.CTkLabel(self, text="Durum: Hazır", anchor="w")
        self.status_label.grid(row=3, column=0, padx=20, pady=(4, 12), sticky="ew")

    def _select_md_file(self) -> None:
        selected = filedialog.askopenfilename(
            title="Markdown Dosyası Seçin",
            filetypes=[("Markdown Dosyaları", "*.md"), ("Tüm Dosyalar", "*.*")],
        )
        if selected:
            self.file_entry.delete(0, "end")
            self.file_entry.insert(0, selected)

    def _select_out_dir(self) -> None:
        selected = filedialog.askdirectory(title="Çıktı Klasörünü Seçin")
        if selected:
            self.out_entry.delete(0, "end")
            self.out_entry.insert(0, selected)

    def _set_preview(self, content: str) -> None:
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", content)
        self.preview_box.configure(state="disabled")

    def _convert_file(self) -> None:
        raw_md = self.file_entry.get().strip()
        raw_out = self.out_entry.get().strip() or "dist"
        site_title = self.title_entry.get().strip() or "Teknik Notlar"

        if not raw_md:
            messagebox.showwarning("Eksik Dosya", "Lütfen önce dönüştürülecek bir .md dosyası seçin.")
            return

        try:
            html_path = render_markdown_file(
                md_path=Path(raw_md),
                output_dir=Path(raw_out),
                site_title=site_title,
            )
        except FileNotFoundError as exc:
            messagebox.showerror("Dosya Hatası", str(exc))
            return
        except Exception as exc:
            messagebox.showerror("Dönüştürme Hatası", str(exc))
            return

        self.last_html_path = html_path.resolve()
        generated_html = self.last_html_path.read_text(encoding="utf-8")
        self._set_preview(generated_html)
        self.open_btn.configure(state="normal")
        self.status_label.configure(text=f"Durum: Oluşturuldu → {self.last_html_path}")

    def _open_in_browser(self) -> None:
        if self.last_html_path and self.last_html_path.exists():
            webbrowser.open(self.last_html_path.as_uri())


def main() -> None:
    app = MarkdownConverterApp()
    app.mainloop()


if __name__ == "__main__":
    main()