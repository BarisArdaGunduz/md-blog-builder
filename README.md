# Markdown-to-HTML Blog Oluşturucu

Frontmatter içeren Markdown (`.md`) dosyalarını ayrıştırıp statik HTML sayfalarına ve otomatik `index.html` ana sayfasına dönüştüren, hem **CLI** hem de **CustomTkinter GUI** desteği sunan modüler bir Python aracı.

## Öne Çıkan Özellikler

* **Sıfır Harici Bağımlılık (Çekirdek):** Frontmatter ayrıştırma (`title`, `date`, `tags`, `summary`) ve Markdown-to-HTML dönüşümü standart Python kütüphaneleriyle (`re`, `html`, `pathlib`) çalışır.
* **Çift Kullanım Desteği:** Komut satırından toplu site üretimi (`main.py`) veya arayüzden tekil dosya dönüştürme ve tarayıcı önizlemesi (`gui.py`).
* **Temiz Mimari:** Ayrıştırma/üretim mantığı (`generator/`) ile arayüz ve CLI giriş noktaları birbirinden ayrılmıştır.
* **Birim Testleri:** `unittest` tabanlı test altyapısı ile sayfa ve indeks üretimi doğrulanır.

## Proje Yapısı

```text
md-blog-builder/
├── generator/
│   ├── __init__.py
│   ├── parser.py       # Frontmatter ayrıştırma ve Markdown -> HTML dönüştürücü
│   └── builder.py      # Toplu blog üretimi ve tekil dosya render işlemleri
├── posts/
│   └── ilk-yazim.md    # Örnek Markdown yazısı
├── tests/
│   └── test_builder.py # Birim testleri
├── gui.py              # CustomTkinter tabanlı masaüstü arayüzü
├── main.py             # CLI giriş noktası
└── README.md
```

## Kurulum

Depoyu klonlayıp proje dizinine geçin:

```bash
git clone <repo-url>
cd md-blog-builder
```

Arayüzü (`gui.py`) kullanmak için `customtkinter` paketini aktif Python ortamınıza kurun:

```bash
python -m pip install customtkinter
```

## Kullanım

### 1. CLI ile Toplu Statik Site Üretimi

`posts/` klasöründeki tüm `.md` dosyalarını işleyip `dist/` altında ayrı HTML sayfaları ve `index.html` oluşturur:

```bash
python main.py
```

Özel giriş/çıkış klasörü ve site başlığı belirtmek için:

```bash
python main.py -i icerik -o cikti --title "Kişisel Blog"
```

### 2. Arayüz (GUI) ile Tekil Dosya Dönüştürme

Tek bir `.md` dosyasını seçmek, üretilen HTML kodunu incelemek ve tarayıcıda açmak için:

```bash
python gui.py
```

## Örnek Yazı Formatı

```markdown
---
title: Örnek Yazı Başlığı
date: 2026-12-14
tags: [python, markdown, html]
summary: Yazının kısa özeti.
---

# Başlık

**Kalın** ve *italik* metinler, `satır içi kod` ve listeler desteklenir.
```

## Testleri Çalıştırma

```bash
python -m unittest discover -s tests -v
```