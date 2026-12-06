# 🛠️ WERR Külliyatı İçin Otonom Araştırma, Grafik, Bilgi Grafiği ve Yayın Üretim Araçları — Master Rehber & Ajan Seçim Kılavuzu

**Belge Kodu:** `WERR-TOOLKIT-2026-V4`  
**Hazırlanma / Güncelleme Tarihi:** 24 Kasım 2026 *(V2: 28 Kasım · V3: 29 Kasım · V4: 2 Aralık 2026 — 21 Eserlik Korpus, Antigravity `citation-checker` / `run-workflow` / `paper-processing`, `werr-pi-guard` ve Canlı Yerel Ortam Denetimi Eklendi)*  
**Hedef Kitle:** WERR Araştırma Heyeti & Otonom İşleyici Ajanlar (*Antigravity, WERR-Gemma, Claude Code, Codex, Cursor*)  
**Amaç:** Mevcut **21 eserlik (215+ Lean 4 teoremi, `0 sorry`)** WERR/FNS korpusunu revize ederken (ör. *Werracle* `arXiv:2609.30719`) veya yeni yayınlar/patentler üretirken işleyicinin hangi aşamada hangi aracı seçeceğini, yerel ortamda hangilerinin hazır kurulu olduğunu ve WERR terminoloji standartlarıyla nasıl birleştireceğini tanımlayan **çalıştırılabilir (actionable) başvuru dokümanı**.

---

## 🧭 1. Ajan Karar Akışı: Hangi Aşamada Hangi Araç Seçilmeli?

Bir işleyici (agent) yeni bir yayına başlarken veya mevcut bir WERR makalesini revize ederken aşağıdaki boru hattını (*pipeline*) izlemelidir:

```mermaid
flowchart LR
    A["1. Hafıza & Bağlam\nGraphify / BrainAPI2"] --> B["2. Literatür & Boşluk\nScienceMadeReadable / ScientistTwo"]
    B --> C["3. Deney & Teorem\nWERR / Lean 4 / AI-Scientist-v2"]
    C --> D["4. Diyagram & Grafik\nPaperBanana / drawio-skill"]
    D --> E["5. 3D / İnteraktif UI\nAntigravity GenUI / Blender MCP / React Bits"]
    E --> F["6. Video & Lansman\nHyperFrames / GLM-5.4 (alphaXiv)"]
    F --> G["7. Hakem & Editör Kapısı\nDr. Hites Kriterleri / ScientistTwo Rebuttal"]
    G --> H["8. Güvenlik & Dağıtım\njev-guard / Playwright MCP / GWS CLI"]
```

### Hızlı Ajan Seçim Matrisi

| İhtiyaç / Görev | Birincil Önerilen Araç | Alternatif / Destekleyici | WERR Külliyatı Hedefi |
| :--- | :--- | :--- | :--- |
| **Tüm 21 WERR eserini & marka kurallarını ajana öğretmek** | `Graphify-Labs/graphify` *(✅ yerel kurulu)* | `Lumen-Labs/brainapi2` | Terminoloji hatalarını (`Mandelbrot`/`Tesla`/Teknokent vb.) sıfırlamak |
| **Açık bilim literatüründe hızlı semantik tarama** | `ask.sciencemadereadable.com` (API/MCP) | `Antigravity Science Plugins` (`arXiv`, `OpenAlex`, `bioRxiv`, `EuropePMC`, `PubMed`) + `K-Dense-AI` (`literature-review`) | İlgili Çalışmalar (*Related Work*) ve atıf haritası çıkarma |
| **Otonom deney ağacı, taslak orkestrasyonu & ablasyon** | `SakanaAI/AI-Scientist-v2` + `Google PaperOrchestra` (`arXiv:2604.05018`) | `Google ScientistTwo` + `K-Dense-AI/scientific-agent-skills` (`177` skill) | Çoklu hipotez testi, uçtan uca LaTeX taslak ve `citation_f1` / istatistiksel güç |
| **Metodoloji diyagramı & yayın kalitesinde istatistik grafiği** | `PaperBanana` (`llmsresearch/paperbanana`) | `matplotlib` / `svg` | Paper 1–16 metodoloji figürleri (5 ajanlık Critic döngüsü) |
| **Kod tabanından mimari şema (`.drawio` -> SVG/PDF)** | `Agents365-ai/drawio-skill` | Mermaid | `werracle`, `WERR-Gemma`, `gap-lean4-port` kod mimarisi |
| **3D fiziksel sahne / uydu / beyin görseli** | `ahujasid/mcp-for-blender` | Antigravity Generative UI | SpaceApps AegisSat Küpsat, WerrSoma 3D, kapak görselleri |
| **2 dakikalık makale anlatım / lansman videosu** | `ManimCommunity/manim` + `remotion-dev/skills` + `heygen-com/hyperframes` + `FFmpeg` *(yerel kurulu)* | `motion-canvas/motion-canvas` + `theatre-js/theatre` + `GLM-5.4` / `alphaXiv` | Teorem/matematik animasyonları (3Blue1Brown tarzı), `Three.js` kamera uçuşları ve X/LinkedIn MP4 döngüleri |
| **Eşlikçi interaktif web laboratuvarı & 2D/3D portal** | `mrdoob/three.js` (`+ postprocessing`, `webgl-noise`) + `pixijs/pixijs` + `processing/p5.js` | `matter-js` (2D fizik), `flubber` (SVG morph), `vivus` (SVG çizim), `motion`, `anime`, `react-spring`, `use-gesture`, `auto-animate`, `rive-wasm`, `lottie-web` | `werr.io`, `answerr.me`, `WerrSoma`, `AegisSat`, `WERRobotics`, `Güneş Dili`, `HF Spaces` ve hafif README GIF'leri |
| **Dergi editörü, kaynakça & hakem ikna denetimi** | `ScientistTwo` (Simüle Hakem) + `Dr. Hites` + Antigravity `citation-checker` & `run-workflow` *(✅ aktif)* | `PaperOrchestra autoraters` + `K-Dense-AI` (`peer-review`, `scholar-evaluation`) | Q1 dergi ve *Werracle* (`arXiv:2609.30719`) kaynakça/iddia/kabul denetimi |
| **Otonom ajan eylem güvenliği** | `werr-pi-guard` *(yerel repo)* + `WERR System-1 Gate` | `leepokai/jev-guard` *(opsiyonel CLI)* | `rm -rf`, prompt injection ve sızma koruması |

