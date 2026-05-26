# Dokumen Rencana Revamp UI/UX LaporLingkungan

Dokumen ini berisi rancangan pembaruan antarmuka pengguna (UI/UX) dan perencanaan pengembangan menggunakan kerangka kerja Scrum untuk sistem LaporLingkungan.

## 1. Sitemap & Wireframe Flow

Alur navigasi ini dirancang agar setiap role pengguna memiliki journey yang spesifik.

```mermaid
graph TD
    A[Halaman Login / Registrasi] --> B{Otorisasi Sistem}
    
    %% Flow Warga
    B -->|Role: Warga| C[Dashboard Warga]
    C --> C1[Form Laporan & Upload Foto]
    C --> C2[Detail Laporan & Timeline Status]
    C --> C3[Notifikasi & Diskusi/Chat]
    C --> C4[Papan Pengumuman Digital]

    %% Flow Pengurus
    B -->|Role: Pengurus RT/RW| D[Dashboard Rekapitulasi]
    D --> D1[Daftar Laporan Masuk]
    D --> D2[Validasi & Update Status]
    D --> D3[Diskusi/Chat dengan Pelapor]
    D --> D4[Form Buat Pengumuman]

    %% Flow Admin
    B -->|Role: Super Admin| E[Dashboard Analitik]
    E --> E1[Statistik Data Keseluruhan]
    E --> E2[Manajemen Pengguna Aktif]
```

## 2. Product Backlog Refinement (User Stories)

**Epic 1: Pengalaman Pelaporan Warga**
* **US-1.1:** Sebagai Warga, saya ingin mendaftar dan login dengan nomor rumah/identitas agar data pelapor tervalidasi sebagai warga lingkungan tersebut.
* **US-1.2:** Sebagai Warga, saya ingin mengisi form laporan yang dilengkapi kolom deskripsi dan unggah foto agar pengurus bisa melihat kondisi masalah secara visual.
* **US-1.3:** Sebagai Warga, saya ingin melihat timeline status laporan saya (Menunggu, Diproses, Selesai) agar saya tidak perlu bertanya-tanya lagi di grup WhatsApp RT.

**Epic 2: Manajemen Laporan Pengurus**
* **US-2.1:** Sebagai Pengurus, saya ingin melihat dashboard rekapitulasi jumlah laporan berdasarkan status agar saya bisa memprioritaskan masalah yang belum tertangani.
* **US-2.2:** Sebagai Pengurus, saya ingin bisa menerima (Approve) atau menolak laporan agar laporan spam tidak masuk ke antrean tindak lanjut.
* **US-2.3:** Sebagai Pengurus, saya ingin mempublikasikan pengumuman digital agar informasi penting sampai ke seluruh warga.

**Epic 3: Pemantauan Admin (Superadmin)**
* **US-3.1:** Sebagai Admin, saya ingin melihat grafik statistik laporan dan pengguna aktif agar saya bisa mengevaluasi efektivitas sistem aplikasi.

**Epic 4: Interaksi & Kategorisasi Lanjutan**
* **US-4.1:** Sebagai Warga dan Pengurus, saya ingin bisa saling berbalas komentar (chat diskusi) di dalam satu tiket laporan agar komunikasi tindak lanjut tetap fokus pada konteks.
* **US-4.2:** Sebagai Sistem, saya ingin menganalisis kata kunci pada judul laporan agar laporan otomatis masuk ke kategori "Infrastruktur" atau "Keamanan".

## 3. Sprint Planning (Alokasi 2 Iterasi)

### Sprint 1: Fondasi Inti & MVP (Minimum Viable Product)
**Fokus:** UI dasar, autentikasi, pengiriman laporan, dan validasi.
* **Design:** Wireframing & High-Fidelity Design untuk Form Pelaporan, Dashboard Warga, dan Dashboard Pengurus. Pembuatan Design System (Warna, Tipografi, Style Tombol).
* **Development:**
  * US-1.1 (Login/Register Warga & Pengurus)
  * US-1.2 (Form input Teks & Foto)
  * US-1.3 (Tampilan Status: Menunggu, Diproses, Selesai)
  * US-2.1 (Dashboard Rekap Pengurus mode List)
  * US-2.2 (Fitur Terima/Tolak dan Ubah Status)

### Sprint 2: Penyempurnaan UX & Fitur Interaktif
**Fokus:** Iterasi hasil review UI Sprint 1, notifikasi, chat, dan analitik.
* **Design:** Desain antarmuka notifikasi, gelembung chat (diskusi), dan grafik analitik untuk Admin.
* **Development:**
  * Iterasi perbaikan UI (Animasi transisi, hover state).
  * US-2.3 (Modul Pengumuman Digital)
  * US-3.1 (Dashboard Grafik Admin)
  * US-4.1 (Fitur Diskusi/Komentar pada tiket laporan)
  * US-4.2 (Auto-categorization menggunakan Regex/Logika filter infrastruktur/keamanan).

## 4. Acceptance Criteria (Kriteria Penerimaan)

### A. Fitur Pelacakan Status Laporan (Warga)
* **Skenario 1: Indikator Visual Berubah Sesuai Status**
  * *Given* Warga membuka halaman Detail Laporan miliknya.
  * *When* Pengurus telah mengubah status dari "Menunggu" menjadi "Diproses".
  * *Then* Warga harus melihat badge status berubah warna (misalnya dari Abu-abu/Kuning menjadi Biru/Oranye).
  * *And* Teks timeline harus menyorot tahapan "Sedang Diproses" dengan ikon checklist atau animasi ringan.
* **Skenario 2: Laporan Selesai Ditutup**
  * *Given* Laporan berstatus "Diproses".
  * *When* Pengurus menandai laporan "Selesai".
  * *Then* Status berubah menjadi hijau, tombol form komentar otomatis terkunci, dan sistem menampilkan timestamp penyelesaian.

### B. Dashboard Rekapitulasi Pengurus
* **Skenario 1: Tampilan Rekap Cepat (Kuantitatif)**
  * *Given* Pengurus berhasil login ke aplikasi.
  * *When* Halaman Dashboard dimuat.
  * *Then* UI harus menampilkan 3 kartu statis berukuran besar di bagian atas: "Total Laporan Masuk", "Sedang Diproses", dan "Selesai".
  * *And* Data pada kartu tersebut harus up-to-date.
* **Skenario 2: Validasi (Approve/Reject) Cepat**
  * *Given* Pengurus melihat tabel daftar laporan "Menunggu".
  * *When* Pengurus menekan tombol "Validasi" pada baris laporan tertentu.
  * *Then* Sebuah Modal (Pop-up) muncul berisi detail foto & deskripsi laporan.
  * *And* Di dalam modal terdapat tombol "Terima Laporan" dan "Tolak Laporan".
  * *And* Jika tombol "Tolak" ditekan, harus memunculkan kolom input wajib isi untuk "Alasan Penolakan".
