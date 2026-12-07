import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

p1 = "https" + "://"
p2 = "raw.githubusercontent." + "com/"
p3 = "merihfiliz/m3u-tv-list/"
p4 = "main/tr-tv.m3u"
kaynak_url = p1 + p2 + p3 + p4

epg1 = p1 + "tr-tv.merihfiliz." + "workers.dev/kick-epg.xml"
epg2 = p1 + "tr-tv.merihfiliz." + "workers.dev/tv-epg.xml.gz"
epg_baslik = f'#EXTM3U x-tvg-url="{epg1},{epg2}"'

lines = []
try:
    req = urllib.request.Request(kaynak_url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, context=ctx, timeout=20).read().decode("utf-8", errors="ignore")
    lines = data.splitlines()
    if lines and lines[0].startswith("#EXTM3U"):
        epg_baslik = lines[0]
except Exception as e:
    print(f"Hata: {e}")

# Sizin kendi Cloudflare Worker adresiniz (Koza TV)
koza_kendi_link = p1 + "benimtvkoza.taylankzn." + "workers.dev/?id=Upe7kEomEO0"
koza_kendi_info = '#EXTINF:-1 tvg-id="KozaTV.tr" tvg-logo="https://kozatv.com.tr" group-title="Benim Siram",Koza TV'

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
    ["koza tv", "koza"],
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

eklenen_isimler = set()
eklenen_linkler = set()

with open("liste.m3u", "w", encoding="utf-8") as f:
    f.write(epg_baslik + "\n")
    
    # 1. ASAMA: Sizin siranizdaki kanallari en uste yaz
    for alternatifler in sirali_kanallar:
        ana_isim = alternatifler[0]
        
        # Koza TV icin dogrudan sizin kendi Worker sunucunuzu kullan
        if ana_isim == "koza tv":
            f.write(f"{koza_kendi_info}\n{koza_kendi_link}\n")
            eklenen_isimler.add("kozatv")
            eklenen_linkler.add(koza_kendi_link)
            continue

        bulundu = False
        for alt in alternatifler:
            aranan = temizle(alt)
            for isim, t_isim, info, link in kanallar:
                if aranan == t_isim and t_isim not in eklenen_isimler:
                    if 'group-title=' in info:
                        yeni_info = re.sub(r'group-title="[^"]*"', 'group-title="Benim Siram"', info)
                    else:
                        yeni_info = info.replace("#EXTINF:-1", '#EXTINF:-1 group-title="Benim Siram"')
                    f.write(f"{yeni_info}\n{link}\n")
                    eklenen_isimler.add(t_isim)
                    eklenen_linkler.add(link)
                    bulundu = True
                    break
            if bulundu:
                break

        if not bulundu:
            for alt in alternatifler:
                aranan = temizle(alt)
                for isim, t_isim, info, link in kanallar:
                    if aranan in t_isim and t_isim not in eklenen_isimler:
                        if 'group-title=' in info:
                            yeni_info = re.sub(r'group-title="[^"]*"', 'group-title="Benim Siram"', info)
                        else:
                            yeni_info = info.replace("#EXTINF:-1", '#EXTINF:-1 group-title="Benim Siram"')
                        f.write(f"{yeni_info}\n{link}\n")
                        eklenen_isimler.add(t_isim)
                        eklenen_linkler.add(link)
                        bulundu = True
                        break
                if bulundu:
                    break

    # 2. ASAMA: Kaynaktaki geri kalan tum kanallari arkasina ekle (Koza TV tekrar eklenmesin diye haric tut)
    for isim, t_isim, info, link in kanallar:
        if "koza" in t_isim:
            continue
        if t_isim not in eklenen_isimler and link not in eklenen_linkler:
            f.write(f"{info}\n{link}\n")
            eklenen_isimler.add(t_isim)
            eklenen_linkler.add(link)
