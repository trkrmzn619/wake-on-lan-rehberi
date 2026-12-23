"""Vector illustrations for the Wake-on-LAN guide (drawn with reportlab canvas)."""
from reportlab.platypus import Flowable
from reportlab.lib import colors
from reportlab.lib.units import mm

NAVY = colors.HexColor("#13294B")
ACC = colors.HexColor("#2F6FED")
GREEN = colors.HexColor("#17A673")
ORANGE = colors.HexColor("#E8912D")
INK = colors.HexColor("#1E2430")
MUTED = colors.HexColor("#6B7385")
LINE = colors.HexColor("#C9D2E0")
WINBG = colors.HexColor("#F3F3F3")
WINSEL = colors.HexColor("#0067C0")


class Fig(Flowable):
    def __init__(self, w, h, fn, L="tr"):
        super().__init__()
        self.width, self.height, self.fn, self.L = w, h, fn, L

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        self.fn(self.canv, self.width, self.height, self.L)


def T(L, tr, en):
    return tr if L == "tr" else en


def rr(c, x, y, w, h, r=3, fill=None, stroke=None, lw=1, dash=None):
    c.saveState()
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke); c.setLineWidth(lw)
    if dash:
        c.setDash(*dash)
    c.roundRect(x, y, w, h, r, fill=1 if fill is not None else 0, stroke=1 if stroke is not None else 0)
    c.restoreState()


def tx(c, x, y, s, size=8, font="DV", color=INK, anchor="l"):
    c.saveState(); c.setFont(font, size); c.setFillColor(color)
    {"l": c.drawString, "c": c.drawCentredString, "r": c.drawRightString}[anchor](x, y, s)
    c.restoreState()


