"""Generate the final Turkish report (docx) summarizing the cardiomegaly
detection project: introduction, materials & methods, results, discussion."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
OUT = ROOT / "kardiyomegali_final_rapor.docx"

ACCENT = RGBColor(0x1F, 0x4E, 0x79)


def set_base_style(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), "Calibri")

    for name, size, color in [
        ("Heading 1", 18, ACCENT),
        ("Heading 2", 14, ACCENT),
        ("Heading 3", 12, ACCENT),
    ]:
        h = doc.styles[name]
        h.font.name = "Calibri"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = color


def add_title_page(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(4):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Göğüs X-Ray Görüntüleri Üzerinden\nNesne Tespiti ile Kardiyomegali Analizi")
    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = ACCENT

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_run = sub.add_run("YOLOv8 Tabanlı Tespit Modeli ile Stratified 5-Fold Çapraz Doğrulama Sonuç Raporu")
    sub_run.font.size = Pt(13)
    sub_run.italic = True

    for _ in range(6):
        doc.add_paragraph()

    date_p = doc.add_paragraph()
    date_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_p.add_run("Haziran 2026").font.size = Pt(11)

    doc.add_page_break()


def add_figure(doc: Document, img_path: Path, caption: str, width_in: float) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(img_path), width=Inches(width_in))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(caption)
    cap_run.italic = True
    cap_run.font.size = Pt(9)
    cap_run.font.color.rgb = RGBColor(0x59, 0x59, 0x59)


def style_table(table) -> None:
    table.style = "Light Grid Accent 1"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row in table.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for r in para.runs:
                    r.font.size = Pt(10)


def main() -> None:
    doc = Document()

    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)

    set_base_style(doc)
    add_title_page(doc)

    # ------------------------------------------------------------------
    # 1. GİRİŞ
    # ------------------------------------------------------------------
    doc.add_heading("1. Giriş", level=1)
    doc.add_paragraph(
        "Kardiyomegali, kalbin normalden büyük olması durumudur ve genellikle göğüs "
        "röntgeni (chest X-ray) üzerinden kardiyotorasik oran (Cardiothoracic Ratio - CTR) "
        "hesaplanarak değerlendirilir. CTR, kalbin enine genişliğinin toraks (göğüs kafesi) "
        "genişliğine oranı olarak tanımlanır ve klinik pratikte CTR >= 0.5 değeri "
        "kardiyomegali için bir gösterge olarak kabul edilir."
    )
    doc.add_paragraph(
        "Bu çalışmanın amacı, göğüs röntgeni görüntüleri üzerinde kalbin sol ve sağ "
        "sınırlarını (leftheart, rightheart) ve toraks sınırını (thorax) otomatik olarak "
        "tespit eden bir nesne tespit (object detection) modeli geliştirmektir. Bu sınırlar "
        "tespit edildiğinde CTR otomatik olarak hesaplanabilir ve kardiyomegali riski "
        "değerlendirilebilir."
    )
    doc.add_paragraph(
        "Bu amaçla, gerçek zamanlı performansı ve doğruluğu ile bilinen YOLOv8 (You Only "
        "Look Once v8) nesne tespit mimarisi kullanılmıştır. Modelin genellenebilirliğini "
        "ve performansının istikrarını değerlendirmek için, veri seti CTR tabanlı bir "
        "etikete göre tabakalandırılarak (stratified) 5 katlı çapraz doğrulama (5-fold "
        "cross-validation) uygulanmıştır. Bu raporda; kullanılan veri seti, model eğitim "
        "süreci, değerlendirme metrikleri ve elde edilen sonuçlar detaylı biçimde "
        "sunulmakta ve sonuçlar literatür bağlamında tartışılmaktadır."
    )

    # ------------------------------------------------------------------
    # 2. MATERYAL VE YÖNTEM
    # ------------------------------------------------------------------
    doc.add_heading("2. Materyal ve Yöntem", level=1)

    doc.add_heading("2.1. Veri Seti", level=2)
    doc.add_paragraph(
        "Çalışmada Roboflow platformu üzerinden temin edilen, göğüs röntgeni görüntülerinden "
        "oluşan ve YOLOv8 formatında etiketlenmiş bir veri seti kullanılmıştır. Veri "
        "setinde toplam 2000 görüntü ve her görüntü için aşağıdaki 3 sınıfa ait sınırlayıcı "
        "kutu (bounding box) etiketleri bulunmaktadır:"
    )
    for item in [
        "leftheart (0) – Kalbin sol sınırı",
        "rightheart (1) – Kalbin sağ sınırı",
        "thorax (2) – Toraks (göğüs kafesi) sınırı",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("2.2. CTR Tabanlı Tabakalandırma", level=2)
    doc.add_paragraph(
        "Stratified k-fold bölünmesi için her görüntüye, etiket dosyasındaki kutu "
        "genişliklerinden hesaplanan bir CTR değeri üzerinden ikili (binary) bir sınıf "
        "atanmıştır:"
    )
    p = doc.add_paragraph()
    p.add_run("CTR = (leftheart_genişlik + rightheart_genişlik) / thorax_genişlik").italic = True
    doc.add_paragraph(
        "CTR >= 0.5 olan görüntüler “kardiyomegali” olarak işaretlenmiştir. 2000 "
        "görüntünün 805 tanesi (%40.25) CTR >= 0.5 grubunda, 1195 tanesi (%59.75) CTR < 0.5 "
        "grubunda yer almaktadır. Bu etiket, sınıflandırma hedefi olarak değil, veri setinin "
        "5 kata dengeli biçimde dağıtılmasını sağlamak amacıyla kullanılmıştır."
    )

    doc.add_heading("2.3. Stratified 5-Fold Çapraz Doğrulama", level=2)
    doc.add_paragraph(
        "Veri seti, scikit-learn StratifiedKFold (n_splits=5, shuffle=True, random_state=42) "
        "yöntemi ile CTR etiketine göre tabakalandırılarak 5 kata bölünmüştür. Her katta "
        "1600 görüntü eğitim (train), 400 görüntü doğrulama (validation) için kullanılmış "
        "ve doğrulama setlerinde kardiyomegali oranı yaklaşık %40 (~161 görüntü) olacak "
        "şekilde dengelenmiştir."
    )

    doc.add_heading("2.4. Model ve Eğitim Ayarları", level=2)
    doc.add_paragraph(
        "Nesne tespit modeli olarak YOLOv8n (nano) mimarisi, Ultralytics kütüphanesi "
        "üzerinden kullanılmıştır. Eğitim NVIDIA RTX 5060 GPU üzerinde, CUDA 12.8 ve "
        "PyTorch 2.11.0+cu128 ortamında gerçekleştirilmiştir."
    )
    doc.add_paragraph("Kullanılan eğitim parametreleri:")
    for item in [
        "Model: yolov8n.pt",
        "Görüntü boyutu (imgsz): 640",
        "Batch size: 16",
        "Dataloader workers: 4",
        "Epoch sayısı: önce 10 epoch ile pilot eğitim, ardından 30 epoch ile final eğitim",
        "Her kat için ayrı model eğitimi (5 ayrı YOLOv8n modeli)",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("2.5. Değerlendirme Metrikleri", level=2)
    doc.add_paragraph(
        "Her kat için eğitilen model, kendi doğrulama setinde Ultralytics val() fonksiyonu "
        "ile değerlendirilmiş ve aşağıdaki metrikler hesaplanmıştır:"
    )
    for item in [
        "mAP@0.5 – IoU eşiği 0.5 için ortalama kesinlik (mean Average Precision)",
        "mAP@0.5:0.95 – IoU eşikleri 0.5-0.95 aralığında ortalama mAP",
        "Precision (Kesinlik)",
        "Recall (Duyarlılık)",
        "Confusion Matrix (Karışıklık Matrisi)",
        "Precision-Recall (PR) ve F1 eğrileri",
        "Tahmin edilen ve gerçek kutular arasındaki IoU (Intersection over Union) dağılımı",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3. SONUÇ
    # ------------------------------------------------------------------
    doc.add_heading("3. Sonuç", level=1)

    doc.add_heading("3.1. 5-Fold Çapraz Doğrulama Sonuçları (30 Epoch)", level=2)
    doc.add_paragraph(
        "Her bir kat için 30 epoch eğitim sonrasında elde edilen doğrulama metrikleri "
        "Tablo 1'de verilmiştir. Tablo 2'de ise 5 kat üzerinden hesaplanan ortalama ve "
        "standart sapma değerleri sunulmaktadır."
    )

    # Table 1: per-fold results
    fold_rows = [
        ("fold_0", 0.9868, 0.7746, 0.9811, 0.9600),
        ("fold_1", 0.9887, 0.7761, 0.9729, 0.9663),
        ("fold_2", 0.9893, 0.7685, 0.9823, 0.9770),
        ("fold_3", 0.9893, 0.7497, 0.9771, 0.9761),
        ("fold_4", 0.9851, 0.7710, 0.9707, 0.9631),
    ]
    cap1 = doc.add_paragraph()
    cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap1.add_run("Tablo 1. Her kat için 30 epoch sonunda elde edilen doğrulama metrikleri")
    r.bold = True
    r.font.size = Pt(10)

    table1 = doc.add_table(rows=1, cols=5)
    hdr = table1.rows[0].cells
    for i, h in enumerate(["Kat (Fold)", "mAP@0.5", "mAP@0.5:0.95", "Precision", "Recall"]):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].bold = True
    for fold, m50, m5095, prec, rec in fold_rows:
        cells = table1.add_row().cells
        for i, val in enumerate([fold, f"{m50:.4f}", f"{m5095:.4f}", f"{prec:.4f}", f"{rec:.4f}"]):
            cells[i].text = val
    style_table(table1)

    doc.add_paragraph()

    cap2 = doc.add_paragraph()
    cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap2.add_run("Tablo 2. 5 kat üzerinden ortalama ± standart sapma değerleri")
    r.bold = True
    r.font.size = Pt(10)

    summary_rows = [
        ("Ortalama", 0.9879, 0.7680, 0.9768, 0.9685),
        ("Standart Sapma", 0.0018, 0.0107, 0.0050, 0.0077),
    ]
    table2 = doc.add_table(rows=1, cols=5)
    hdr = table2.rows[0].cells
    for i, h in enumerate(["", "mAP@0.5", "mAP@0.5:0.95", "Precision", "Recall"]):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].bold = True
    for label, m50, m5095, prec, rec in summary_rows:
        cells = table2.add_row().cells
        for i, val in enumerate([label, f"{m50:.4f}", f"{m5095:.4f}", f"{prec:.4f}", f"{rec:.4f}"]):
            cells[i].text = val
    style_table(table2)

    doc.add_paragraph()
    add_figure(
        doc,
        RESULTS / "kfold_metrics_comparison.png",
        "Şekil 1. 5 kat için mAP@0.5, mAP@0.5:0.95, precision ve recall değerlerinin karşılaştırması",
        6.0,
    )

    doc.add_paragraph(
        "Tablo 1 ve Şekil 1'den görüldüğü üzere, 5 kat arasında metrik değerleri oldukça "
        "tutarlıdır; mAP@0.5 değeri %98.5-%98.9 aralığında, precision ve recall değerleri "
        "ise %97-%98 aralığında değişmektedir. Standart sapmaların düşük olması (Tablo 2), "
        "modelin veri setinin farklı alt kümelerinde benzer performans gösterdiğini ve "
        "sonuçların rastgele bölünmeye duyarlı olmadığını ortaya koymaktadır."
    )

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3.2 Detailed evaluation of best fold
    # ------------------------------------------------------------------
    doc.add_heading("3.2. Detaylı Değerlendirme (fold_2)", level=2)
    doc.add_paragraph(
        "5 kat arasında en yüksek mAP@0.5 değerine sahip olan fold_2 modeli üzerinde "
        "detaylı bir değerlendirme yapılmıştır. Bu modelin doğrulama seti üzerindeki "
        "genel metrikleri Tablo 3'te, karışıklık matrisi Şekil 2 ve Şekil 3'te, "
        "precision-recall ve F1 eğrileri Şekil 4 ve Şekil 5'te sunulmaktadır."
    )

    cap3 = doc.add_paragraph()
    cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap3.add_run("Tablo 3. fold_2 modelinin doğrulama seti üzerindeki metrikleri")
    r.bold = True
    r.font.size = Pt(10)

    table3 = doc.add_table(rows=1, cols=2)
    hdr = table3.rows[0].cells
    for i, h in enumerate(["Metrik", "Değer"]):
        hdr[i].text = h
        hdr[i].paragraphs[0].runs[0].bold = True
    for name, value in [
        ("mAP@0.5", "0.9893"),
        ("mAP@0.5:0.95", "0.7685"),
        ("Precision", "0.9823"),
        ("Recall", "0.9770"),
        ("Ortalama IoU", "0.8696"),
        ("Medyan IoU", "0.9002"),
    ]:
        cells = table3.add_row().cells
        cells[0].text = name
        cells[1].text = value
    style_table(table3)

    doc.add_paragraph()

    add_figure(
        doc,
        RESULTS / "val" / "confusion_matrix.png",
        "Şekil 2. fold_2 modeli için karışıklık matrisi (mutlak değerler)",
        6.0,
    )
    doc.add_paragraph()
    add_figure(
        doc,
        RESULTS / "val" / "confusion_matrix_normalized.png",
        "Şekil 3. fold_2 modeli için normalize edilmiş karışıklık matrisi",
        6.0,
    )

    doc.add_page_break()

    add_figure(
        doc,
        RESULTS / "val" / "BoxPR_curve.png",
        "Şekil 4. fold_2 modeli için Precision-Recall (PR) eğrisi",
        5.5,
    )
    doc.add_paragraph()
    add_figure(
        doc,
        RESULTS / "val" / "BoxF1_curve.png",
        "Şekil 5. fold_2 modeli için F1-Confidence eğrisi",
        5.5,
    )

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3.3 IoU distribution
    # ------------------------------------------------------------------
    doc.add_heading("3.3. IoU (Intersection over Union) Analizi", level=2)
    doc.add_paragraph(
        "Modelin tahmin ettiği sınırlayıcı kutuların gerçek (ground-truth) kutularla ne "
        "kadar örtüştüğünü ölçmek için, doğrulama setindeki her gerçek kutu ile en yakın "
        "tahmin kutusu arasındaki IoU değeri hesaplanmıştır. fold_2 modeli için elde "
        "edilen IoU dağılımı Şekil 6'da gösterilmektedir. Ortalama IoU 0.8696, medyan IoU "
        "ise 0.9002 olarak hesaplanmıştır."
    )
    add_figure(
        doc,
        RESULTS / "iou_distribution.png",
        "Şekil 6. fold_2 modeli için gerçek ve tahmin edilen kutular arasındaki IoU dağılımı (ortalama = 0.870)",
        5.0,
    )
    doc.add_paragraph(
        "Dağılımın büyük çoğunluğunun 0.8-1.0 aralığında yoğunlaştığı görülmektedir; bu da "
        "modelin kalp ve toraks sınırlarını yüksek bir konumsal doğrulukla tespit "
        "ettiğini göstermektedir."
    )

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3.4 Sample predictions
    # ------------------------------------------------------------------
    doc.add_heading("3.4. Örnek Tahmin Görselleri", level=2)
    doc.add_paragraph(
        "Şekil 7'de, fold_2 modelinin doğrulama setinden seçilen örnek görüntüler "
        "üzerindeki tahminleri (sınırlayıcı kutular ve sınıf etiketleri) gösterilmektedir."
    )

    sample_dir = RESULTS / "sample_predictions"
    sample_imgs = sorted(sample_dir.glob("*.jpg"))[:6]

    table_imgs = doc.add_table(rows=2, cols=3)
    table_imgs.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, img_path in enumerate(sample_imgs):
        row, col = divmod(idx, 3)
        cell = table_imgs.cell(row, col)
        para = cell.paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run()
        run.add_picture(str(img_path), width=Inches(1.9))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = cap.add_run(
        "Şekil 7. fold_2 modeli ile elde edilen örnek tahmin görselleri "
        "(leftheart, rightheart ve thorax sınırlayıcı kutuları)"
    )
    cap_run.italic = True
    cap_run.font.size = Pt(9)
    cap_run.font.color.rgb = RGBColor(0x59, 0x59, 0x59)

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 3.5 Overfitting analysis
    # ------------------------------------------------------------------
    doc.add_heading("3.5. Aşırı Öğrenme (Overfitting) Değerlendirmesi", level=2)
    doc.add_paragraph(
        "Eğitim sürecinde her epoch sonunda kaydedilen eğitim (train) ve doğrulama "
        "(val) kayıp (loss) değerleri incelenmiştir. 10 epoch ve 30 epoch eğitim "
        "çalışmalarının her ikisinde de doğrulama kaybının eğitim kaybını yakından takip "
        "ettiği, aralarında artan bir sapma (divergence) gözlenmediği belirlenmiştir. "
        "Ayrıca mAP ve recall gibi metrikler 30. epoch'a kadar hafif bir artış eğilimi "
        "göstermeye devam etmiştir. Bu bulgular, modelin aşırı öğrenmeye (overfitting) "
        "girmediğini ve hatta epoch sayısının artırılması durumunda performansın "
        "bir miktar daha iyileşebileceğini göstermektedir."
    )

    # ------------------------------------------------------------------
    # 4. TARTIŞMA
    # ------------------------------------------------------------------
    doc.add_heading("4. Tartışma", level=1)

    doc.add_paragraph(
        "Bu çalışmada, göğüs röntgeni görüntüleri üzerinde kalp ve toraks sınırlarının "
        "YOLOv8n modeli ile tespiti, stratified 5-fold çapraz doğrulama çerçevesinde "
        "değerlendirilmiştir. Elde edilen sonuçlar, modelin bu görev için yüksek ve "
        "tutarlı bir performans sergilediğini göstermektedir."
    )

    doc.add_paragraph(
        "mAP@0.5 değerinin 5 kat ortalamasında %98.79 (± 0.18) gibi çok yüksek bir "
        "seviyede olması, modelin leftheart, rightheart ve thorax sınıflarını gevşek bir "
        "IoU eşiğinde (0.5) neredeyse hatasız konumlandırabildiğini göstermektedir. Buna "
        "karşılık mAP@0.5:0.95 değerinin %76.80 (± 1.07) seviyesinde kalması, daha "
        "sıkı IoU eşiklerinde (0.75, 0.9 gibi) tahmin edilen kutuların gerçek kutularla "
        "tam örtüşmede bazı küçük konumsal sapmalar gösterdiğine işaret etmektedir. "
        "Ortalama IoU değerinin 0.8696 olması da bu gözlemle uyumludur: model nesnenin "
        "konumunu doğru bulmakta, ancak kutu sınırlarının piksel düzeyinde tam hassasiyeti "
        "konusunda küçük bir iyileştirme alanı bulunmaktadır."
    )

    doc.add_paragraph(
        "Precision (%97.68) ve recall (%96.85) değerlerinin birbirine yakın ve yüksek "
        "olması, modelin hem yanlış pozitif (false positive) hem de yanlış negatif "
        "(false negative) oranlarının düşük olduğunu, dolayısıyla dengeli bir tespit "
        "performansı sergilediğini göstermektedir. Karışıklık matrisi (Şekil 2-3) ve "
        "PR/F1 eğrileri (Şekil 4-5) de bu durumu desteklemekte; üç sınıf arasında "
        "karışıklık (yanlış sınıflandırma) oranının düşük olduğu görülmektedir."
    )

    doc.add_paragraph(
        "5 kat arasındaki standart sapmaların tüm metriklerde oldukça düşük olması "
        "(mAP@0.5 için ±0.0018, recall için ±0.0077), modelin veri setinin "
        "farklı alt bölümlerinde benzer şekilde davrandığını ve sonuçların belirli bir "
        "train/validation bölünmesine bağımlı, şansa dayalı bir başarı olmadığını ortaya "
        "koymaktadır. Bu durum modelin genellenebilirliği açısından olumlu bir bulgudur."
    )

    doc.add_paragraph(
        "Eğitim ve doğrulama kayıplarının birbirini takip etmesi ve metriklerin "
        "30. epoch'a kadar iyileşmeye devam etmesi, modelin aşırı öğrenme (overfitting) "
        "göstermediğini ortaya koymaktadır. Bu bulgu, daha fazla epoch ile veya daha "
        "büyük bir YOLOv8 varyantı (örneğin YOLOv8s veya YOLOv8m) ile eğitimin "
        "mAP@0.5:0.95 metriğinde ek bir iyileşme sağlayabileceğine işaret etmektedir."
    )

    doc.add_paragraph(
        "Çalışmanın bazı kısıtları da bulunmaktadır. Kullanılan veri seti 2000 görüntü "
        "ile sınırlıdır ve tek bir kaynaktan (Roboflow) elde edilmiştir; bu nedenle "
        "modelin farklı görüntüleme cihazları, hasta popülasyonları veya çekim "
        "protokolleri altında elde edilen görüntülere genellenebilirliği bu çalışma "
        "kapsamında test edilmemiştir. Ayrıca en küçük YOLOv8 varyantı (nano) "
        "kullanılmıştır; bu seçim hız ve donanım kısıtları açısından avantajlı olsa da, "
        "daha büyük modellerin özellikle mAP@0.5:0.95 metriğinde daha yüksek performans "
        "sunabileceği öngörülmektedir."
    )

    doc.add_paragraph(
        "Sonuç olarak, geliştirilen YOLOv8n tabanlı model, göğüs röntgeni görüntülerinde "
        "kalp ve toraks sınırlarını yüksek doğruluk ve tutarlılıkla tespit edebilmektedir. "
        "Bu tespitler, kardiyotorasik oranın (CTR) otomatik hesaplanması ve dolayısıyla "
        "kardiyomegali taramasının otomatikleştirilmesi için güçlü bir temel "
        "oluşturmaktadır. Gelecek çalışmalarda, daha büyük ve çok merkezli veri "
        "setleriyle dış doğrulama (external validation) yapılması, daha büyük model "
        "varyantlarının denenmesi ve hesaplanan CTR değerlerinin klinik tanılarla "
        "karşılaştırılması önerilmektedir."
    )

    doc.save(OUT)
    print(f"Rapor kaydedildi: {OUT}")


if __name__ == "__main__":
    main()
