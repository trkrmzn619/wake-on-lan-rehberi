import sys
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.platypus.tableofcontents import TableOfContents

F = "/usr/share/fonts/truetype/dejavu/"
for n, f in [("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"),
             ("DVM", "DejaVuSansMono.ttf"), ("DVL", "DejaVuSans-ExtraLight.ttf")]:
    pdfmetrics.registerFont(TTFont(n, F + f))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

import figs
from figs import NAVY, ACC, GREEN, ORANGE, INK, MUTED, LINE

PW, PH = A4
LM = RM = 20 * mm
CW = PW - LM - RM
PALE = colors.HexColor("#F4F7FC")
WARNBG = colors.HexColor("#FFF6EA")

body = ParagraphStyle("b", fontName="DV", fontSize=10, leading=14.6, spaceAfter=5, textColor=INK)
small = ParagraphStyle("s", parent=body, fontSize=9, leading=12.8, spaceAfter=0)
cap = ParagraphStyle("cap", fontName="DVI", fontSize=8.3, leading=11, textColor=MUTED, spaceBefore=3, spaceAfter=10)
partT = ParagraphStyle("pt", fontName="DVB", fontSize=26, leading=32, textColor=NAVY, spaceAfter=4)
h2 = ParagraphStyle("h2", fontName="DVB", fontSize=15, leading=20, textColor=NAVY, spaceBefore=14, spaceAfter=7,
                    keepWithNext=1)
h3 = ParagraphStyle("h3", fontName="DVB", fontSize=11, leading=15, textColor=INK, spaceBefore=8, spaceAfter=4,
                    keepWithNext=1)
bullet = ParagraphStyle("bl", parent=body, leftIndent=16, bulletIndent=4, spaceAfter=3)
step = ParagraphStyle("st", parent=body, leftIndent=18, bulletIndent=0, spaceAfter=4, bulletFontName="DVB",
                      bulletColor=ACC)
th = ParagraphStyle("th", fontName="DVB", fontSize=8.8, leading=11.5, textColor=colors.white)
td = ParagraphStyle("td", fontName="DV", fontSize=8.8, leading=11.8, textColor=INK)
toc1 = ParagraphStyle("toc1", fontName="DVB", fontSize=12, leading=22, textColor=NAVY)
toc2 = ParagraphStyle("toc2", fontName="DV", fontSize=10, leading=16, leftIndent=12, textColor=INK)

STATE = {"part": ""}


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        lvl = getattr(f, "_toc", None)
        if lvl is not None:
            key = "k%d" % id(f)
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (lvl, f.getPlainText(), self.page, key))
            self.canv.addOutlineEntry(f.getPlainText(), key, level=lvl, closed=lvl == 0)


from reportlab.platypus import Flowable


class SetPart(Flowable):
    def __init__(self, v): super().__init__(); self.v = v
    def wrap(self, aw, ah): return 0, 0
    def draw(self): STATE["part"] = self.v


def P(t, s=body): return Paragraph(t, s)


def PART(t, sub, key):
    p = Paragraph(t, partT); p._toc = 0
    return [SetPart(key), p, Paragraph(sub, ParagraphStyle("ps", parent=body, textColor=MUTED, fontSize=11)), Spacer(1, 4)]


def H2(num, t):
    p = Paragraph(f"<font color='#2F6FED'>{num}</font>&nbsp;&nbsp;{t}", h2); p._toc = 1
    return p


def H3(t): return Paragraph(t, h3)
def BL(items): return [Paragraph(i, bullet, bulletText="•") for i in items]
def ST(items): return [Paragraph(i, step, bulletText=f"{n}") for n, i in enumerate(items, 1)]


def callout(text, kind="info"):
    col = {"info": ACC, "warn": ORANGE, "ok": GREEN}[kind]
    bg = {"info": PALE, "warn": WARNBG, "ok": colors.HexColor("#EAF7F1")}[kind]
    t = Table([[Paragraph(text, small)]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3.5, col),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return KeepTogether([Spacer(1, 2), t, Spacer(1, 8)])


def figure(fig, caption):
    return KeepTogether([Spacer(1, 4), fig, Paragraph(caption, cap)])


def table(rows, widths, zebra=True):
    data = [[Paragraph(c, th) for c in rows[0]]] + [[Paragraph(c, td) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("LINEBELOW", (0, 1), (-1, -1), 0.5, LINE),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
          ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
    if zebra:
        st.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]))
    t.setStyle(TableStyle(st))
    return [t, Spacer(1, 8)]


# --------------------------------------------------------------- brand cards
cardH = ParagraphStyle("ch", fontName="DVB", fontSize=10.5, leading=13, textColor=colors.white)
cardK = ParagraphStyle("ck", fontName="DVB", fontSize=8, leading=10, textColor=NAVY, alignment=2)
cardL = ParagraphStyle("cl", fontName="DVB", fontSize=7.4, leading=9.5, textColor=MUTED)
cardV = ParagraphStyle("cv", fontName="DV", fontSize=8.6, leading=11.4, textColor=INK)


