import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# Tarayici eklentilerinin URL kesmesini onlemek icin parcali adresler
u1 = "https://" + "iptv-org.github.io/iptv/countries/tr.m3u"
u2 = "https://" + "https://githubusercontent.com"

lines = []
for url in [u1, u2]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, context=ctx, timeout=20).read().decode("utf-8", errors="ignore")
        if "#EXTINF" in data:
            lines = data.splitlines()
            break
    except Exception:
        pass

koza_url = "https://" + "https://www.youtube.com/watch?v=Upe7kEomEO0"
cem_url = "https://" + "https://blutv.com"

sabit_linkler = {
    "koza tv": ('#EXTINF:-1 tvg-id="KozaTV.tr" group-title="Ulusal",Koza TV', koza_url),
    "cem tv": ('#EXTINF:-1 tvg-id="CemTV.tr" group-title="Ulusal",Cem TV', cem_url)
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
        for j in range(i + 1, min(i + 5, len(lines))):
            if lines[j].startswith("http"):
                kanallar.append((isim, temizle(isim), lines[i], lines[j].strip()))
                break

eklenen_linkler = set()
with open("liste.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
    for alternatifler in sirali_kanallar:
        ana_isim = alternatifler[0]
        bulundu = False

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

        if not bulundu and ana_isim in sabit_linkler:
            info, link = sabit_linkler[ana_isim]
            f.write(f"{info}\n{link}\n")
