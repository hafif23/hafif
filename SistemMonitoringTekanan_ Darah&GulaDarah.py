import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv
from abc import ABC, abstractmethod  # Modul 6: Abstraction
import collections # Untuk Deque (Queue)

# Optional libs (Matplotlib & PIL)
HAS_MATPLOTLIB = True
try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
except Exception:
    HAS_MATPLOTLIB = False

HAS_PIL = True
try:
    from PIL import Image, ImageTk
except Exception:
    HAS_PIL = False


# 7

class RiwayatStack:
    """Implementasi Stack (LIFO) untuk menyimpan riwayat pengukuran."""
    def __init__(self):
        self._items = [] # Modul 1: Array/List

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if not self.is_empty():
            return self._items.pop()
        return None

    def is_empty(self):
        return len(self._items) == 0

    def get_all(self):
        # Mengembalikan list untuk display (LIFO: data terbaru di atas)
        return self._items[::-1]
    
    def clear(self):
        self._items.clear()

class LogQueue:
    """Implementasi Queue (FIFO) untuk log aktivitas sistem."""
    def __init__(self):
        self._items = collections.deque()

    def enqueue(self, item):
        self._items.append(item)

    def dequeue(self):
        if len(self._items) > 0:
            return self._items.popleft()
        return None

# 4 dan 2

def klasifikasi_tekanan(sistol: int, diastol: int):
    """
    Mengklasifikasikan tekanan darah berdasarkan input Sistol dan Diastol.
    """
    # Emergency first
    if sistol > 180 or diastol > 120:
        return ("Krisis Hipertensi (DARURAT)", "darurat")
    
    # Hypotension (low)
    if sistol < 90 or diastol < 60:
        return ("Hipotensi (Rendah)", "peringatan")
    
    # Normal (both must be below threshold)
    if sistol < 120 and diastol < 80:
        return ("Normal", "normal")
    
    # Elevated / Prehypertension
    if 120 <= sistol < 130 and diastol < 80:
        return ("Tingkat Pra-Hipertensi", "peringatan")
    
    # Stage 1 Hypertension
    if (130 <= sistol <= 139) or (80 <= diastol <= 89):
        return ("Hipertensi Tingkat 1", "peringatan")
    
    # Stage 2 Hypertension
    if (140 <= sistol <= 159) or (90 <= diastol <= 99):
        return ("Hipertensi Tingkat 2", "peringatan")
    
    # Severe Stage 2 or above
    if sistol >= 160 or diastol >= 100:
        return ("Hipertensi Tingkat 2 (Berat)", "peringatan")
    
    return ("Tidak Terkategori", "peringatan")

def klasifikasi_gula(nilai: float, jenis: str):
    """
    Mengklasifikasikan gula darah.
    jenis: 'puasa' atau 'acak'
    """
    if nilai < 54:
        return ("Hipoglikemia (Berat)", "darurat")
    
    if jenis == "puasa":
        if nilai < 70:
            return ("Rendah (Hipoglikemia)", "peringatan")
        if nilai < 100:
            return ("Normal", "normal")
        if 100 <= nilai <= 125:
            return ("Prediabetes", "peringatan")
        if nilai >= 126:
            return ("Diabetes", "peringatan")
    else:  # acak
        if nilai < 70:
            return ("Rendah (Hipoglikemia)", "peringatan")
        if nilai < 140:
            return ("Normal", "normal")
        if 140 <= nilai <= 199:
            return ("Prediabetes (Impaired glucose tolerance)", "peringatan")
        if nilai >= 200:
            return ("Diabetes (mungkin)", "peringatan")
            
    return ("Tidak Terkategori", "peringatan")

# 6

class Pengukuran:
    def __init__(self, nama, waktu, sistol, diastol, gula, jenis_gula, bp_kat, gula_kat):
        self.nama = nama
        self.waktu = waktu
        # Encapsulation: Private variable
        self.__sistol = sistol
        self.__diastol = diastol
        self.gula = gula
        self.jenis_gula = jenis_gula
        self.bp_kat = bp_kat
        self.gula_kat = gula_kat

    # Setter dan Getter (Modul 6)
    @property
    def sistol(self):
        return self.__sistol

    @sistol.setter
    def sistol(self, value):
        self.__sistol = value

    @property
    def diastol(self):
        return self.__diastol

    @diastol.setter
    def diastol(self, value):
        self.__diastol = value

# 6 dan 5