def card(name, key, on, off, note, L):
    w = (CW - 6 * mm) / 2
    T = lambda a, b: a if L == "tr" else b
    rows = [[Paragraph(name, cardH), Paragraph(f"<font color='white'>{T('BIOS tuşu', 'BIOS key')}: {key}</font>", cardK)],
            [Paragraph(T("AÇ", "ENABLE"), ParagraphStyle("x", parent=cardL, textColor=GREEN)), ""],
            [Paragraph(on, cardV), ""],
            [Paragraph(T("KAPAT", "DISABLE"), ParagraphStyle("y", parent=cardL, textColor=ORANGE)), ""],
            [Paragraph(off, cardV), ""],
            [Paragraph(note, ParagraphStyle("n", parent=cardV, textColor=MUTED, fontName="DVI", fontSize=8)), ""]]
    t = Table(rows, colWidths=[w * 0.55, w * 0.45])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (0, 1), (-1, -1), PALE),
        ("SPAN", (0, 1), (1, 1)), ("SPAN", (0, 2), (1, 2)), ("SPAN", (0, 3), (1, 3)), ("SPAN", (0, 4), (1, 4)),
        ("SPAN", (0, 5), (1, 5)), ("VALIGN", (0, 0), (-1, 0), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 1), (-1, -1), 1.5),
        ("TOPPADDING", (0, 1), (-1, 1), 6), ("TOPPADDING", (0, 3), (-1, 3), 5),
        ("TOPPADDING", (0, 5), (-1, 5), 5), ("BOTTOMPADDING", (0, 5), (-1, 5), 8),
        ("LINEBELOW", (0, 5), (-1, 5), 2, ACC)]))
    return t


def card_grid(cards):
    out = []
    for i in range(0, len(cards), 2):
        pair = cards[i:i + 2] + ([""] if len(cards[i:i + 2]) == 1 else [])
        g = Table([pair], colWidths=[CW / 2, CW / 2])
        g.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (0, 0), 3 * mm), ("LEFTPADDING", (1, 0), (1, 0), 3 * mm),
                               ("RIGHTPADDING", (1, 0), (1, 0), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 6 * mm)]))
        out.append(g)
    return out


def brands(L):
    T = lambda a, b: a if L == "tr" else b
    B = lambda s: f"<b>{s}</b>"
    data = [
        ("MSI · " + T("laptop", "laptop"), "Del",
         "Advanced › " + B("Wake up On LAN S5 support"),
         B("ERP lot 3 support") + " / EuP 2013",
         T("Ayar gizli menüde olabilir. BIOS'tayken Sağ Shift + Sağ Ctrl + Sol Alt + F2 ile aç.",
           "May be in a hidden menu. In the BIOS press Right Shift + Right Ctrl + Left Alt + F2.")),
        ("MSI · " + T("masaüstü", "desktop"), "Del",
         "Settings › Advanced › Wake Up Event Setup › " + B("Resume by PCIE/Networking Device"),
         "Power Management Setup › " + B("EuP 2013"),
         T("Bazı BIOS'larda ayarın adı Resume by PCI-E Device ya da Resume by LAN.", "Some BIOSes call it Resume by PCI-E Device or Resume by LAN.")),
        ("ASUS", T("F2 basılı tut", "Hold F2"),
         "F7 › Advanced › APM Configuration › " + B("Power On By PCI-E / Wake on LAN"),
         "APM Configuration › " + B("ErP"),
         T("Masaüstünde BIOS tuşu Del. Bazı laptoplar kapalıyken uyandırmayı desteklemez.",
           "Desktops use Del. Some laptops can't wake from shutdown.")),
        ("Dell", "F2",
         "Power Management › " + B("Wake on LAN/WLAN") + " (LAN Only)",
         "Power Management › " + B("Deep Sleep Control"),
         T("Latitude ve OptiPlex'te kolay. Bazı XPS / Alienware modellerinde yok.",
           "Easy on Latitude and OptiPlex. Missing on some XPS / Alienware models.")),
        ("HP", "Esc › F10",
         "Advanced › Power Management Options › " + B("Wake on LAN from S4/S5"),
         B("Deep Sleep") + T(" (varsa)", " (if present)"),
         T("EliteBook / ProBook'ta var. Pavilion, Victus gibi modellerin çoğunda yok.",
           "Present on EliteBook / ProBook. Missing on many Pavilion and Victus models.")),
        ("Lenovo ThinkPad", "F1 (Enter › F1)",
         "Config › Network › " + B("Wake On LAN") + " (AC Only)", "—",
         T("Fabrikadan genelde açık gelir.", "Usually enabled from the factory.")),
        ("Lenovo ThinkCentre", "F1",
         "Power › Automatic Power On › " + B("Wake on LAN") + " (Automatic)", "—",
         T("Modern Standby açıksa sorun çıkarabilir.", "Modern Standby can interfere.")),
        ("Lenovo IdeaPad / Legion", "F2 (Fn+F2)",
         "Configuration / Power › " + B("Wake on LAN"), "—",
         T("<b>Doğrulanmadı.</b> Tüketici modellerinde ayar bulunmayabilir.", "<b>Unverified.</b> The option may be missing on consumer models.")),
        ("Acer", "F2",
         "Main / Advanced › " + B("Wake On LAN"), "—",
         T("Destekleyen modellerde varsayılan olarak kapalı.", "Disabled by default where supported.")),
        ("Monster", "F2 " + T("(bazı modeller Del)", "(some Del)"),
         "Advanced / Power › " + B("Wake on LAN") + ", " + B("Power On by LAN") + T(" veya ", " or ") +
         B("Resume by PCI-E"),
         "ErP / Deep Sleep" + T(" (varsa)", " (if present)"),
         T("<b>Doğrulanmadı.</b> Menü adları tahminidir. Insyde BIOS'ta ACPI Configuration altına da bak. "
           "Ayar yoksa BIOS güncellemesini kontrol et ya da Monster destek ekibine sor.",
           "<b>Unverified.</b> Menu names are a best guess. On Insyde BIOS also check ACPI "
           "Configuration. If missing, check for a BIOS update or ask Monster support.")),
        ("Casper", "F2 " + T("(bazı modeller Del / F10)", "(some Del / F10)"),
         "Advanced / Power › " + B("Wake on LAN") + " / " + B("Power On by PCI-E"),
         "ErP / Deep Sleep" + T(" (varsa)", " (if present)"),
         T("<b>Doğrulanmadı.</b> Menü adları tahminidir. Ayar yoksa model desteklemiyor olabilir.",
           "<b>Unverified.</b> Menu names are a best guess. If missing, the model may not support it.")),
        (T("Diğer masaüstü anakartlar", "Other desktop boards"), "Del / F2",
         B("Power On By PCI-E") + " / Resume by PCI-E / " + B("Wake on PME"),
         B("ErP") + " / EuP / Deep Sleep",
         T("Gigabyte, ASRock vb. Masaüstlerinde WoL neredeyse her zaman vardır.",
           "Gigabyte, ASRock, etc. Desktops almost always support WoL.")),
    ]
    return card_grid([card(*d, L) for d in data])