def badge(c, x, y, n, color=GREEN, r=6):
    c.saveState(); c.setFillColor(color); c.circle(x, y, r, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("DVB", r * 1.25)
    c.drawCentredString(x, y - r * 0.43, str(n)); c.restoreState()


def hl(c, x, y, w, h, color=GREEN, lw=1.6):
    rr(c, x, y, w, h, 2.5, stroke=color, lw=lw)


def checkbox(c, x, y, on, s=7):
    rr(c, x, y, s, s, 1.2, fill=WINSEL if on else colors.white, stroke=WINSEL if on else MUTED, lw=0.8)
    if on:
        c.saveState(); c.setStrokeColor(colors.white); c.setLineWidth(1.2)
        p = c.beginPath(); p.moveTo(x + 1.5, y + 3.6); p.lineTo(x + 3, y + 2); p.lineTo(x + 5.6, y + 5.2)
        c.drawPath(p, stroke=1, fill=0); c.restoreState()


def arrow(c, x1, y1, x2, y2, color=ACC, lw=1.6, dash=None):
    import math
    c.saveState(); c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(lw)
    if dash: c.setDash(*dash)
    c.line(x1, y1, x2 - (6 if x2 > x1 else -6), y2)
    c.setDash()
    a = math.atan2(y2 - y1, x2 - x1); L = 7
    p = c.beginPath(); p.moveTo(x2, y2)
    p.lineTo(x2 - L * math.cos(a - 0.4), y2 - L * math.sin(a - 0.4))
    p.lineTo(x2 - L * math.cos(a + 0.4), y2 - L * math.sin(a + 0.4)); p.close()
    c.drawPath(p, fill=1, stroke=0); c.restoreState()


def win_frame(c, x, y, w, h, title):
    rr(c, x + 2, y - 2, w, h, 6, fill=colors.HexColor("#00000018"))
    rr(c, x, y, w, h, 6, fill=WINBG, stroke=colors.HexColor("#BFC5CF"), lw=0.8)
    c.saveState(); c.setFillColor(colors.white)
    p = c.beginPath(); p.roundRect(x, y + h - 20, w, 20, 6); c.clipPath(p, stroke=0)
    c.rect(x, y + h - 20, w, 20, fill=1, stroke=0); c.restoreState()
    tx(c, x + 10, y + h - 13.5, title, 8.2, "DV")
    for i, ch in enumerate(["×", "□", "–"]):
        tx(c, x + w - 12 - i * 18, y + h - 14, ch, 9, "DV", MUTED, "c")


# ------------------------------------------------------------------ figures
def network(c, w, h, L):
    rr(c, 0, 0, w, h, 8, fill=colors.HexColor("#F4F7FC"))
    cy = h / 2 + 4
    # phone
    px = 30
    rr(c, px, cy - 34, 34, 64, 6, fill=NAVY)
    rr(c, px + 3, cy - 27, 28, 50, 3, fill=colors.white)
    rr(c, px + 7, cy - 8, 20, 14, 7, fill=ACC)
    c.saveState(); c.setStrokeColor(colors.white); c.setLineWidth(1.4)
    c.arc(px + 12, cy - 6, px + 22, cy + 4, 120, 300); c.line(px + 17, cy + 5, px + 17, cy); c.restoreState()
    tx(c, px + 17, cy - 48, T(L, "Telefon (uygulama)", "Phone (app)"), 8.5, "DVB", INK, "c")
    # router
    rx = w / 2 - 34
    rr(c, rx, cy - 12, 68, 22, 4, fill=NAVY)
    for i in range(4):
        c.setFillColor(colors.HexColor("#5BE39B")); c.circle(rx + 12 + i * 9, cy - 1, 1.8, fill=1, stroke=0)
    c.setStrokeColor(NAVY); c.setLineWidth(2.2)
    c.line(rx + 10, cy + 10, rx + 4, cy + 28); c.line(rx + 58, cy + 10, rx + 64, cy + 28)
    tx(c, rx + 34, cy - 26, T(L, "Modem / Router", "Router"), 8.5, "DVB", INK, "c")
    # laptop
    lx = w - 120
    rr(c, lx + 10, cy - 10, 80, 50, 3, fill=NAVY)
    rr(c, lx + 14, cy - 6, 72, 42, 2, fill=colors.HexColor("#2B4A7A"))
    c.saveState(); c.setStrokeColor(colors.white); c.setLineWidth(2.2)
    c.arc(lx + 41, cy + 3, lx + 59, cy + 21, 120, 300); c.line(lx + 50, cy + 22, lx + 50, cy + 12); c.restoreState()
    p = c.beginPath(); p.moveTo(lx, cy - 18); p.lineTo(lx + 100, cy - 18); p.lineTo(lx + 92, cy - 10)
    p.lineTo(lx + 8, cy - 10); p.close(); c.setFillColor(colors.HexColor("#3B4E6E")); c.drawPath(p, fill=1, stroke=0)
    tx(c, lx + 50, cy - 31, T(L, "Bilgisayar (kapalı)", "Computer (off)"), 8.5, "DVB", INK, "c")
    tx(c, lx + 50, cy - 42, "MAC 00:D8:61:XX:XX:XX", 7.5, "DVM", MUTED, "c")
    # arrows
    arrow(c, px + 44, cy, rx - 8, cy, ACC, 1.8, (4, 3))
    tx(c, (px + 44 + rx - 8) / 2, cy + 8, "Wi-Fi", 7.5, "DVB", ACC, "c")
    tx(c, (px + 44 + rx - 8) / 2, cy - 14, T(L, "sihirli paket", "magic packet"), 7.5, "DVI", MUTED, "c")
    arrow(c, rx + 76, cy, lx - 4, cy, GREEN, 2.2)
    tx(c, (rx + 76 + lx - 4) / 2, cy + 8, T(L, "Ethernet kablosu", "Ethernet cable"), 7.5, "DVB", GREEN, "c")
    tx(c, (rx + 76 + lx - 4) / 2, cy - 14, T(L, "kart paketi dinler", "card listens"), 7.5, "DVI", MUTED, "c")


def bios(c, w, h, L):
    rr(c, 0, 0, w, h, 6, fill=colors.HexColor("#1A1A1A"))
    x, y, W, H = 8, 8, w - 16, h - 16
    blue = colors.HexColor("#2457C5"); gray = colors.HexColor("#E3E6EA")
    c.setFillColor(blue); c.rect(x, y + H - 30, W, 30, fill=1, stroke=0)
    tx(c, x + W / 2, y + H - 12, "Aptio Setup Utility – American Megatrends", 8, "DVM", colors.white, "c")
    tabs = ["Main", "Advanced", "Security", "Boot", "Save & Exit"]; tx0 = x + 14
    for t in tabs:
        tw = len(t) * 5.2 + 10
        if t == "Advanced":
            c.setFillColor(gray); c.rect(tx0 - 4, y + H - 30, tw, 12, fill=1, stroke=0)
            tx(c, tx0 + 1, y + H - 27, t, 7.5, "DVM", blue)
        else:
            tx(c, tx0 + 1, y + H - 27, t, 7.5, "DVM", colors.white)
        tx0 += tw + 4
    c.setFillColor(gray); c.rect(x, y + 14, W, H - 44, fill=1, stroke=0)
    c.setFillColor(blue); c.rect(x, y, W, 14, fill=1, stroke=0)
    tx(c, x + W / 2, y + 4, "F9: Optimized Defaults    F10: Save & Exit    ESC: Exit", 6.8, "DVM", colors.white, "c")
    split = x + W * 0.72
    c.setStrokeColor(blue); c.setLineWidth(0.8); c.line(split, y + 18, split, y + H - 34)
    rows = [("Intel(R) SpeedStep(tm)", "[Enabled]", 0), ("ERP lot 3 support", "[Disabled]", 2),
            ("Wake up On Lan S5 support", "[Enabled]", 1), ("Backslash/ALT GR Key Swap", "[Disabled]", 0),
            ("Hyper-Threading", "[Enabled]", 0), ("C states", "[Enabled]", 0),
            ("► PCH-IO Configuration", "", 0)]
    ry = y + H - 48
    for lab, val, b in rows:
        col = colors.white if b == 1 else blue
        if b == 1:
            c.setFillColor(blue); c.rect(x + 8, ry - 3.5, split - x - 16, 12, fill=1, stroke=0)
        tx(c, x + 14, ry, lab, 7.4, "DVM", col)
        tx(c, x + W * 0.5, ry, val, 7.4, "DVM", col)
        if b:
            hl(c, x + 6, ry - 5, split - x - 12, 15, GREEN)
            badge(c, split - 14, ry + 2.5, b)
        ry -= 16
    tx(c, split + 8, y + H - 48, T(L, "Kapalıyken ağdan", "Wake from S5"), 6.8, "DV", blue)
    tx(c, split + 8, y + H - 58, T(L, "uyandırmayı", "(power off)"), 6.8, "DV", blue)
    tx(c, split + 8, y + H - 68, T(L, "etkinleştirir.", "over LAN."), 6.8, "DV", blue)


def fast_startup(c, w, h, L):
    win_frame(c, 0, 4, w - 4, h - 6, T(L, "Sistem Ayarları", "System Settings"))
    x0, top = 14, h - 34
    tx(c, x0, top, T(L, "Güç düğmelerini tanımlayın ve parola korumasını açın", "Define power buttons and turn on password protection"), 9.5, "DV", NAVY)
    c.saveState(); c.setFillColor(colors.HexColor("#F2C230")); c.rect(x0, top - 20, 7, 8, fill=1, stroke=0); c.restoreState()
    tx(c, x0 + 11, top - 19, T(L, "Şu anda kullanılamayan ayarları değiştir", "Change settings that are currently unavailable"), 8, "DV", WINSEL)
    hl(c, x0 - 3, top - 24, 210, 14, ORANGE); badge(c, x0 + 215, top - 17, 1, ORANGE)
    tx(c, x0, top - 42, T(L, "Kapatma ayarları", "Shutdown settings"), 8.5, "DVB")
    items = [(T(L, "Hızlı başlatmayı aç (önerilir)", "Turn on fast startup (recommended)"), False, True),
             (T(L, "Uyku", "Sleep"), True, False), (T(L, "Hazırda beklet", "Hibernate"), False, False),
             (T(L, "Kilitle", "Lock"), True, False)]
    yy = top - 58
    for lab, on, mark in items:
        checkbox(c, x0 + 4, yy - 1, on); tx(c, x0 + 16, yy, lab, 8)
        if mark:
            hl(c, x0, yy - 4, 200, 14, GREEN); badge(c, x0 + 206, yy + 3, 2)
            tx(c, x0 + 216, yy, T(L, "← işareti kaldır", "← untick"), 7.5, "DVB", GREEN)
        yy -= 15
    rr(c, w - 120, 14, 100, 16, 3, fill=WINSEL)
    tx(c, w - 70, 19, T(L, "Değişiklikleri kaydet", "Save changes"), 7.5, "DV", colors.white, "c")
    badge(c, w - 128, 22, 3, ORANGE)


def nic_adv(c, w, h, L, tr_names=True):
    win_frame(c, 0, 4, w - 4, h - 6, "Realtek PCIe GbE Family Controller " + T(L, "Özellikleri", "Properties"))
    tabs = T(L, ["Genel", "Gelişmiş", "Sürücü", "Ayrıntılar", "Güç Yönetimi"],
             ["General", "Advanced", "Driver", "Details", "Power Management"])
    xx = 12; ty = h - 40
    for t in tabs:
        tw = c.stringWidth(t, "DV", 7.8) + 12
        if t in ("Gelişmiş", "Advanced"):
            rr(c, xx - 2, ty - 5, tw, 15, 2, fill=colors.white, stroke=LINE, lw=0.6)
        tx(c, xx + 4, ty, t, 7.8, "DVB" if t in ("Gelişmiş", "Advanced") else "DV")
        xx += tw + 2
    tx(c, 14, ty - 22, T(L, "Özellik:", "Property:"), 7.8)
    lx, ly, lw_, lh = 14, 20, w * 0.52, ty - 48
    rr(c, lx, ly, lw_, lh, 1, fill=colors.white, stroke=MUTED, lw=0.6)
    props = T(L, [("Advanced EEE", "D"), ("Enerji Tasarruflu Ethernet", "D"), ("Gigabit'i (PowerSaving) Otomatik", "D"),
                  ("Power Saving Mode", "D"), ("Sihirli Paket Eşleştirme Uyanması", "E"),
                  ("WOL & Kapatma Bağlantı Hızı", "10"), ("Yerel Ağ Üzerinden Kapat", "E"), ("Yeşil Ethernet", "D")],
              [("Advanced EEE", "D"), ("Auto Disable Gigabit", "D"), ("Energy-Efficient Ethernet", "D"),
               ("Green Ethernet", "D"), ("Power Saving Mode", "D"), ("Shutdown Wake-On-Lan", "E"),
               ("Wake on Magic Packet", "E"), ("WOL & Shutdown Link Speed", "10")])
    sel = T(L, "Sihirli Paket Eşleştirme Uyanması", "Wake on Magic Packet")
    yy = ly + lh - 13
    vals = {"D": T(L, "Devre Dışı", "Disabled"), "E": T(L, "Etkin", "Enabled"), "10": T(L, "10 Mbps Önce", "10 Mbps First")}
    for name, v in props:
        if name == sel:
            c.setFillColor(WINSEL); c.rect(lx + 1, yy - 3.5, lw_ - 2, 12, fill=1, stroke=0)
            tx(c, lx + 5, yy, name, 7.6, "DV", colors.white)
        else:
            tx(c, lx + 5, yy, name, 7.6)
        col = GREEN if v != "D" else ORANGE
        tx(c, lx + lw_ + 8, yy, "→ " + vals[v], 7.4, "DVB", col)
        yy -= 13.5
    vx = w * 0.80
    tx(c, vx, ty - 22, T(L, "Değer:", "Value:"), 7.8)
    rr(c, vx, ty - 42, w - vx - 18, 15, 1, fill=colors.white, stroke=MUTED, lw=0.6)
    tx(c, vx + 5, ty - 37, T(L, "Etkin", "Enabled"), 7.8); tx(c, w - 26, ty - 37, "▾", 8, "DV", INK, "c")
    hl(c, vx - 3, ty - 45, w - vx - 12, 21, GREEN)


def nic_pm(c, w, h, L):
    win_frame(c, 0, 4, w - 4, h - 6, "Realtek PCIe GbE Family Controller " + T(L, "Özellikleri", "Properties"))
    tabs = T(L, ["Genel", "Gelişmiş", "Sürücü", "Güç Yönetimi"], ["General", "Advanced", "Driver", "Power Management"])
    xx = 12; ty = h - 40
    for t in tabs:
        tw = c.stringWidth(t, "DV", 7.8) + 12
        on = t in ("Güç Yönetimi", "Power Management")
        if on: rr(c, xx - 2, ty - 5, tw, 15, 2, fill=colors.white, stroke=LINE, lw=0.6)
        tx(c, xx + 4, ty, t, 7.8, "DVB" if on else "DV"); xx += tw + 2
    items = T(L, ["Güç tasarrufu için bilgisayarın bu aygıtı kapatmasına izin ver",
                  "Bu aygıtın bilgisayarı uyandırmasına izin ver",
                  "Yalnızca sihirli paket bilgisayarı uyandırabilir"],
              ["Allow the computer to turn off this device to save power",
               "Allow this device to wake the computer",
               "Only allow a magic packet to wake the computer"])
    yy = ty - 26
    for i, it in enumerate(items):
        ind = 12 if i == 2 else 0
        checkbox(c, 18 + ind, yy - 1, True); tx(c, 30 + ind, yy, it, 7.8)
        yy -= 17
    hl(c, 12, yy + 10, w - 34, 52, GREEN); badge(c, w - 20, yy + 36, "✓")
    tx(c, 18, yy - 6, "", 1)
    rr(c, w - 140, 14, 55, 15, 3, fill=WINSEL); tx(c, w - 112, 19, T(L, "Tamam", "OK"), 7.6, "DV", colors.white, "c")
    rr(c, w - 80, 14, 55, 15, 3, fill=colors.white, stroke=MUTED, lw=0.6); tx(c, w - 52, 19, T(L, "İptal", "Cancel"), 7.6, "DV", INK, "c")


def terminal(c, w, h, L):
    rr(c, 0, 0, w, h, 6, fill=colors.HexColor("#0C0C0C"))
    c.saveState(); c.setFillColor(colors.HexColor("#202020"))
    p = c.beginPath(); p.roundRect(0, h - 18, w, 18, 6); c.clipPath(p, stroke=0); c.rect(0, h - 18, w, 18, fill=1, stroke=0); c.restoreState()
    tx(c, 10, h - 12, "Windows PowerShell", 7.5, "DV", colors.HexColor("#CCCCCC"))
    g = colors.HexColor("#CCCCCC")
    lines = T(L, [
        ("PS C:\\> ipconfig /all", "cmd"), ("", ""),
        ("Ethernet bağdaştırıcısı Ethernet:", "hdr"), ("", ""),
        ("   Açıklama . . . . . . . . . . : Realtek PCIe GbE Family Controller", ""),
        ("   Fiziksel Adres . . . . . . . : 00-D8-61-XX-XX-XX", "mac"),
        ("   DHCP Etkin . . . . . . . . . : Evet", ""),
        ("   IPv4 Adresi. . . . . . . . . : 192.168.1.140(Tercih edilen)", "ip"),
        ("   Alt Ağ Maskesi . . . . . . . : 255.255.255.0", ""), ("", ""),
        ("Kablosuz LAN bağdaştırıcısı Wi-Fi:", "dim"),
        ("   Fiziksel Adres . . . . . . . : 24-3F-75-XX-XX-XX", "dim")],
        [("PS C:\\> ipconfig /all", "cmd"), ("", ""),
         ("Ethernet adapter Ethernet:", "hdr"), ("", ""),
         ("   Description . . . . . . . . : Realtek PCIe GbE Family Controller", ""),
         ("   Physical Address. . . . . . : 00-D8-61-XX-XX-XX", "mac"),
         ("   DHCP Enabled. . . . . . . . : Yes", ""),
         ("   IPv4 Address. . . . . . . . : 192.168.1.140(Preferred)", "ip"),
         ("   Subnet Mask . . . . . . . . : 255.255.255.0", ""), ("", ""),
         ("Wireless LAN adapter Wi-Fi:", "dim"),
         ("   Physical Address. . . . . . : 24-3F-75-XX-XX-XX", "dim")])
    yy = h - 34
    for s, k in lines:
        col = {"cmd": colors.HexColor("#F2F2F2"), "hdr": colors.HexColor("#FFD866"), "dim": colors.HexColor("#5A5A5A")}.get(k, g)
        tx(c, 12, yy, s, 7.3, "DVM", col)
        if k == "mac":
            hl(c, 8, yy - 4, w - 70, 13, GREEN); badge(c, w - 50, yy + 2.5, 1)
            tx(c, w - 40, yy, "MAC", 7.5, "DVB", colors.HexColor("#5BE39B"))
        if k == "ip":
            hl(c, 8, yy - 4, w - 70, 13, ACC); badge(c, w - 50, yy + 2.5, 2, ACC)
            tx(c, w - 40, yy, "IP", 7.5, "DVB", colors.HexColor("#8FB3FF"))
        if k == "dim" and s.strip().startswith(("Fiziksel", "Physical")):
            tx(c, w - 62, yy, T(L, "✗ Wi-Fi değil", "✗ not Wi-Fi"), 7, "DVB", colors.HexColor("#E06C6C"))
        yy -= 11.5


def phone(c, w, h, L):
    pw, ph = w - 8, h - 4; x, y = 4, 2
    rr(c, x, y, pw, ph, 16, fill=colors.HexColor("#111318"))
    sx, sy, sw, sh = x + 6, y + 8, pw - 12, ph - 16
    rr(c, sx, sy, sw, sh, 11, fill=colors.HexColor("#25272D"))
    c.setFillColor(colors.HexColor("#111318")); c.circle(x + pw / 2, y + ph - 12, 2.5, fill=1, stroke=0)
    tx(c, sx + 10, sy + sh - 26, "×", 11, "DV", colors.white)
    tx(c, sx + 26, sy + sh - 26, T(L, "Yeni cihaz", "New device"), 10, "DV", colors.white)
    tx(c, sx + sw - 10, sy + sh - 26, T(L, "Kaydet", "Save"), 7.5, "DVB", colors.HexColor("#8FB3FF"), "r")
    fields = [(T(L, "Cihaz adı", "Device name"), "MSI", 0),
              (T(L, "MAC adresi", "MAC address"), "00:D8:61:XX:XX:XX", 1),
              (T(L, "Uyandırma adresi", "Wake address"), "192.168.1.255", 2),
              (T(L, "Uyandırma paketi · Port", "Wake packet · Port"), "9", 3)]
    fy = sy + sh - 62
    for lab, val, b in fields:
        rr(c, sx + 10, fy, sw - 20, 24, 4, stroke=colors.HexColor("#8A8F99"), lw=0.6)
        c.setFillColor(colors.HexColor("#25272D")); c.rect(sx + 16, fy + 21, c.stringWidth(lab, "DV", 6.2) + 6, 6, fill=1, stroke=0)
        tx(c, sx + 19, fy + 22, lab, 6.2, "DV", colors.HexColor("#B8BCC6"))
        tx(c, sx + 18, fy + 8, val, 8.2, "DVM" if b else "DV", colors.white)
        if b:
            hl(c, sx + 7, fy - 3, sw - 14, 34, GREEN); badge(c, sx + sw - 6, fy + 28, b)
        fy -= 40
    rr(c, sx + 10, sy + 14, sw - 20, 20, 10, fill=colors.HexColor("#8FB3FF"))
    tx(c, sx + sw / 2, sy + 21, T(L, "Kaydet", "Save"), 8, "DVB", NAVY, "c")


def figures(L):
    W = 170 * mm
    return {
        "network": Fig(W, 46 * mm, network, L),
        "bios": Fig(W, 66 * mm, bios, L),
        "fast": Fig(W, 60 * mm, fast_startup, L),
        "adv": Fig(W, 72 * mm, nic_adv, L),
        "pm": Fig(W, 52 * mm, nic_pm, L),
        "term": Fig(W, 62 * mm, terminal, L),
        "phone": Fig(62 * mm, 100 * mm, phone, L),
    }