class BaseHealthApp(ABC):
    """Abstract Base Class (Modul 6)."""
    @abstractmethod
    def proses_pengukuran(self):
        pass

    @abstractmethod
    def bersihkan_input(self):
        pass

# 8

class HealthCheckApp(tk.Tk, BaseHealthApp): # Modul 5: Inheritance
    def __init__(self):
        # Modul 5: Constructor
        super().__init__()
        self.title("Sistem Monitoring Tekanan Darah & Gula Darah")
        self.geometry("980x640")
        self.resizable(False, False)
        self.configure(bg="#f5f7fa")

        # Inisialisasi Struktur Data (Modul 7)
        self.riwayat_stack = RiwayatStack() 
        self.log_queue = LogQueue()

        self.bg_image = None
        self._setup_style()
        self._load_default_background()
        self._create_widgets()

    def _setup_style(self):
        self.style = ttk.Style(self)
        self.style.configure(".", font=("Segoe UI", 10))
        self.style.configure("Heading.TLabel", font=("Segoe UI", 14, "bold"))
        self.style.configure("TButton", padding=6)

    def _load_default_background(self):
        try:
            img_path = os.path.join("assets", "backgorund.PNG")
            if os.path.exists(img_path):
                if HAS_PIL:
                    img = Image.open(img_path).resize((980, 640), Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.ANTIALIAS)
                    self.bg_image = ImageTk.PhotoImage(img)
                else:
                    self.bg_image = tk.PhotoImage(file=img_path)
                bg_lbl = tk.Label(self, image=self.bg_image)
                bg_lbl.place(x=0, y=0, relwidth=1, relheight=1)
                bg_lbl.lower()
        except Exception:
            pass

    def _create_widgets(self):
        # --- TOP ---
        self.top_frame = ttk.Frame(self, padding=6)
        self.top_frame.place(x=12, y=6, width=956, height=36)
        ttk.Label(self.top_frame, text="Sistem Monitoring Tekanan Darah & Gula Darah", style="Heading.TLabel").pack(side="left")

        # --- LEFT: INPUT ---
        self.left_frame = ttk.Frame(self, padding=12)
        self.left_frame.place(x=12, y=48, width=460, height=560)
        
        ttk.Label(self.left_frame, text="Input Data Pasien", style="Heading.TLabel").pack(anchor="w", pady=(0,8))

        # Nama
        ttk.Label(self.left_frame, text="Nama (opsional):").pack(anchor="w")
        self.ent_nama = ttk.Entry(self.left_frame, width=25)
        self.ent_nama.pack(fill="x", pady=(0,8))

        # Tensi
        bp_box = ttk.LabelFrame(self.left_frame, text="Tekanan Darah (mmHg)", padding=8)
        bp_box.pack(fill="x", pady=(4,8))
        row = ttk.Frame(bp_box)
        row.pack(fill="x")
        ttk.Label(row, text="Sistol:").grid(row=0, column=0)
        self.ent_sistol = ttk.Entry(row, width=8)
        self.ent_sistol.grid(row=0, column=1, padx=6)
        ttk.Label(row, text="Diastol:").grid(row=0, column=2, padx=(8,0))
        self.ent_diastol = ttk.Entry(row, width=8)
        self.ent_diastol.grid(row=0, column=3, padx=6)

        # Gula
        glu_box = ttk.LabelFrame(self.left_frame, text="Gula Darah (mg/dL)", padding=8)
        glu_box.pack(fill="x", pady=(4,8))
        row2 = ttk.Frame(glu_box)
        row2.pack(fill="x")
        ttk.Label(row2, text="Nilai:").grid(row=0, column=0)
        self.ent_gula = ttk.Entry(row2, width=10)
        self.ent_gula.grid(row=0, column=1, padx=6)
        self.jenis_gula = tk.StringVar(value="puasa")
        ttk.Radiobutton(row2, text="Puasa", variable=self.jenis_gula, value="puasa").grid(row=0, column=2, padx=8)
        ttk.Radiobutton(row2, text="Acak", variable=self.jenis_gula, value="acak").grid(row=0, column=3, padx=8)

        # Tombol
        btn_frame = ttk.Frame(self.left_frame)
        btn_frame.pack(fill="x", pady=(10,6))
        ttk.Button(btn_frame, text="Proses & Simpan", command=self.proses_pengukuran).pack(side="left", padx=(0,6))
        ttk.Button(btn_frame, text="Bersihkan", command=self.bersihkan_input).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="Ekspor CSV", command=self.ekspor_csv).pack(side="left", padx=6)

        # Output Text
        hasil_box = ttk.LabelFrame(self.left_frame, text="Hasil Analisis & Saran Obat", padding=8)
        hasil_box.pack(fill="both", expand=True, pady=(8,0))
        
        # Kategori Labels
        row_res = ttk.Frame(hasil_box)
        row_res.pack(fill="x", pady=(0,6))
        self.lbl_kategori_bp = tk.Label(row_res, text="Tekanan: -", font=("Segoe UI", 11, "bold"), anchor="w")
        self.lbl_kategori_bp.pack(fill="x")
        self.lbl_kategori_gula = tk.Label(row_res, text="Gula: -", font=("Segoe UI", 11, "bold"), anchor="w")
        self.lbl_kategori_gula.pack(fill="x")

        # Scrollable Text
        reco_frame = ttk.Frame(hasil_box)
        reco_frame.pack(fill="both", expand=True)
        self.txt_rekomendasi = tk.Text(reco_frame, height=10, wrap="word", font=("Consolas", 9))
        self.txt_rekomendasi.pack(side="left", fill="both", expand=True)
        self.reco_scroll = ttk.Scrollbar(reco_frame, orient="vertical", command=self.txt_rekomendasi.yview)
        self.reco_scroll.pack(side="right", fill="y")
        self.txt_rekomendasi['yscrollcommand'] = self.reco_scroll.set
        
        self.txt_rekomendasi.insert("1.0", "Menunggu input data...\n")
        self.txt_rekomendasi.config(state="disabled")

        # --- RIGHT: RIWAYAT & GRAFIK ---
        self.right_frame = ttk.Frame(self, padding=12)
        self.right_frame.place(x=484, y=48, width=484, height=560)

        # Treeview (Tabel)
        cols = ("waktu", "nama", "bp", "gula", "status")
        self.tree = ttk.Treeview(self.right_frame, columns=cols, show="headings", height=10)
        self.tree.heading("waktu", text="Jam")
        self.tree.column("waktu", width=60)
        self.tree.heading("nama", text="Nama")
        self.tree.column("nama", width=100)
        self.tree.heading("bp", text="Tensi")
        self.tree.column("bp", width=60)
        self.tree.heading("gula", text="Gula")
        self.tree.column("gula", width=60)
        self.tree.heading("status", text="Status BP")
        self.tree.column("status", width=120)
        self.tree.pack(fill="x", pady=(0,6))

        # Chart Buttons
        chart_btns = ttk.Frame(self.right_frame)
        chart_btns.pack(fill="x", pady=(6,6))
        ttk.Button(chart_btns, text="Grafik BP", command=self.grafik_bp).pack(side="left", padx=6)
        ttk.Button(chart_btns, text="Grafik Gula", command=self.grafik_gula).pack(side="left", padx=6)
        ttk.Button(chart_btns, text="Hapus Data", command=self.hapus_riwayat).pack(side="left", padx=6)

        # Canvas Matplotlib
        if HAS_MATPLOTLIB:
            self.fig = plt.Figure(figsize=(5, 3), dpi=100)
            self.ax = self.fig.add_subplot(111)
            self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
            self.canvas.get_tk_widget().pack(fill="both", expand=True)
        else:
            ttk.Label(self.right_frame, text="Matplotlib tidak terinstall.").pack()

    # ==========================================
    # LOGIC TAMBAHAN: REKOMENDASI OBAT
    # ==========================================

    def _berikan_saran_obat(self, bp_kat, gula_val, jenis_gula):
        """
        Modul 2 & 4: Logika kompleks penentuan dosis obat.
        """
        saran = []
        saran.append("="*40)
        saran.append("   ⚠️ DISCLAIMER PENTING ⚠️")
        saran.append("Informasi obat di bawah adalah SIMULASI.")
        saran.append("Keputusan final & resep ada di TANGAN DOKTER")
        saran.append("atau APOTEKER di fasilitas kesehatan.")
        saran.append("="*40)
        saran.append("")

        # 1. Logika Obat Hipertensi (Amlodipine)
        saran.append(f"--- ANALISIS TEKANAN DARAH: {bp_kat} ---")
        
        if "Hipertensi Tingkat 1" in bp_kat:
            saran.append("💊 Rekomendasi Obat: Amlodipine 5 mg")
            saran.append("🕒 Aturan Pakai: 1x Sehari (Pagi atau Malam)")
            saran.append("ℹ️  Info: Untuk menurunkan tensi tahap awal.")
            
        elif "Hipertensi Tingkat 2" in bp_kat:
            if "Berat" in bp_kat:
                 saran.append("🚨 KONDISI BERAT!")
            saran.append("💊 Rekomendasi Obat: Amlodipine 10 mg")
            saran.append("🕒 Aturan Pakai: 1x Sehari")
            saran.append("ℹ️  Info: Dosis ditingkatkan karena tensi cukup tinggi.")
            
        elif "Krisis" in bp_kat:
            saran.append("🚨 BAHAYA: KRISIS HIPERTENSI")
            saran.append("❌ Jangan hanya mengandalkan obat rumahan.")
            saran.append("🚑 SEGERA KE UGD RS TERDEKAT!")
            
        elif "Normal" in bp_kat:
            saran.append("✅ Tidak perlu obat penurun darah tinggi.")
            saran.append("🏃 Pertahankan pola hidup sehat.")
            
        else: # Pra-hipertensi / Hipotensi
            saran.append("ℹ️  Belum perlu obat rutin, pantau gaya hidup.")

        saran.append("")

        # 2. Logika Obat Diabetes (Glimepiride)
        # Mapping level gula ke dosis 1mg, 2mg, 3mg, 4mg
        if gula_val is not None:
            saran.append(f"--- ANALISIS GULA DARAH ({jenis_gula.upper()}) ---")
            
            dosis_glimepiride = 0
            alasan = ""

            # Tentukan ambang batas berdasarkan Puasa vs Acak
            batas_normal = 100 if jenis_gula == "puasa" else 140
            
            # Jika Gula Normal / Rendah
            if gula_val < batas_normal:
                saran.append("✅ Gula darah dalam batas normal/rendah.")
                saran.append("ℹ️  Tidak perlu obat diabetes.")
            
            # Jika Tinggi (Diabetes) -> Hitung Dosis Bertingkat
            else:
                selisih = gula_val - batas_normal
                
                # Logika penentuan dosis (Simulasi)
                # Semakin tinggi selisih, semakin tinggi dosis
                if selisih < 30: # Sedikit di atas normal
                    dosis_glimepiride = 1
                    alasan = "Kadar gula tingkat awal/ringan."
                elif selisih < 60:
                    dosis_glimepiride = 2
                    alasan = "Kadar gula tingkat sedang."
                elif selisih < 100:
                    dosis_glimepiride = 3
                    alasan = "Kadar gula tingkat tinggi."
                else: # Sangat tinggi
                    dosis_glimepiride = 4
                    alasan = "Kadar gula sangat tinggi (Maksimal)."

                saran.append(f"📈 Level Gula: {gula_val} mg/dL")
                saran.append(f"💊 Rekomendasi Obat: Glimepiride {dosis_glimepiride} mg")
                saran.append("🕒 Aturan Pakai: 1x Sehari (Sebelum sarapan)")
                saran.append(f"ℹ️  Alasan: {alasan}")
        
        return "\n".join(saran)

    # ==========================================
    # LOGIC UTAMA (LOOP, DLL)
    # ==========================================

    def _validasi_simulasi_dowhile(self, val):
        """Modul 3: Simulasi Do-While loop untuk validasi."""
        attempt = 0
        while True: # 'Do'
            attempt += 1
            if val and val.isdigit():
                return True
            if attempt >= 1: break # Exit loop
        return False

    def bersihkan_input(self):
        self.ent_nama.delete(0, tk.END)
        self.ent_sistol.delete(0, tk.END)
        self.ent_diastol.delete(0, tk.END)
        self.ent_gula.delete(0, tk.END)
        self.jenis_gula.set("puasa")
        self.txt_rekomendasi.config(state="normal")
        self.txt_rekomendasi.delete("1.0", tk.END)
        self.txt_rekomendasi.insert("1.0", "Menunggu input data...")
        self.txt_rekomendasi.config(state="disabled")

    def proses_pengukuran(self):
        # Ambil input
        if not self._validasi_simulasi_dowhile(self.ent_sistol.get()):
            messagebox.showwarning("Error", "Sistol harus angka!")
            return

        try:
            s = int(self.ent_sistol.get())
            d = int(self.ent_diastol.get())
            nama = self.ent_nama.get().strip() or "Anonim"
            
            val_gula = self.ent_gula.get().strip()
            gula = float(val_gula) if val_gula else None
        except:
            messagebox.showerror("Error", "Pastikan input angka valid.")
            return

        # Modul 4: Pemanggilan Function Klasifikasi
        bp_kat, bp_level = klasifikasi_tekanan(s, d)
        
        if gula is not None:
            gula_kat, gula_level = klasifikasi_gula(gula, self.jenis_gula.get())
        else:
            gula_kat, gula_level = ("-", "normal")

        # GENERATE REKOMENDASI OBAT (Memanggil fungsi baru)
        teks_saran_obat = self._berikan_saran_obat(bp_kat, gula, self.jenis_gula.get())

        # Update GUI Hasil
        self._update_hasil_gui(bp_kat, bp_level, gula_kat, gula_level, s, d, gula, teks_saran_obat)

        # Simpan ke Stack (Modul 7)
        obj = Pengukuran(nama, datetime.now(), s, d, gula if gula else "-", self.jenis_gula.get(), bp_kat, gula_kat)
        self.riwayat_stack.push(obj)
        self._refresh_treeview()

    def _update_hasil_gui(self, bp_kat, bp_level, gula_kat, gula_level, s, d, gula, teks_saran):
        # Warna background label
        color_bp = "#ffcccc" if bp_level == "darurat" else "#fff4cc" if bp_level == "peringatan" else "#d4edda"
        self.lbl_kategori_bp.config(text=f"Tensi: {s}/{d} ({bp_kat})", bg=color_bp)
        
        color_gula = "#ffcccc" if gula_level == "darurat" else "#fff4cc" if gula_level == "peringatan" else "#d4edda"
        self.lbl_kategori_gula.config(text=f"Gula: {gula if gula else '-'} ({gula_kat})", bg=color_gula)

        # Isi Text Area dengan Saran Obat
        self.txt_rekomendasi.config(state="normal")
        self.txt_rekomendasi.delete("1.0", tk.END)
        self.txt_rekomendasi.insert("1.0", teks_saran)
        self.txt_rekomendasi.config(state="disabled")

    def _refresh_treeview(self):
        # Modul 3: While loop untuk clear tree
        items = self.tree.get_children()
        i = 0
        while i < len(items):
            self.tree.delete(items[i])
            i += 1
            
        # Modul 3: For loop untuk isi data dari Stack
        for p in self.riwayat_stack.get_all():
            waktu = p.waktu.strftime("%H:%M")
            self.tree.insert("", "end", values=(waktu, p.nama, f"{p.sistol}/{p.diastol}", p.gula, p.bp_kat))

    def hapus_riwayat(self):
        if messagebox.askyesno("Konfirmasi", "Hapus semua data?"):
            self.riwayat_stack.clear()
            self._refresh_treeview()
            if HAS_MATPLOTLIB:
                self.ax.clear()
                self.canvas.draw()

    def ekspor_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if path:
            try:
                with open(path, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Waktu", "Nama", "Sistol", "Diastol", "Kategori"])
                    for p in self.riwayat_stack.get_all():
                        writer.writerow([p.waktu, p.nama, p.sistol, p.diastol, p.bp_kat])
                messagebox.showinfo("Info", "Berhasil diekspor!")
            except Exception as e:
                messagebox.showerror("Gagal", str(e))

    def grafik_bp(self):
        if not HAS_MATPLOTLIB: return
        data = self.riwayat_stack.get_all()
        if not data: return
        
        times = [p.waktu.strftime("%H:%M") for p in data]
        sistol = [p.sistol for p in data]
        diastol = [p.diastol for p in data]
        
        self.ax.clear()
        self.ax.plot(times, sistol, marker="o", label="Sistol", color="red")
        self.ax.plot(times, diastol, marker="o", label="Diastol", color="blue")
        self.ax.legend()
        self.ax.set_title("Grafik Tekanan Darah")
        self.canvas.draw()

    def grafik_gula(self):
        if not HAS_MATPLOTLIB: return
        data = self.riwayat_stack.get_all()
        # List comprehension dengan filter tipe data
        valid_data = [(p.waktu.strftime("%H:%M"), p.gula) for p in data if isinstance(p.gula, (int, float))]
        
        if not valid_data: return
        times, vals = zip(*valid_data)
        
        self.ax.clear()
        self.ax.plot(times, vals, marker="s", label="Gula Darah", color="orange")
        self.ax.legend()
        self.ax.set_title("Grafik Gula Darah")
        self.canvas.draw()

if __name__ == "__main__":
    app = HealthCheckApp()
    app.mainloop()