# --------------------------------------------------------------- section
def section(L):
    T = lambda a, b: a if L == "tr" else b
    fg = figs.figures(L)
    n = [0]

    def FC(t):
        n[0] += 1
        return T(f"Şekil {n[0]} — ", f"Figure {n[0]} — ") + t

    s = []
    s += PART(T("Türkçe Rehber", "English Guide"),
              T("Kurulum yaklaşık 15 dakika sürer. Her adımın yanında örnek bir ekran çizimi var.",
                "Setup takes about 15 minutes. Each step comes with an illustrated example screen."),
              T("TÜRKÇE", "ENGLISH"))

    # 1
    s.append(H2("01", T("Nasıl çalışır?", "How it works")))
    s.append(P(T(
        "Wake-on-LAN (WoL), kapalı bir bilgisayarı ağ üzerinden açmanı sağlar. Telefondaki uygulama ağa "
        "<b>sihirli paket</b> (magic packet) adlı kısa bir mesaj gönderir. Bu mesajın içinde bilgisayarın Ethernet "
        "kartının <b>MAC adresi</b> yazar. Bilgisayar kapalıyken bile Ethernet kartı az bir güçle ağı dinlemeye devam "
        "eder. Kendi adresini taşıyan paketi görünce bilgisayarı açar.",
        "Wake-on-LAN (WoL) lets you power on a shut-down computer over the network. An app on your phone sends a short "
        "message called a <b>magic packet</b>. It contains the <b>MAC address</b> of the computer's Ethernet card. Even "
        "while the computer is off, the Ethernet card keeps listening on a trickle of power. When it sees a packet with "
        "its own address, it turns the computer on.")))
    s.append(figure(fg["network"], FC(T("Telefon paketi Wi-Fi ile modeme, modem de kabloyla bilgisayara iletir.",
                                         "The phone sends the packet to the router over Wi-Fi, and the router passes it to the computer over the cable."))))
    s.append(P(T(
        "Bu yöntem pilin dolu ya da boş olmasına bağlı değildir. Bu yüzden masa altına monte edilmiş, kapağı kapalı "
        "çalışan ya da erişmesi zor bilgisayarlar için idealdir.",
        "It doesn't depend on the battery being full or empty, which makes it ideal for computers mounted under a desk, "
        "run with the lid closed, or otherwise hard to reach.")))

    # 2
    s.append(H2("02", T("Gereksinimler", "Requirements")))
    req = T([
        ("Ethernet kablosu", "Bilgisayar modeme kabloyla bağlı olmalı. Wi-Fi üzerinden uyandırma çoğu cihazda sadece uyku modunda çalışır."),
        ("Şarj adaptörü", "Laptoplarda adaptör takılı olmalı. Birçok laptop pilden çalışırken ağ kartına güç vermez."),
        ("Aynı ağ", "Telefon ve bilgisayar aynı modeme bağlı olmalı."),
        ("BIOS desteği", "BIOS'un kapalı durumdan (S5) uyandırmayı desteklemesi gerekir. Her model desteklemez, bkz. Bölüm 03."),
        ("Uygulama", "Telefonda bir Wake-on-LAN uygulaması, örneğin \"Wake On Lan\" veya \"Mocha WOL\"."),
    ], [
        ("Ethernet cable", "The computer must be wired to the router. Wake over Wi-Fi usually works only from sleep."),
        ("Charger", "Laptops must be plugged in. Many cut power to the network card on battery."),
        ("Same network", "The phone and the computer must be on the same router."),
        ("BIOS support", "The BIOS must support waking from the off state (S5). Not every model does, see Section 03."),
        ("App", "A Wake-on-LAN app on your phone, e.g. \"Wake On Lan\" or \"Mocha WOL\"."),
    ])
    rows = [[Paragraph("✓", ParagraphStyle("ck", fontName="DVB", fontSize=11, textColor=GREEN, leading=13)),
             Paragraph(f"<b>{a}</b>", td), Paragraph(b, td)] for a, b in req]
    t = Table(rows, colWidths=[8 * mm, 34 * mm, CW - 42 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                           ("BACKGROUND", (0, 0), (-1, -1), PALE)]))
    s += [t, Spacer(1, 6)]

    # 3 BIOS
    s.append(H2("03", T("BIOS ayarları", "BIOS settings")))
    s.append(P(T(
        "Her markada amaç aynı: <b>Wake on LAN'ı açmak</b> ve kapalıyken ağ kartının gücünü kesen <b>enerji tasarrufu "
        "ayarını kapatmak</b>. Bu ayarın adı ErP, EuP ya da Deep Sleep olabilir. Değişen şey menülerin adı ve yeri.",
        "On every brand the goal is the same: <b>enable Wake on LAN</b> and <b>disable the power-saving option</b> that "
        "cuts power to the network card while off (ErP, EuP or Deep Sleep). Only menu names and locations differ.")))
    s += ST(T([
        "Bilgisayarı kapat. Açarken BIOS tuşuna art arda bas. Tuşu aşağıdaki kartlarda bulabilirsin.",
        "Advanced / Power / Power Management menülerinde Wake on LAN ayarını bul ve <b>Enabled</b> yap.",
        "ErP / EuP / Deep Sleep gibi bir ayar varsa <b>Disabled</b> yap.",
        "<b>F10</b> ile kaydet ve çık.",
    ], [
        "Shut down. While powering on, tap the BIOS key repeatedly (see the cards below).",
        "In Advanced / Power / Power Management, find Wake on LAN and set it to <b>Enabled</b>.",
        "If there's an ErP / EuP / Deep Sleep option, set it to <b>Disabled</b>.",
        "Save and exit with <b>F10</b>.",
    ]))
    s.append(figure(fg["bios"], FC(T("Örnek: MSI GF63 Thin, Advanced sekmesi (gizli menü açık). 1 açılır, 2 kapalı kalır.",
                                      "Example: MSI GF63 Thin, Advanced tab (hidden menu shown). 1 is enabled, 2 stays disabled."))))
    s.append(callout(T(
        "<b>Kontrol ipucu:</b> Ayarlardan sonra bilgisayarı kapat ve Ethernet girişindeki ışıklara bak. Işıklar yanmaya "
        "devam ediyorsa ağ kartı güç alıyordur. Sönüyorsa paket karta ulaşamaz.",
        "<b>Quick check:</b> after changing the settings, shut down and look at the Ethernet port lights. If they stay "
        "on, the card has power. If they go dark, the packet can't reach it.")))
    s.append(CondPageBreak(60 * mm))
    s.append(H3(T("Markalara göre ayarlar", "Settings by brand")))
    s.append(P(T("Yalnızca MSI GF63 Thin 9SC gerçek cihazda denendi. Diğer kartlar üretici belgelerinden ve kullanıcı forumlarından derlendi. Menü adları modele göre değişebilir.",
                 "Only the MSI GF63 Thin 9SC was tested on a real device. The other cards are compiled from manufacturer documents and user forums. Menu names vary by model."), small))
    s.append(Spacer(1, 5))
    s += brands(L)

    # 4 fast startup
    s.append(H2("04", T("Hızlı başlatmayı kapat", "Turn off Fast Startup")))
    s.append(P(T("Hızlı başlatma açıkken \"Kapat\" tam bir kapatma yapmaz ve WoL çoğu zaman çalışmaz.",
                 "With Fast Startup on, \"Shut down\" isn't a full shutdown, and WoL often fails.")))
    s += ST(T([
        "Başlat'a <b>Denetim Masası</b> yaz › <b>Güç Seçenekleri</b> › soldan <b>Güç düğmelerinin yapacaklarını seçin</b>.",
        "<b>Şu anda kullanılamayan ayarları değiştir</b> bağlantısına tıkla.",
        "<b>Hızlı başlatmayı aç</b> kutusunun işaretini kaldır › <b>Değişiklikleri kaydet</b>.",
    ], [
        "Type <b>Control Panel</b> in Start › <b>Power Options</b> › <b>Choose what the power buttons do</b>.",
        "Click <b>Change settings that are currently unavailable</b>.",
        "Untick <b>Turn on fast startup</b> › <b>Save changes</b>.",
    ]))
    s.append(figure(fg["fast"], FC(T("Sistem Ayarları penceresi. Numaralar adımları gösterir.",
                                      "The System Settings window. Numbers match the steps."))))
    s.append(callout(T("Büyük Windows güncellemeleri bu ayarı bazen tekrar açabilir. WoL bir gün çalışmazsa ilk buraya bak.",
                       "Major Windows updates sometimes turn this back on. If WoL stops working, check here first."), "warn"))

    # 5 NIC
    s.append(H2("05", T("Ethernet kartı ayarları", "Ethernet adapter settings")))
    s += ST(T([
        "Başlat'a sağ tıkla › <b>Aygıt Yöneticisi</b> › <b>Ağ bağdaştırıcıları</b>.",
        "Ethernet kartına (Realtek, Intel, Killer…) çift tıkla. Wi-Fi kartına değil.",
        "<b>Gelişmiş</b> sekmesinde aşağıdaki tabloya göre ayarla.",
        "<b>Güç Yönetimi</b> sekmesinde üç kutuyu da işaretle ve <b>Tamam</b>'a bas.",
    ], [
        "Right-click Start › <b>Device Manager</b> › <b>Network adapters</b>.",
        "Double-click the Ethernet adapter (Realtek, Intel, Killer…), not the Wi-Fi one.",
        "On the <b>Advanced</b> tab, set the options as in the table below.",
        "On the <b>Power Management</b> tab, tick all three boxes and click <b>OK</b>.",
    ]))
    s.append(figure(fg["adv"], FC(T("Gelişmiş sekmesi (Realtek, Türkçe Windows). Sağdaki oklar her ayarın hedef değerini gösterir.",
                                     "Advanced tab (Realtek). The arrows show the target value for each setting."))))
    s.append(H3(T("Realtek kartlar", "Realtek adapters")))
    if L == "tr":
        rows = [["Türkçe Windows'taki adı", "İngilizce adı", "Değer"],
                ["Sihirli Paket Eşleştirme Uyanması", "Wake on Magic Packet", "<b>Etkin</b>"],
                ["Yerel Ağ Üzerinden Kapat <i>(kötü çeviri)</i>", "Shutdown Wake-On-Lan", "<b>Etkin</b>"],
                ["WOL &amp; Kapatma Bağlantı Hızı", "WOL &amp; Shutdown Link Speed", "<b>10 Mbps Önce</b>"],
                ["Enerji Tasarruflu Ethernet", "Energy-Efficient Ethernet", "<b>Devre Dışı</b>"],
                ["Advanced EEE", "Advanced EEE", "<b>Devre Dışı</b>"],
                ["Yeşil Ethernet", "Green Ethernet", "<b>Devre Dışı</b>"],
                ["Gigabit'i (PowerSaving) Otomatik", "Auto Disable Gigabit", "<b>Devre Dışı</b>"],
                ["Power Saving Mode", "Power Saving Mode", "<b>Devre Dışı</b>"],
                ["Desen eşleştirme uyanması", "Wake on pattern match", "Olduğu gibi bırak"]]
    else:
        rows = [["Setting", "Name on Turkish Windows", "Value"],
                ["Wake on Magic Packet", "Sihirli Paket Eşleştirme Uyanması", "<b>Enabled</b>"],
                ["Shutdown Wake-On-Lan", "Yerel Ağ Üzerinden Kapat", "<b>Enabled</b>"],
                ["WOL &amp; Shutdown Link Speed", "WOL &amp; Kapatma Bağlantı Hızı", "<b>10 Mbps First</b>"],
                ["Energy-Efficient Ethernet", "Enerji Tasarruflu Ethernet", "<b>Disabled</b>"],
                ["Advanced EEE", "Advanced EEE", "<b>Disabled</b>"],
                ["Green Ethernet", "Yeşil Ethernet", "<b>Disabled</b>"],
                ["Auto Disable Gigabit", "Gigabit'i (PowerSaving) Otomatik", "<b>Disabled</b>"],
                ["Power Saving Mode", "Power Saving Mode", "<b>Disabled</b>"],
                ["Wake on pattern match", "Desen eşleştirme uyanması", "Leave as is"]]
    s += table(rows, [64, 62, 44])
    s.append(H3(T("Intel kartlar", "Intel adapters")))
    rows = [T(["Ayar (İngilizce adı)", "Değer"], ["Setting", "Value"]),
            ["Wake on Magic Packet", T("<b>Etkin</b>", "<b>Enabled</b>")],
            ["Wake on Magic Packet from power off state / Shutdown Wake Up", T("<b>Etkin</b>", "<b>Enabled</b>")],
            ["Wake on Pattern Match", T("Etkin (genelde şart değil)", "Enabled (usually optional)")],
            ["Energy Efficient Ethernet", T("<b>Devre Dışı</b>", "<b>Disabled</b>")],
            ["Reduce link speed during system idle", T("<b>Devre Dışı</b>", "<b>Disabled</b>")]]
    s += table(rows, [120, 50])
    s.append(P(T(
        "Killer veya başka bir kartta da mantık aynı: <b>magic packet ile uyanma açık</b>, <b>enerji tasarrufu ayarları "
        "kapalı</b>. Windows'un kendi sürücüsü kapalı moddan uyandırmada bazen düzgün çalışmaz. Sorun yaşarsan sürücüyü "
        "bilgisayar üreticisinin sitesinden güncelle.",
        "Same logic for Killer or other adapters: <b>wake on magic packet on</b>, <b>power saving off</b>. The generic "
        "Windows driver sometimes fails to wake from shutdown. If so, install the driver from the manufacturer's site.")))
    s.append(figure(fg["pm"], FC(T("Güç Yönetimi sekmesi: üç kutu da işaretli olmalı.",
                                    "Power Management tab: all three boxes ticked."))))

    # 6 MAC
    s.append(H2("06", T("MAC ve IP adresini öğren", "Find the MAC and IP address")))
    s += ST(T([
        "Başlat'a sağ tıkla › <b>Terminal</b> ya da Komut İstemi.",
        "<font face='DVM'>ipconfig /all</font> yaz ve Enter'a bas.",
        "<b>Ethernet bağdaştırıcısı Ethernet</b> başlığı altındaki <b>Fiziksel Adres</b> ve <b>IPv4 Adresi</b> satırlarını not al.",
    ], [
        "Right-click Start › <b>Terminal</b> or Command Prompt.",
        "Type <font face='DVM'>ipconfig /all</font> and press Enter.",
        "Under <b>Ethernet adapter Ethernet</b>, note the <b>Physical Address</b> and <b>IPv4 Address</b>.",
    ]))
    s.append(figure(fg["term"], FC(T("1 MAC adresi, 2 IP adresi. Wi-Fi bölümündeki adres işe yaramaz.",
                                      "1 MAC address, 2 IP address. The Wi-Fi address won't work."))))
    s.append(callout(T(
        "MAC adresi kartın donanımına kayıtlıdır. Kablo takıp çıkarmak ya da yeniden başlatmak onu değiştirmez. USB "
        "Ethernet adaptörü ya da dock kullanırsan onun MAC'i farklı olur. MAC adresi gizli bir bilgi değildir, sadece "
        "yerel ağında işe yarar.",
        "The MAC is stored in the card's hardware. Replugging the cable or rebooting won't change it. A USB Ethernet "
        "adapter or dock has its own MAC. The MAC isn't secret and only matters on your local network.")))

    # 7 app
    s.append(H2("07", T("Telefon uygulaması", "Phone app")))
    steps = ST(T([
        "Taramayı kullanma, kapalı bilgisayar taramada görünmez. Cihazı <b>elle ekle</b> (kalem ya da + simgesi).",
        "<b>MAC adresi:</b> 06. adımdaki adres. Tire yerine iki nokta kullanabilirsin.",
        "<b>Uyandırma adresi:</b> IP'nin son kısmını <font face='DVM'>255</font> yap. Örneğin "
        "<font face='DVM'>192.168.1.x</font> ise <font face='DVM'>192.168.1.255</font>.",
        "<b>Port:</b> <font face='DVM'>9</font>.",
        "<b>Cihaz IP adresi</b> isteğe bağlı, sadece açık/kapalı göstergesi için.",
        "<b>Kaydet</b>'e bas.",
    ], [
        "Skip the scan, because a computer that is off won't show up. <b>Add the device manually</b> (pencil or + icon).",
        "<b>MAC address:</b> from step 06. Colons instead of dashes are fine.",
        "<b>Wake address:</b> your IP with the last part set to <font face='DVM'>255</font>, e.g. "
        "<font face='DVM'>192.168.1.255</font>.",
        "<b>Port:</b> <font face='DVM'>9</font>.",
        "<b>Device IP</b> is optional, used only for the online indicator.",
        "Tap <b>Save</b>.",
    ]))
    pc = [fg["phone"], Paragraph(FC(T("Elle cihaz ekleme ekranı.", "Manual add screen.")), cap)]
    g = Table([[steps, pc]], colWidths=[CW - 66 * mm, 66 * mm])
    g.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), 8), ("LEFTPADDING", (1, 0), (1, 0), 4)]))
    s.append(g)

    # 8 test
    s.append(H2("08", T("Test", "Test")))
    s.append(KeepTogether(ST(T([
        "Bilgisayarı <b>Başlat › Güç › Kapat</b> ile kapat. Adaptör ve Ethernet kablosu takılı kalsın.",
        "1 dakika bekle. Uygulamada cihaz <b>Çevrimdışı</b> görünmeli.",
        "Telefon aynı Wi-Fi'a bağlıyken cihazın <b>güç düğmesine</b> bas.",
        "Bilgisayar 5–10 saniye içinde açılmalı. Monte etmeden önce mutlaka test et.",
    ], [
        "Shut down via <b>Start › Power › Shut down</b>. Keep the charger and Ethernet cable plugged in.",
        "Wait 1 minute. The app should show the device as <b>Offline</b>.",
        "With the phone on the same Wi-Fi, tap the device's <b>power button</b>.",
        "The computer should start within 5–10 seconds. Always test before mounting it.",
    ]))))
    s.append(callout(T("<b>Başarılı!</b> Bundan sonra pil dolu da olsa boş da olsa bilgisayarı telefondan açabilirsin.",
                       "<b>Done!</b> From now on you can power the computer on from your phone, whatever the battery level."), "ok"))

    # 9 troubleshooting
    s.append(H2("09", T("Sorun giderme", "Troubleshooting")))
    rows = [T(["Belirti", "Olası sebep ve çözüm"], ["Symptom", "Likely cause and fix"]),
            [T("Kapatınca Ethernet ışıkları sönüyor", "Ethernet lights go dark after shutdown"),
             T("BIOS'ta WoL kapalı ya da ErP / Deep Sleep açık. Ya da adaptör takılı değil.",
               "WoL is off in BIOS, or ErP / Deep Sleep is still on. Or the charger is unplugged.")],
            [T("Uykudan uyanıyor, kapalıyken açılmıyor", "Wakes from sleep, not from shutdown"),
             T("Hızlı başlatma açık, Shutdown Wake-On-Lan kapalı ya da BIOS S5'ten uyandırmayı desteklemiyor.",
               "Fast Startup is on, Shutdown Wake-On-Lan is off, or the BIOS doesn't support S5 wake.")],
            [T("Çalışıyordu, artık çalışmıyor", "Used to work, now doesn't"),
             T("Bir Windows güncellemesi ayarları sıfırlamış olabilir. Bölüm 04 ve 05'i tekrar kontrol et.",
               "A Windows update may have reset settings. Recheck Sections 04 and 05.")],
            [T("Uygulama \"Çevrimdışı\" gösteriyor ama bilgisayar açık", "App shows \"Offline\" while the PC is on"),
             T("Normal. Windows Güvenlik Duvarı uygulamanın sorgularını yanıtlamıyor. Açmaya etkisi yok.",
               "Normal. Windows Firewall ignores the app's checks. Waking still works.")],
            [T("Hiç çalışmıyor", "Doesn't work at all"),
             T("MAC adresinin Ethernet'e ait olduğunu, uyandırma adresinin .255 ile bittiğini ve telefonun aynı ağda "
               "olduğunu kontrol et. BIOS'u güncelle. Bazı modeller WoL'u hiç desteklemez.",
               "Check that the MAC is the Ethernet one, the wake address ends in .255, and the phone is on the same "
               "network. Update the BIOS. Some models simply don't support WoL.")]]
    s += table(rows, [58, 112])

    # 10 alt
    s.append(H2("10", T("Alternatif: şarj takılınca açılma", "Alternative: power on with AC")))
    s.append(P(T(
        "Bazı BIOS'larda <b>Power On AC</b>, <b>AC Power Recovery</b>, <b>Restore on AC Power Loss</b> ya da "
        "<b>State After G3</b> adlı bir ayar bulunur. <b>S0 / Power On</b> yapılırsa bilgisayar elektrik geldiğinde "
        "kendiliğinden açılır. Adaptörü akıllı prize takarsan prizi kapatıp açarak bilgisayarı açabilirsin. Intel "
        "sistemlerde bu ayar genelde <b>PCH-IO Configuration</b> altında, Insyde BIOS'larda ise <b>ACPI Configuration › "
        "After G3</b> olarak geçer.",
        "Some BIOSes have <b>Power On AC</b>, <b>AC Power Recovery</b>, <b>Restore on AC Power Loss</b> or <b>State "
        "After G3</b>. Set to <b>S0 / Power On</b>, the computer starts by itself when power returns. With the charger "
        "on a smart plug, you can switch it on remotely. On Intel systems it's usually under <b>PCH-IO Configuration</b>, "
        "and on Insyde BIOSes under <b>ACPI Configuration › After G3</b>.")))
    s.append(callout(T(
        "<b>Laptoplarda dikkat:</b> Bu ayar sadece elektriğin tamamen kesildiği durumda (G3) çalışır. Pil biraz bile "
        "şarj tutuyorsa laptop G3'e düşmez ve açılmaz. Pil bitmişken çalışır, şarj olunca çalışmaz. Laptoplar için WoL "
        "çok daha güvenilir.",
        "<b>Laptop caveat:</b> this only works after a complete power loss (G3). If the battery holds any charge, the "
        "laptop never reaches G3 and won't start. It works while the battery is dead and stops once it recharges. For "
        "laptops, WoL is far more reliable."), "warn"))
    s.append(callout(T(
        "<b>Pil güvenliği:</b> Eski piller şişebilir. Alt kapakta kabarma ya da touchpad'in yukarı itildiğini fark "
        "edersen bilgisayarı kullanma ve pili güvenli şekilde söktür.",
        "<b>Battery safety:</b> old batteries can swell. If the bottom cover bulges or the touchpad lifts, stop using "
        "the computer and have the battery removed safely."), "warn"))
    s.append(KeepTogether([H2("11", T("Bu rehber hakkında", "About this guide"))] + BL(T([
        "<b>Sorumluluk:</b> Ayarları değiştirmek kendi sorumluluğundadır. Değiştirmeden önce BIOS ekranının fotoğrafını çek ve emin olmadığın ayara dokunma.",
        "<b>Bağımsızlık:</b> Bu rehber hiçbir üreticiyle bağlantılı değildir. Marka adları sahiplerine aittir. Ekranlar temsili çizimlerdir.",
        "<b>Lisans:</b> CC BY 4.0. Kaynak göstererek paylaşabilir ve uyarlayabilirsin.",
        "<b>Hazırlanışı:</b> Rehber, gerçek bir kurulum sırasında Claude (yapay zekâ) yardımıyla hazırlandı.",
    ], [
        "<b>Disclaimer:</b> you change settings at your own risk. Photograph the BIOS screen first and leave anything you're unsure of alone.",
        "<b>Independence:</b> not affiliated with any manufacturer. Brand names belong to their owners. Screens are illustrations.",
        "<b>License:</b> CC BY 4.0. You may share and adapt it with attribution.",
        "<b>How it was made:</b> written with the help of Claude (AI) during a real setup.",
    ]))))
    return s


