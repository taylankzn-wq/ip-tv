import urllib.request
import re

urls = [
    "https://github.io",
    "https://githubusercontent.com"
]

lines = []
for url in urls:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=15).read().decode("utf-8")
        if "#EXTINF" in data:
            lines = data.splitlines()
            break
    except Exception:
        pass

# Ana listede olmayan kanallar icin dogrudan .m3u8 akis linkleri
sabit_linkler = {
    "cem tv": ('#EXTINF:-1 tvg-id="CemTV.tr" group-title="Ulusal",Cem TV', "https://blutv.com"),
    "koza tv": ('#EXTINF:-1 tvg-id="KozaTV.tr" group-title="Ulusal",Koza TV', "https://artidijitalmedya.com")
}

sirali_kanallar = [
    ["trt 1", "trt1"],
    ["trt haber"],
    ["trt spor"],
    ["trt belgesel"],
    ["show tv"],
    ["atv"],
    ["kanal d"],
    ["star tv"],
    ["now", "now tv"],
    ["kanal 7"],
    ["tv8", "tv 8"],
    ["tv8.5", "tv 8.5", "tv8,5"],
    ["dmax"],
    ["teve2"],
    ["koza tv"],
    ["sözcü tv", "sozcu tv"],
    ["halk tv"],
    ["ilke tv"],
    ["cnn türk", "cnn turk"],
    ["habertürk", "haberturk", "haber türk"],
    ["ntv"],
    ["cem tv"],
    ["sercem tv"],
    ["doğu anadolu tv", "d anadolu tv", "d. anadolu tv"],
    ["can tv"],
    ["yıldız tv", "yildiz tv", "yıldız en", "yildiz en"]
]

def temizle(metin):
    metin = re.sub(r"\(.*?\)|\[.*?\]", "", metin)
    tr_map = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosucgiosu")
    return re.sub(r"[^a-z0-9]", "", metin.translate(tr_map).lower())

kanallar = []
for i in range(len(lines)):
    if lines[i].startswith("#EXTINF"):
        isim = lines[i].split(",")[-1].strip()
        if i + 1 < len(lines) and lines[i+1].startswith("http"):
            kanallar.append((isim, temizle(isim), lines[i], lines[i+1]))

eklenen_linkler = set()
with open("liste.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
    for alternatifler in sirali_kanallar:
        ana_isim = alternatifler[0]
        bulundu = False

        # 1. Oncelik: Ana kaynakta (iptv-org) varsa oradan al
        for alt in alternatifler:
            aranan = temizle(alt)
            for isim, t_isim, info, link in kanallar:
                if aranan == t_isim and link not in eklenen_linkler:
                    f.write(f"{info}\n{link}\n")
                    eklenen_linkler.add(link)
                    bulundu = True
                    break
            if bulundu:
                break

        if not bulundu:
            for alt in alternatifler:
                aranan = temizle(alt)
                for isim, t_isim, info, link in kanallar:
                    if aranan in t_isim and link not in eklenen_linkler:
                        f.write(f"{info}\n{link}\n")
                        eklenen_linkler.add(link)
                        bulundu = True
                        break
                if bulundu:
                    break

        # 2. Oncelik: Ana kaynakta yoksa sabit_linkler sozlugunden ekle
        if not bulundu and ana_isim in sabit_linkler:
            info, link = sabit_linkler[ana_isim]
            f.write(f"{info}\n{link}\n")