---

## 🔬 2. Kategori I: Otonom Bilimsel Araştırma, Literatür & Hakem İkna Sistemleri

### 2.1. Sakana AI — `AI-Scientist-v2` (*Nature*, 2026)
* **Kaynaklar:** [GitHub: `SakanaAI/AI-Scientist-v2`](https://github.com/SakanaAI/AI-Scientist-v2) • [*Nature* Makalesi (`doi:10.1038/s41586-026-10265-5`)](https://nature.com/articles/s41586-026-10265-5)
* **Ne Yapar?** İnsansız biçimde hipotez kurar, deney tasarlar, Python kodu çalıştırır, verileri analiz eder ve LaTeX formatında tam makale üretir. v1'den farklı olarak doğrusal değil **BFTS (Best-First Tree Search)** ajan ağacı kullanarak başarısız deney dallarından geri döner (*backtracking*) ve paralel deney kolları yürütür. ICLR atölyesinde hakem incelemesinden geçen ilk tam otonom AI makalelerinden birini üretmiştir (maliyet: makale başı ~$25).
* **Kritik Bulgu (2026 Gerçeği):** ICLR 2026'ya gelen 75.000+ hakem raporunun %21'inin tamamen AI, yarısından fazlasının AI destekli olduğu tespit edilmiştir. Yani artık makaleleri önce makinelerin okuyup puanladığı bir çağdayız.
* **WERR İçin Kullanımı:**
  * Mevcut bir hipotezin (örn. *4-Pillar Sieve* veya *OEV Bertrand marj analizi*) alternatif deney dallarını paralel koşturup ablasyon (*ablation*) tablosunu otomatik üretmek.
  * **Dikkat / Sınır:** WERR'in **Epistemik Sınır Protokolü** gereği AI-Scientist-v2'nin ürettiği her sayısal veya cebirsel iddia doğrudan yayınlanmamalı; mutlaka `Lean 4 (0 sorry)` veya `Python deterministik oracle` kapısından geçirilmelidir.

### 2.2. Google — `ScientistTwo` (`arXiv:2609.19644`)
* **Kaynaklar:** [`arXiv:2609.19644`](https://arxiv.org/abs/2609.19644) • [Proje Sitesi (`scientist-two.github.io`)](https://scientist-two.github.io/)
* **Ne Yapar?** Google Cloud AI Research & Univ. of Waterloo tarafından geliştirilen çoklu ajan (*Multi-Agent*) otonom araştırma çerçevesi. Literatürden *baseline* çıkarır, yenilikçi hipotez üretir, kod ve ablasyon deneyleri yapar ve **kapalı döngü simüle hakem-çürütme motoru (simulated peer-review rebuttal engine)** ile makale gönderilmeden önce kendi kendisini sertçe eleştirir. NeurIPS/ICML/ICLR kalitesindeki 86 görevde insan modellerini %25.2 oranında geçmiştir.
* **WERR İçin Kullanımı:**
  * Bir WERR makalesini (ör. Paper 9 *WerreduR* veya Paper 16 *Deniz Sibernetiği*) hakemli dergiye yüklemeden önce **"Acımasız Hakem Simülasyonu"** çalıştırmak. Hakemlerin itiraz edebileceği tüm zayıf halkaları yayın öncesi kapatmak.

### 2.3. Science Made Readable (`ask.sciencemadereadable.com`)
* **Kaynak:** [`https://ask.sciencemadereadable.com`](https://ask.sciencemadereadable.com)
* **Ne Yapar?** OpenAlex tabanlı yüz milyonlarca akademik yayını tarayan açık arama platformu. Doğal dille semantik arama, kesin boolean arama, **"The Map of Science"** (bilimsel alanların topografik benzerlik haritası), açık erişimli makaleleri sadeleştirilmiş dile çevirme ve hesap gerektirmeyen **açık Arama API / MCP sunucusu** sunar.
* **WERR İçin Kullanımı:**
  * Yeni bir yayın açarken ajana MCP/API üzerinden ilgili literatürü taratmak ve WERR makalesinin *The Map of Science* üzerinde hangi boşluğa (*research gap*) oturduğunu kanıtlamak.
  * Makalenin "Halka Anlatım" (*Layman's Summary* / Basın Bülteni) özetlerini üretirken referans almak.

### 2.4. Editörü ve Hakemi İkna Etme Sanatı (Dr. Ronald A. Hites, 2021)
* **Kaynak:** [*Science of the Total Environment* (`S0048969721043163`)](https://www.sciencedirect.com/science/article/abs/pii/S0048969721043163) — *"How to convince an editor to accept your paper quickly"*
* **Ne Yapar?** Bir makalenin bilimsel değerinden bağımsız olarak editör masasında ilk 5 dakikada elenmesini (*desk rejection*) önleyen stratejik sunum ilkelerini verir:
  1. **Başlık & Özet (Abstract) Vurgusu:** Editör önce başlık, özet ve sonuca bakar; yenilik (*novelty*) ve alan kapsamı (*scope*) ilk 3 cümlede net değilse reddeder.
  2. **Kapak Mektubu (Cover Letter) Mühendisliği:** Makalenin derginin okuyucu kitlesine neden acil katkı sunduğunu 3 maddede net kanıtlamak.
  3. **Görsel Kalite & Hızlı Okunabilirlik:** Tablo ve figür altyazılarının (*captions*) tek başına makalenin hikayesini anlatması.
  4. **Hakem Yanıt Disiplini (*Response to Reviewers*):** Savunmacı değil yapıcı, her yoruma satır-satır kanıtlı yanıt vermek.
* **WERR İçin Kullanımı:** Özellikle Paper 15 (SSRN kısa format filtresi deneyimi) ve Paper 9 (*WerreduR* Q1 Elsevier *CAEAI* hedefi) için **Editör Ön-Kontrol Listesi (Desk-Reject Kalkanı)** olarak uygulanmalıdır.

### 2.5. `K-Dense-AI/scientific-agent-skills` — 177 Doğrulanmış Bilimsel Beceri & 100+ Veritabanı
* **Kaynak:** [GitHub: `K-Dense-AI/scientific-agent-skills`](https://github.com/K-Dense-AI/scientific-agent-skills) *(Antigravity / Open Agent Skills standardıyla doğrudan uyumlu; 58.7K+ yıldız)*
* **Ne Yapar?** Ajanlara doğrudan akademik yayın, istatistik, görselleştirme ve alan-spesifik analiz kabiliyeti kazandıran **177 hazır ve doğrulanmış bilimsel skill** + **100+ bilimsel veritabanı** bağlantısı sunar.
* **WERR İçin Öne Çıkan Çekirdek Beceriler:**
  * **Yayın & Hakemlik:** `scientific-writing`, `peer-review`, `scholar-evaluation`, `literature-review`, `paper-lookup`, `latex-posters`
  * **İstatistik & Görselleştirme:** `scientific-visualization`, `matplotlib`, `statistical-analysis`, `statistical-power`, `statsmodels`, `markdown-mermaid-writing`
  * **Nöromorfik & Biyo-Sentetik Hat (`WerrSoma` / Konnektom):** `neurokit2`, `neuropixels-analysis`, `biopython`, `scikit-bio`
* **Kurulum / Entegrasyon:** Antigravity `.agent/skills` veya plugin sistemi üzerinden tek komutla veya ihtiyaç duyulan beceriler seçilerek doğrudan çalışma alanına eklenebilir.

### 2.6. Google Research — `PaperOrchestra` (`arXiv:2604.05018`)
* **Kaynaklar:** [GitHub: `google-research/paper-orchestra`](https://github.com/google-research/paper-orchestra) • [`arXiv:2604.05018`](https://arxiv.org/abs/2604.05018)
* **Ne Yapar?** Ham deney kayıtlarından uçtan uca LaTeX makale taslağı ve değerlendirme üreten **5 ajanlık orkestra** (`Outline`, `LiteratureReview`, `SectionWriting`, `ContentRefinement`, `Plotting`) + **3 otomatik hakem puanlayıcı (`autoraters`)** (`agent_review`, `citation_f1`, `sxs_paper_quality`) içerir. (`GEMINI_API_KEY` / `OPENAI_API_KEY` / `SEMANTIC_SCHOLAR_API_KEY` ile çalışır.)
* **WERR İçin Kullanımı:** Gelecek makalelerimiz ve sıradaki `v2` / Q1 yayın revizyonlarımızda taslak iskelet kurma, atıf tutarlılığı (`citation_f1`) ve yan yana kalite kıyaslaması (`sxs_paper_quality`) için kullanılır; her bilimsel/sayısal iddia mutlaka `Lean 4 (0 sorry)` ve yerel deterministik testlerimizden geçirilerek mühürlenir.

### 2.7. Antigravity Yerleşik Bilim Eklentileri & İş Akışı Araçları (`scientific-literature`, `structural-biology`, `genomics`, `chemistry`)
* **Kurulu Durum:** Doğrudan Antigravity ortamımızda aktif yüklü (`~/.gemini/config/plugins/` ve built-in).
* **Öne Çıkan Araçlar:**
  * **Literatür & Kaynakça Denetimi:** `literature-search-arxiv`, `literature-search-openalex`, `literature-search-biorxiv`, `literature-search-europepmc`, `pubmed-database`, `paper-finder`, `paper-processing`, **`citation-checker` + `citation-check-viewer`** (kaynakça DOI/arXiv doğrulama ve iddia-kanıt PDF eşleme), **`dataset-curator` + `curated-dataset-viewer`**.
  * **Çoklu Ajan & Alan Araçları:** `run-workflow` (paralel 3-hakemli *ScientistTwo* simülasyonu için Python orkestratörü), `uniprot-database`, `pdb-database`, `biomolecular-structure-viewer`, `pymol`, `rdkit-general`.
* **WERR İçin Kullanımı:** *Related Work* ve kaynakça doğrulamaları (`citation-checker`), *Werracle* / *FNS* PDF ayrıştırma (`paper-processing`), *WerrSoma* biyolojik/nöro analizleri ve paralel 3-hakemli ön inceleme orkestrasyonları (`run-workflow`) için sıfır kurulumla doğrudan kullanılır.

### 2.8. Canlı Yerel Ortam Hazırlık Özeti (2 Aralık 2026 Doğrulaması)
* **✅ Yerel Kurulu & Hazır:** `ffmpeg.exe`, `lean.exe`, `lake.exe`, `graphify.exe`, `uv.exe`, `node.exe`, `npm.cmd`, `git.exe`; Python paketleri (`numpy`, `scipy`, `matplotlib`, `PIL`, `playwright`, `huggingface_hub`, `sympy`); Antigravity bilim/denetim eklentileri (`citation-checker`, `paper-processing`, `literature-search-*`, `run-workflow`, `generative_ui`).
* **⚠️ Yerel PATH'te Yok (İhtiyaç Anında / Bulut):** `pdflatex`/`xelatex`/`lualatex` (LaTeX derleme için `tectonic`/Docker veya Overleaf kullanılır), `manim` (`uv`/`pip` ile kurulabilir), `jev-guard` (`werr-pi-guard` yerel reposu aktif), `networkx`.

---

## 🎨 3. Kategori II: Akademik İllüstrasyon, Diyagram ve Mimari Şema Motorları

### 3.1. Google & Peking Univ. — `PaperBanana` (`arXiv:2601.23265`)
* **Kaynaklar:** [`arXiv:2601.23265v1`](https://arxiv.org/pdf/2601.23265v1) • [Resmi Repo (`dwzhu-pku/PaperBanana`)](https://github.com/dwzhu-pku/PaperBanana) • [Gelişmiş MCP & Studio (`llmsresearch/paperbanana`)](https://github.com/llmsresearch/paperbanana) • [Proje Sitesi](https://dwzhu-pku.github.io/PaperBanana/)
* **Ne Yapar?** Metodoloji metinlerini ve verileri doğrudan NeurIPS/ICLR/Nature kalitesinde yayın figürlerine dönüştüren 5 ajanlık çerçevedir (`PaperBananaBench` ile 292 test vakasında doğrulanmıştır):
  1. **Retriever Agent:** Referans havuzundan ($\mathcal{R}$) benzer en iyi diyagram stillerini çeker.
  2. **Planner Agent:** Kaynak metinden ($S$) ve iletişim niyetinden ($C$) yapısal yerleşim planı ($P$) çıkarır.
  3. **Stylist Agent:** Akademik estetik kurallarına ($\mathcal{G}$) göre renk paleti, ikonografi ve tipografiyi optimize eder ($P^*$).
  4. **Visualizer Agent:** Görüntü/vektör/kod üretir ($I_t$).
  5. **Critic Agent ($T=3$ döngü):** Üretilen görseli kaynak metinle karşılaştırarak olgusal doğrulama (*Factual Verification*) yapar, yazım/ok hatası varsa geri besler ($P_{t+1}$).
* **Çıktı Türleri:** Metodoloji Akış Diyagramları (*Methodology Diagrams*) ve İstatistiksel Grafikler (*Statistical Plots*).
* **WERR İçin Kullanımı:**
  * Paper 16 (*Holomorphic Collatz & Maritime Cybernetics*), WERR-Gemma (*Dual-Process SWE*), 4-Pillar Algebraic Sieve ve CubeSat Detumbling makalelerinin **Figure 1 (Genel Mimari)** şemalarını elle çizmek yerine `llmsresearch/paperbanana` MCP sunucusu üzerinden üretmek!

### 3.2. `Agents365-ai/drawio-skill` — Kod Tabanından Mimari Diyagram
* **Kaynak:** [GitHub: `Agents365-ai/drawio-skill`](https://github.com/Agents365-ai/drawio-skill)
* **Ne Yapar?** Doğal dilden veya doğrudan kaynak kodlardan (**Python, Go, Rust, Terraform, Kubernetes, docker-compose, SQL, OpenAPI**) 11 hazır şablonla (ERD, UML, Flowchart, Mimari) ızgara hizalı, **düzenlenebilir `.drawio` dosyaları** üretir ve bunları **PNG, SVG, PDF, JPG** olarak dışa aktarır.
* **WERR İçin Kullanımı:**
  * Düz PNG yerine sonradan elle üzerinde oynanabilecek **vektörel ve düzenlenebilir** diyagram gerektiğinde (ör. `werracle_l1_morpho` router mimarisi, `answerr.me` mikroservisleri, `gap-lean4-port` modül bağımlılık ağacı veya TÜRKPATENT tarifname şekilleri) doğrudan kod klasörü verilerek çalıştırılır.

---

## 🎬 4. Kategori III: Etkileşimli Görselleştirme, 3D Sahne, UI ve Video Üretim Yığını

### 4.1. `Google Antigravity` — Etkileşimli Generative UI Artefaktları
* **Kaynak:** [Blog: Visualizing with the help of Antigravity](https://antigravity.google/blog/visualizing-with-the-help-of-antigravity)
* **Ne Yapar?** Statik Markdown veya Mermaid'in yetmediği yerde doğrudan sohbet panelinde veya yan pencerede çalışan **etkileşimli HTML/JS/3D simülasyonlar ve dinamik veri görselleştirmeleri** üretir.
* **WERR İçin Kullanımı:**
  * Yayınların interaktif laboratuvarlarını (`demos/interactive_lab.html`, `WerrSoma` konnektom görselleştirmesi, $\mathbb{Z}/9\mathbb{Z}$ modüler rezonans simülatörü, CubeSat Koenigs detumbling simülasyonu) sıfırdan prototiplemek ve test etmek.

### 4.2. `GLM-5.4` & `alphaXiv` — 2 Dakikalık 3Blue1Brown Tarzı Makale Videoları
* **Kaynaklar:** [`alphaxiv.org/abs/2611.17334`](https://www.alphaxiv.org/abs/2611.17334) • [Z.ai `GLM-5.4` Loop Transformer](https://z.ai)
* **Ne Yapar?** `alphaXiv` platformu (Opus 5.5 ve Z.ai'nin 28 katmanı döngüsel çalıştıran *Loop Transformer* mimarili **GLM-5.4** modeliyle) arXiv makalelerini 2 dakikalık **3Blue1Brown tarzı matematiksel animasyon/açıklama videolarına** dönüştürür. GLM-5.4 ayrıca GLSL shader'ları, FreeCAD 3D modelleri ve karmaşık görsel kodları üretebilmektedir.
* **WERR İçin Kullanımı:**
  * Soyut matematiksel yayınlarımızı (Paper 10 Schönhage, Paper 12 Niemeier $A_8^3$, Paper 13 GDT, Paper 16 Holomorfik Collatz) X/LinkedIn ve akademi dünyasına tanıtırken teknik bariyeri düşüren 2 dakikalık görsel özet (*primer*) videoları olarak kullanmak.

### 4.3. `heygen-com/hyperframes` — HTML Yazarak Video Üretimi
* **Kaynak:** [GitHub: `heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes)
* **Kurulum:** `claude plugin marketplace add heygen-com/hyperframes && claude plugin install hyperframes@hyperframes`
* **Ne Yapar?** HeyGen tarafından ajanlar için geliştirilen açık kaynaklı video motoru. HTML/CSS/JS yazarak doğrudan kare-kare düzenlenebilir **lansman, demo ve açıklayıcı MP4 videolar** üretir; hatta mevcut bir referans videoyu HTML koduna çevirip yeniden düzenleyebilir.
* **WERR İçin Kullanımı:**
  * **NASA Space Apps 2026 (`AEGISSAT-SIMULATOR`)** 30 saniyelik jüri videosu, **Hermes Hackathon** demoları ve yeni yayın lansmanları için kod tabanlı, tekrarlanabilir ve sıfır kurgu zahmetli tanıtım filmleri üretmek.

### 4.4. `ahujasid/mcp-for-blender` — Doğal Dille 3D Sahne & Hero Shot
* **Kaynak:** [GitHub: `ahujasid/mcp-for-blender`](https://github.com/ahujasid/mcp-for-blender)
* **Ne Yapar?** Ajanı MCP üzerinden **Blender**'a bağlar. Doğal dille sahne tarif edildiğinde 3D modelleme, materyal/ışıklandırma, animasyon ve render alır.
* **WERR İçin Kullanımı:**
  * **CubeSat / KÜPSAT-01 / AegisSat** patlatılmış 3D montaj ve yörünge render'ları, **WerrSoma** 3D nöromorfik ağ görselleri ve dergi kapak görselleri (*journal cover art*) üretmek.

### 4.5. Tasarımdan Koda Ön-Yüz Yığını (`Figma-Context-MCP` + `Penpot MCP` + `React Bits`)
* **Kaynaklar:**
  * [`GLips/Figma-Context-MCP`](https://github.com/GLips/Figma-Context-MCP) — Figma dosyasını doğrudan ajana vererek ekran görüntüsü yapıştırmadan tek seferde temiz kod üretir.
  * [`penpot/penpot`](https://github.com/penpot/penpot) — Ücretsiz, açık kaynaklı Figma alternatifi; yerleşik MCP sunucusuyla ajan tasarımları okuyup düzenleyebilir.
  * [`DavidHDev/react-bits`](https://github.com/DavidHDev/react-bits) — Ücretsiz, yüksek kaliteli animasyonlu React/Next.js bileşen kütüphanesi (shader arka planlar, mikro etkileşimler, modern kartlar).
* **Tasarım Kalitesi & Son Rötuş (Anti-AI-Slop):**
  * [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable) — Arayüz, kart ve sahne kareleri üzerinde görsel kalite/tasarım denetimi ve son rötuş (*polish*) katmanı (`werr.io`, `corpus.html`, `answerr.me` ve video kareleri için).
* **WERR İçin Kullanımı:** `werr.io`, `werracle.io`, `radar.werracle.com` ve makale web portallarının tasarım kalitesini ("AI slop" görüntüsünden kurtarıp üst düzey ajans kalitesine) çıkarmak.

### 4.6. Kodlanabilir Matematiksel Animasyon & Ajan Video Motorları (`Manim`, `Remotion Skills`, `Motion Canvas`, `gifenc`)
* **Kaynaklar:**
  * [`ManimCommunity/manim`](https://github.com/ManimCommunity/manim) — 3Blue1Brown'un resmi Python matematiksel animasyon motoru (denklem dönüşümleri, vektör alanları, topoloji/kafes görselleştirme).
  * [`remotion-dev/skills`](https://github.com/remotion-dev/skills) — Kodlama ajanları için resmi Remotion beceri paketi; React/TypeScript ile programatik 1080p60 MP4 lansman ve explainer videoları üretir.
  * [`motion-canvas/motion-canvas`](https://github.com/motion-canvas/motion-canvas) — TypeScript generator'larıyla adım adım algoritma, veri akışı ve durum makinesi (*state machine*) animasyonları üretir.
  * [`mattdesl/gifenc`](https://github.com/mattdesl/gifenc) — Sıfır şişkinlikli, ultra hızlı JavaScript GIF kodlayıcı (GitHub README ve X döngüleri için yüksek kaliteli küçük GIF'ler).
* **WERR İçin Kullanımı:**
  * `Manim`: Paper 10 (Schönhage), Paper 12 (Niemeier $A_8^3$), Paper 13 (GDT), Paper 16 (Holomorfik Collatz) ve FNS ($\partial\mathcal{M}$) teorem/ispat videoları.
  * `Remotion Skills` + `Motion Canvas`: Algoritma akışları ve lansman videoları; `gifenc`: `demos/` ve README döngüleri.

### 4.7. İnteraktif 2D/3D Web, Shader, Fizik & Motion Studio Yığını (21 Araçlı Tam Harita)
* **3D WebGL/WebGPU, Shader & Görsel Keyframing:**
  * [`mrdoob/three.js`](https://github.com/mrdoob/three.js) *(119.7K ⭐ · MIT · birincil 3D motorumuz)* — *WerrSoma* 158K konnektom ve *AegisSat* yörünge sahneleri.
  * [`pmndrs/react-three-fiber`](https://github.com/pmndrs/react-three-fiber) *(MIT)* — React bileşenleriyle deklaratif `Three.js` 3D sahneleri (`postprocessing`, `react-spring` ve `use-gesture` ile doğrudan bütünleşik).
  * [`Alchemist0823/three.quarks`](https://github.com/Alchemist0823/three.quarks) *(MIT)* — `Three.js` için GPU hızlandırmalı parçacık/VFX motoru (*WerrSoma* ateşlenen nöron kıvılcımları, *OED* Cauchy sıçramaları, *AegisSat* itki izleri).
  * [`pmndrs/postprocessing`](https://github.com/pmndrs/postprocessing) *(3.0K ⭐ · Zlib)* & [`pmndrs/react-postprocessing`](https://github.com/pmndrs/react-postprocessing) — `Three.js` / R3F üzerine yüksek performanslı bloom, alan derinliği, kromatik sapma ve sinematik ışık efektleri.
  * [`PavelDoGreat/WebGL-Fluid-Simulation`](https://github.com/PavelDoGreat/WebGL-Fluid-Simulation) *(MIT)* — GPU Navier-Stokes akışkan/enerji simülasyonu (*WERR* dalga-hata alanları, *OED* yörünge akışı ve *WerrAileronControls* aerodinamik görselleri için).
  * [`stegu/webgl-noise`](https://github.com/stegu/webgl-noise) *(605 ⭐ · MIT)* — Saf GLSL prosedürel Simplex/Perlin gürültü shader'ları (*werr.io* ve `HF Spaces` için sıfır-ağırlıklı prosedürel doku/alan üretimi).
  * [`theatre-js/theatre`](https://github.com/theatre-js/theatre) *(13.2K ⭐ · Apache-2.0)* — `Three.js` ve DOM sahneleri için görsel zaman çizelgesi (*keyframe*) ve kamera uçuşu editörü.
  * Alternatif ağır/native 3D: [`BabylonJS/Babylon.js`](https://github.com/BabylonJS/Babylon.js), [`lume/lume`](https://github.com/lume/lume), [`godotengine/godot`](https://github.com/godotengine/godot).
* **2D Parçacık, Üretken Matematik & 2D Fizik Motorları:**
  * [`pixijs/pixijs`](https://github.com/pixijs/pixijs) *(48.9K ⭐ · MIT)* — Ultra hızlı 2D WebGL/WebGPU parçacık ve sprite motoru (10K–100K $\partial\mathcal{M}$ parçacık alanı ve *OED* yörünge bulutları).
  * [`processing/p5.js`](https://github.com/processing/p5.js) *(24.5K ⭐ · LGPL-2.1)* — Hızlı üretken matematik, kaotik çekici (*attractor*) ve etkileşimli `HF Space` / `demos/` deney çizimleri.
  * [`liabru/matter-js`](https://github.com/liabru/matter-js) *(18.7K ⭐ · MIT)* — Tarayıcıda 2D katı-cisim fizik motoru (`WERRobotics`, `jumper-werr-reflex`, `0.00 KB` refleks arena demoları).
  * [`jonobr1/two.js`](https://github.com/jonobr1/two.js), [`konvajs/konva`](https://github.com/konvajs/konva), [`drawcall/Proton`](https://github.com/drawcall/Proton) — Hafif SVG/Canvas sahne ve parçacık yardımcıları.
* **SVG Dönüşüm (Morphing), Çizim & Vektör Runtime'ları:**
  * [`veltman/flubber`](https://github.com/veltman/flubber) *(7.0K ⭐ · MIT)* — Keyfi iki SVG yolu arasında pürüzsüz şekil dönüşümü (*Güneş Dili* glifleri, örnekleme açıklıkları ve topolojik dönüşümler).
  * [`maxwellito/vivus`](https://github.com/maxwellito/vivus) *(15.5K ⭐ · MIT)* — Bağımlılıksız SVG kontur/çizgi animasyonu (patent diyagramları, devre şemaları, `Werracle` ispat ağacı açılışları).
  * [`airbnb/lottie-web`](https://github.com/airbnb/lottie-web) *(32.7K ⭐ · MIT)* & [`rive-app/rive-wasm`](https://github.com/rive-app/rive-wasm) *(1.0K ⭐ · MIT)* — JSON vektör animasyonları (`lottie-web`) ve durum makineli (*state-machine*) etkileşimli 2D/3D vektör runtime (`rive-wasm`).
* **UI Hareketi, Yay Fiziği, Zaman Çizelgesi & Bilimsel HUD Kontrolleri:**
  * [`greensock/GSAP`](https://github.com/greensock/GSAP) — Endüstri standardı zaman çizelgesi koreografisi, kinetik tipografi ve sinematik HTML/HyperFrames geçişleri.
  * [`juliangarnier/anime`](https://github.com/juliangarnier/anime) (`Anime.js`, *75.2K ⭐ · MIT*) & [`motiondivision/motion`](https://github.com/motiondivision/motion) (`Motion`, *35.8K ⭐ · MIT*) — Birincil DOM/React/SVG koreografi ve *stagger* motorlarımız.
  * [`cocopon/tweakpane`](https://github.com/cocopon/tweakpane) *(MIT)* — Canlı laboratuvarlar (`demos/`, *WerrSoma*, *AegisSat*) için minimalist bilimsel parametre sürgü ve telemetri kontrol paneli.
  * [`pmndrs/react-spring`](https://github.com/pmndrs/react-spring) *(29.4K ⭐ · MIT)* & [`pmndrs/use-gesture`](https://github.com/pmndrs/use-gesture) *(9.6K ⭐ · MIT)* — React portallarında (`answerr.me`, `werracle.io`, `HF Space`) yay fiziği ve sürükle/yakınlaştır (*drag/pinch*) etkileşimleri.
  * [`formkit/auto-animate`](https://github.com/formkit/auto-animate) *(14.0K ⭐ · MIT)* — Sıfır konfigürasyonlu otomatik liste/tablo/kart geçiş animasyonları (`radar.werracle.com`).
  * **AI Düşünme & Yükleme Göstergeleri:** [`GriffinJohnston/ldrs`](https://github.com/GriffinJohnston/ldrs) *(2.2K ⭐ · MIT)*, [`n3r4zzurr0/svg-spinners`](https://github.com/n3r4zzurr0/svg-spinners) *(7.0K ⭐ · MIT)* ve [`Schoolees/thinking-orbs`](https://github.com/Schoolees/thinking-orbs) *(20 ⭐ · MIT — deneysel/opsiyonel referans)* (`answerr.me` System-1/System-2 düşünme & Lean 4 doğrulama bekleme durumları).
* **Yerel Video Kodlama, Kurgu & Döngü Hattı (`FFmpeg` + `OpenCut`):**
  * [`FFmpeg/FFmpeg`](https://github.com/FFmpeg/FFmpeg) *(68.4K ⭐ · **YEREL KURULU:** `ffmpeg.exe`)* & [`ffmpegwasm/ffmpeg.wasm`](https://github.com/ffmpegwasm/ffmpeg.wasm) *(MIT)* — `Manim`, `HyperFrames`, `Motion Canvas`, `Remotion` ve `Three.js` çıktılarını `1080p60` / `H.264 yuv420p` MP4 döngülerine dönüştüren yerel motor (`FFmpeg`) ve doğrudan tarayıcı laboratuvarlarından sunucusuz MP4 dışa aktaran WebAssembly katmanı (`ffmpeg.wasm`).
  * [`OpenCut-app/OpenCut`](https://github.com/OpenCut-app/OpenCut) *(Açık kaynak video editörü)* — Kod tabanlı `FFmpeg`/`HyperFrames` çıktılarında hızlı kesme, altyazı ve ses senkronu gerektiğinde kullanılacak ücretsiz tarayıcı/yerel kurgu aracı.
  * *Not (Üretken AI Video Modelleri):* `Lightricks/LTX-Video`, `Wan-Video/Wan2.1` ve `alchaincyf/huashu-art-motion` gibi modeller yüksek VRAM ister ve deterministik değildir; **bilimsel/matematiksel ispat videolarında kullanılmaz** (yalnızca opsiyonel sanatsal konsept/B-roll için).

### 4.8. Tek-Tip Video Tuzağından Kaçış: Görsel Dil & Metafor Seçim İlkesi *(İlham Rehberi)*
* **Temel İlke:** Sabit *"koyu arka plan + 2D grafik + metin kutusu"* şablonu gibi **tek bir 3D şablona da kilitlenilmez**. Her yayının bilimsel doğasına göre farklı bir görsel metafor seçilir; amaç ilk **3 saniyede** izleyiciyi metinle değil **hareket, derinlik ve fiziksel/geometrik sezgiyle** durdurmaktır:
  * **Canlı Işıldayan Çekirdek & Sinyal Akışı** *(örn. FNS, OED, WerrSoma)*: Ortada nefes alan 3D cam/organik çekirdek (`Three.js` + `Bloom`), soldan gelen ışıklı Bezier veri hatları, sağda canlı ısı haritası/telemetri.
  * **Fiziksel / Mekanik Diorama & Kamera Geçişi** *(örn. 1969 XOR, MCU, AegisSat, Werracle)*: Somut mekanik/optik metafor (düz mekanizmanın takılması → eğri merceğin ışığı kırması veya modüller arası hızlı `GSAP` *whip-pan* kamera geçişleri).
  * **Akışkan / Dalga-Alanı Shader Kancası** *(örn. WERR, WerrAileronControls, Collatz)*: `WebGL-Fluid-Simulation` veya `webgl-noise` üzerinde akan dalga/enerji alanı + kinetik tipografi.
  * **Saf Matematik & İspat Dönüşümü** *(örn. GDT, GAP Lean 4, Schönhage, Niemeier)*: `Manim` / `Motion Canvas` ile denklemlerin ve kafeslerin adım adım geometrik dönüşümü.
* **Uygulama İpucu:** Yukarıdaki yaklaşımlar kural değil **ilham paletidir**; `Playwright (Chromium WebGL) + FFmpeg (+ 53-TET ses)` hattıyla ek ağır kurulum gerekmeden yerel ortamda deterministik olarak üretilebilir.

---

## 🧠 5. Kategori IV: Bilgi Grafiği (Knowledge Graph) & Graph RAG Motorları

Bu kategori, **21 eserlik (215+ Lean 4 teoremi) ve 3 patentlik dev WERR külliyatını** çalışan ajanın unutmaması, halüsinasyon görmemesi ve kavramlar arası gizli bağlantıları keşfetmesi için hayati önem taşır.

### 5.1. `Graphify-Labs/graphify` — Klasörden Bilgi Grafiğine (134K+ ⭐, YC)
* **Kaynak:** [GitHub: `Graphify-Labs/graphify`](https://github.com/Graphify-Labs/graphify)
* **Kurulum & Kullanım:**
  ```bash
  uv tool install graphifyy
  graphify install
  # Ajan içinde çalıştırma:
  /graphify .
  ```
* **Ne Yapar?** Bir klasördeki tüm kodları (tree-sitter deterministik AST ayrıştırma ile), PDF makaleleri, Markdown dokümanları, marka kılavuzlarını ve görselleri saniyeler içinde yerel, sorgulanabilir bir **Bilgi Grafiğine (Knowledge Graph)** dönüştürür. Ajan dosya dosya `grep` atıp bağlam penceresini şişirmek yerine doğrudan grafik üzerinden ilişki sorgular.
* **WERR İçin Kullanımı (ÇOK KRİTİK):**
  * **Marka & Terminoloji Muhafızı:** `docs/WERR_TERMINOLOJI_STANDARDIZASYON_RAPORU_ZERRIN_DAGLI.md`, `CITATION.cff`, `SharedTerminologyGuide.md` ve 21 eseri `/graphify .` ile grafiğe dönüştürdüğümüzde; ajan yeni bir yayın yazarken Concept DOI'leri, patent numaralarını (`TR 2026/016285`, `016633`, `020266`), teknokent adını (`Cukurova University Technopark`) ve afiliasyonları **asla karıştırmaz ve uydurmaz**.

### 5.2. `Lumen-Labs/brainapi2` — Kalıcı Ajan Hafızası & Graph-Native Motor
* **Kaynak:** [GitHub: `Lumen-Labs/brainapi2`](https://github.com/Lumen-Labs/brainapi2)
* **Ne Yapar?** Ham metin ve belgeleri varlıklar (*entities*), ilişkiler, olaylar ve vektörlerden oluşan grafik-doğal bir bilgi tabanına çevirir. MCP sunucusu ile kalıcı ajan hafızası ve yeniden sıralamalı (*reranker*) arama sağlar.
* **WERR İçin Kullanımı:** Uzun soluklu çoklu-ajan projelerinde (ör. GAP Faz 3 $\to$ Faz 4 geçişi veya SpaceApps/Kaggle sprintleri) kalıcı kurumsal hafıza katmanı olarak kullanılabilir.

### 5.3. `rahulnyk/knowledge_graph` & `robert-mcdermott/ai-knowledge-graph`
* **Kaynaklar:** [`rahulnyk/knowledge_graph`](https://github.com/rahulnyk/knowledge_graph) • [`robert-mcdermott/ai-knowledge-graph`](https://github.com/robert-mcdermott/ai-knowledge-graph)
* **Ne Yaparlar?**
  * `rahulnyk/knowledge_graph`: PDF ve metin korpuslarından kavram ağları ve topluluk tespitli (*community detection*) Graph RAG Q&A sistemleri kurar.
  * `ai-knowledge-graph`: Uzun dokümanları otomatik parçalayıp varlık isimlerini standardize ederek **Subject–Predicate–Object (SPO)** üçlüleri çıkarır ve PyVis ile etkileşimli HTML grafik panoları üretir. (Yerel Ollama modelleriyle de çalışır).
* **WERR İçin Kullanımı:** Paper 1'den Paper 16'ya tüm WERR kavramlarının (örn. $\mathbb{Z}/9\mathbb{Z} \leftrightarrow$ Niemeier $A_8^3 \leftrightarrow$ Koenigs $\mu=0.75 \leftrightarrow$ Werracle) **etkileşimli konsept haritasını** çıkarıp portala (`corpus.html`) koymak.

---

## 🛡️ 6. Kategori V: Ajan Güvenlik Kapısı & Operasyonel Otomasyon

### 6.1. `werr-pi-guard` & `leepokai/jev-guard` — Ajan Eylem Güvenlik Duvarı
* **Kaynaklar:** Yerel Repo (`pCwOrM/werr-pi-guard`) • [GitHub: `leepokai/jev-guard`](https://github.com/leepokai/jev-guard) *(opsiyonel CLI: `npm i -g jev-guard`)*
* **Ne Yapar?** Otonom ajanların (Antigravity, Claude Code, Cursor, Codex) her terminal/araç çağrısını çalışmadan önce risk puanından geçirir; `rm -rf` gibi yıkıcı komutları veya dış kaynaklardan gelen *prompt injection* tuzaklarını otomatik bloke eder.
* **WERR Bağlantısı:** WERR külliyatımız **Awesome Jev** listesinde yer almakta ve **JevBench**'te `231/231` %100 uyumlulukla çalışmaktadır. Yerel ortamda `werr-pi-guard` ve WERR System-1 doğrulama kapısı aktif güvenlik katmanımızdır.

### 6.2. `@googleworkspace/cli` & `microsoft/playwright-mcp`
* **Kaynaklar:** [`googleworkspace/cli`](https://github.com/googleworkspace/cli) • [`microsoft/playwright-mcp`](https://github.com/microsoft/playwright-mcp)
* **Ne Yaparlar?**
  * `@googleworkspace/cli`: Gmail, Drive ve Takvim ile yerel ajan entegrasyonu (ör. hakem/editör e-posta takibi ve sabah özetleri).
  * `playwright-mcp`: Ajanın gerçek tarayıcıyı açıp Zenodo, arXiv, SSRN, NSF ICARM veya Morpho formlarıyla doğrudan etkileşime girmesi.

---

## ⚙️ 7. İşleyici (AI Agent) İçin Uygulama Protokolü: Yayına Başlarken Nasıl Seçim Yapmalı?

Bir işleyiciye (agent) yeni bir yayın yazma veya mevcut bir WERR makalesini revize etme görevi verildiğinde, işleyici aşağıdaki **4 adımlı protokolü** uygulayarak bu belgeden araç seçmelidir:

### Adım 1 — Bağlamı Kilitle (Zorunlu)
* Eğer klasör büyükse veya çoklu makale içeriyorsa **önce `Graphify`** (`/graphify .`) ile kod + makale bilgi grafiğini çıkar.
* Tüm isimlendirme ve afiliasyonlarda WERR kanonik standartlarını zorunlu tut:
  * **Terminoloji:** *Procedural Boundary Dynamics / Polynomial Escape-Time Kernels* (Mandelbrot değil), *$\mathbb{Z}/9\mathbb{Z}$ Modüler Kalan Halkası* (Z/9Z Modüler Kalan Halkası değil).
  * **Afiliasyon:** Volkan Dağlı (*Anadolu University*), Dr. Zerrin Dağlı (*Mersin University*), Dağhan Dağlı (*Toros University*) — Lise alt-detayı yok.
  * **Kurumsal / Ticari:** **ITouch Systems** (*Cukurova University Technopark* / *Çukurova Üniversitesi Teknokent*); Volkan Dağlı (CTO & IP Temsilcisi), Bekirhan Dağlı (CEO).
  * **DOI Standardı:** Daima **Concept DOI** + **Version DOI** çiftini doğrula.

### Adım 2 — Literatür ve Tasarım Yığınını Seç
* **Yeni literatür / boşluk analizi gerekiyorsa:** `ask.sciencemadereadable.com` (API/MCP) veya `K-Dense-AI/scientific-agent-skills` (`literature-review`, `paper-lookup`) kullan.
* **Akademik metin, istatistiksel güç ve biyo/nöro analiz gerekiyorsa:** `K-Dense-AI/scientific-agent-skills` içindeki `scientific-writing`, `statistical-analysis`, `statistical-power`, `scientific-visualization` (ve *WerrSoma* için `neurokit2`, `neuropixels-analysis`) becerilerini ve uçtan uca LaTeX taslak orkestrasyonu için **`PaperOrchestra`**'yı (`Outline`, `LiteratureReview`, `SectionWriting`, `ContentRefinement`, `Plotting`) devreye al.
* **Yeni deneysel ablasyon / keşif döngüsü gerekiyorsa:** `AI-Scientist-v2` (BFTS) yaklaşımını uygula; ancak her sonucu `Lean 4 (0 sorry)` veya `Python exact oracle` ile mühürle.

### Adım 3 — Görsel ve Medya Üretim Aracını Seç (İhtiyaca Göre)
* **Metodoloji şeması veya istatistiksel grafik gerekiyorsa:** `PaperBanana` (5 ajanlık Visualizer↔Critic döngüsü) kullan.
* **Kod tabanından düzenlenebilir `.drawio` teknik mimari şeması gerekiyorsa:** `Agents365-ai/drawio-skill` seç.
* **3D uydu / donanım / beyin kapak görseli gerekiyorsa:** `ahujasid/mcp-for-blender` kullan.
* **Canlı HTML demo / 2D-3D simülasyon gerekiyorsa:** `Antigravity Generative UI`, `mrdoob/three.js` (`+ postprocessing`, `webgl-noise`, `theatre-js`), `pixijs/pixijs`, `processing/p5.js`, `liabru/matter-js` (2D fizik), `veltman/flubber` / `maxwellito/vivus` (SVG), `motion` / `anime` / `react-spring` / `use-gesture` / `auto-animate` / `rive-wasm` veya `React Bits` + `Penpot MCP` kullan.
* **Tanıtım / matematik / özet videosu veya GIF gerekiyorsa:** `ManimCommunity/manim` (teorem/matematik animasyonu), `remotion-dev/skills` / `motion-canvas` / `heygen-com/hyperframes` (kod tabanlı MP4), `FFmpeg` (yerel MP4/GIF kodlama), `mattdesl/gifenc` (hafif GIF) veya `alphaXiv / GLM-5.4` seç.

### Adım 4 — Gönderim Öncesi Hakem ve Güvenlik Kapısı
* Dergiye veya Zenodo/arXiv/SSRN'e göndermeden önce **Dr. Hites Kriterleri** (Başlık + Özet ilk 3 cümle netliği, figür altyazısı bağımsızlığı, kapak mektubu), **`K-Dense-AI` `peer-review` / `scholar-evaluation`**, **`PaperOrchestra` autoraters (`agent_review`, `citation_f1`)**, **`citation-checker`** ve **ScientistTwo Simulated Rebuttal** (acımasız hakem simülasyonu) çalıştır.
* **Elsevier Editorial Manager / MaRS Kaynakça Kuralı (Mühürlü):** Çok satırlı ham `.bib` dosyaları MaRS tarafından satır satır bölündüğü için `Not Validated` görünür. Tüm yeni Q1/Elsevier gönderimlerinde ve revizyonlarda **derlenmiş `.bbl` içeriğini doğrudan ana `.tex` içine göm** (veya `.bib` kayıtlarını tek satıra indir) — ayrıntı: `v6_isolated_reserve/WERR_ELSEVIER_MARS_REFERENCE_SEAL_2026_12_02.md`.
* Yıkıcı komutlara karşı `werr-pi-guard` / `jev-guard` veya WERR System-1 doğrulama kapısını aktif tut.