# --------------------------------------------------------------- page decoration
def cover(c, d):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, PH * 0.42, PW, PH * 0.58, fill=1, stroke=0)
    c.setFillColor(ACC); c.rect(0, PH * 0.42, PW, 4, fill=1, stroke=0)
    # decorative rings
    c.setStrokeColor(colors.HexColor("#22406E")); c.setLineWidth(1.2)
    for r in (60, 95, 130, 165):
        c.circle(PW - 40 * mm, PH - 70 * mm, r, fill=0, stroke=1)
    c.setStrokeColor(colors.white); c.setLineWidth(5)
    cx, cy = PW - 40 * mm, PH - 70 * mm
    c.arc(cx - 26, cy - 26, cx + 26, cy + 26, 125, 290); c.line(cx, cy + 32, cx, cy + 6)
    c.setFillColor(colors.HexColor("#8FB3FF")); c.setFont("DVB", 10)
    c.drawString(LM, PH - 40 * mm, "REHBER  ·  GUIDE")
    c.setFillColor(colors.white); c.setFont("DVB", 44)
    c.drawString(LM, PH - 62 * mm, "Wake-on-LAN")
    c.setFont("DV", 15)
    c.drawString(LM, PH - 74 * mm, "Bilgisayarı telefondan açma rehberi")
    c.setFillColor(colors.HexColor("#B9C8E3")); c.setFont("DV", 12.5)
    c.drawString(LM, PH - 83 * mm, "Power on your PC from your phone")
    # chips
    x = LM; y = PH * 0.42 + 26 * mm
    for t in ("BIOS", "Windows 10 / 11", "Android · iOS", "TR · EN"):
        w = c.stringWidth(t, "DVB", 9) + 16
        c.setFillColor(colors.HexColor("#22406E")); c.roundRect(x, y, w, 18, 9, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("DVB", 9); c.drawString(x + 8, y + 5.5, t); x += w + 6
    # lower info
    c.setFillColor(INK); c.setFont("DVB", 12); c.drawString(LM, PH * 0.42 - 20 * mm, "İçerik / Contents")
    items = [("01", "Nasıl çalışır", "How it works"), ("03", "BIOS · 12 marka", "BIOS · 12 brands"),
             ("04–05", "Windows ayarları", "Windows settings"), ("06–08", "MAC, uygulama, test", "MAC, app, test"),
             ("09–11", "Sorun giderme, alternatif, lisans", "Troubleshooting, alternative, license")]
    yy = PH * 0.42 - 32 * mm
    for n, tr, en in items:
        c.setFillColor(ACC); c.setFont("DVB", 11); c.drawString(LM, yy, n)
        c.setFillColor(INK); c.setFont("DV", 10.5); c.drawString(LM + 22 * mm, yy, tr)
        c.setFillColor(MUTED); c.setFont("DVI", 9.5); c.drawString(LM + 85 * mm, yy, en)
        yy -= 9 * mm
    c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(LM, 22 * mm, PW - RM, 22 * mm)
    c.setFillColor(MUTED); c.setFont("DV", 8.5)
    c.drawString(LM, 15 * mm, "Örnek cihaz / Reference device: MSI GF63 Thin 9SC · Realtek PCIe GbE · Windows 11")
    c.restoreState()


def page(c, d):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, PH - 11 * mm, PW, 11 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("DVB", 8.5); c.drawString(LM, PH - 7 * mm, "Wake-on-LAN")
    c.setFillColor(colors.HexColor("#8FB3FF")); c.setFont("DV", 8.5)
    c.drawRightString(PW - RM, PH - 7 * mm, STATE["part"])
    c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(LM, 14 * mm, PW - RM, 14 * mm)
    c.setFillColor(MUTED); c.setFont("DV", 8)
    c.drawString(LM, 9.5 * mm, "Wake-on-LAN · Rehber / Guide")
    c.setFillColor(NAVY); c.setFont("DVB", 9); c.drawRightString(PW - RM, 9.5 * mm, str(d.page))
    c.restoreState()


doc = Doc("../Wake-on-LAN-Rehberi.pdf", pagesize=A4, title="Wake-on-LAN Rehberi / Guide",
          author="Wake-on-LAN Guide", leftMargin=LM, rightMargin=RM, topMargin=20 * mm, bottomMargin=20 * mm)
fr = Frame(LM, 20 * mm, CW, PH - 20 * mm - 18 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate("cover", [Frame(LM, 20 * mm, CW, 20 * mm, id="c")], onPage=cover),
                      PageTemplate("main", [fr], onPageEnd=page)])

story = [NextPageTemplate("main"), Spacer(1, 1), PageBreak(), SetPart("")]
tc = TableOfContents(); tc.levelStyles = [toc1, toc2]; tc.dotsMinLevel = 1
hd = Paragraph("İçindekiler <font color='#6B7385' size='14'>/ Contents</font>", partT)
story += [hd, Spacer(1, 6), tc, PageBreak()]
story += section("tr") + [PageBreak()] + section("en")
doc.multiBuild(story)
print("ok")
