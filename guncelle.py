import urllib.request
import ssl
import re

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 1. Ana Kaynak: Merihfiliz deposu (Koza TV, Ilke TV, Sozcu TV, Halk TV vb. 10 dk'da bir guncel)
ana_kaynak = "https://" + "https://githubusercontent.com"
# 2. Yedek Kaynak: Ana kaynakta olmayan kanallar icin (Ornegin Kanal 7)
yedek_kaynak = "https://" + "iptv-org.github.io/iptv/countries/tr.m3u"

epg_baslik = '#EXTM3U x-tvg-url="https://workers.dev"'

def m3u_cek(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, context=ctx, timeout=20).read().decode("utf-8", errors="ignore")
        return data.splitlines()
    except Exception:
        return []

ana_satirlar = m3u_cek(ana_kaynak)
yedek_satirlar = m3u_cek(yedek_kaynak)

if ana_satirlar and ana_satirlar[0].startswith("#EXTM3U"):
    epg_baslik = ana_satirlar[0]

# Iki kaynaktaki kanallari birlestir (Oncelik ana kaynakta)
tum_satirlar = ana_satirlar + yedek_satirlar

# Ana ve yedek kaynakta hic bulunmayan yerel kanallar icin sabit linkler
cem_url = "https://" + "https://blutv.com"
sercem_url = "https://" + "https://artidijitalmedya.com"
danadolu_url = "https://" + "https://artidijitalmedya.com"
cantv_url = "https://" + "https://artidijitalmedya.com"
yildiz_url = "https://" + "https://artidijitalmedya.com"

sabit_kanallar = {
    "cem tv": ('#EXTINF:-1 tvg-id="CemTV.tr" group-title="Benim Siram",Cem TV', cem_url),
    "sercem tv": ('#EXTINF:-1 tvg-id="SercemTV.tr" group-title="Benim Siram",Sercem TV', sercem_url),
    "doğu anadolu tv": ('#EXTINF:-1 tvg-id="DoguAnadoluTV.tr" group-title="Benim Siram",D Anadolu TV', danadolu_url),
    "can tv": ('#EXTINF:-1 tvg-id="CanTV.tr" group-title="Benim Siram",Can TV', cantv_url),
    "yıldız tv": ('#EXTINF:-1 tvg-id="YildizTVEn.tr" group-title="Benim Siram",Yildiz TV En', yildiz_url)
}

# Sizin belirlediginiz 26 kanallik tam sira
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
for i in range(len(tum_satirlar)):
    if tum_satirlar[i].startswith("#EXTINF"):
        isim = tum_satirlar[i].split(",")[-1].strip()
        for j in range(i + 1, min(i + 5, len(tum_satirlar))):
            if tum_satirlar[j].startswith("http"):
                kanallar.append((isim, temizle(isim), tum_satirlar[i], tum_satirlar[j].strip()))
                break

eklenen_isimler = set()
eklenen_linkler = set()

with open("liste.m3u", "w", encoding="utf-8") as f:
    f.write(epg_baslik + "\n")
    
    # 1. ASAMA: Sizin 26 kanallik ozel siranizi en uste yaz
    for alternatifler in sirali_kanallar:
        ana_isim = alternatifler[0]
        bulundu = False

        # Tam eslesme ara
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

        # Tam eslesme yoksa icinde geceni ara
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

        # Hicbir kaynakta yoksa sabit yerel kanal listesinden ekle
        if not bulundu and ana_isim in sabit_kanallar:
            info, link = sabit_kanallar[ana_isim]
            f.write(f"{info}\n{link}\n")
            eklenen_linkler.add(link)

    # 2. ASAMA: Ana depoda yer alip 26 kanal disinda kalan diger tum kanallari arkasina ekle
    ana_kanal_sayisi = len([s for s in ana_satirlar if s.startswith("#EXTINF")])
    sayac = 0
    for isim, t_isim, info, link in kanallar:
        if sayac >= ana_kanal_sayisi:
            break
        sayac += 1
        if t_isim not in eklenen_isimler and link not in eklenen_linkler:
            f.write(f"{info}\n{link}\n")
            eklenen_isimler.add(t_isim)
            eklenen_linkler.add(link)
