"""Seyir TR Android ölçümlerinden SeyirV2 için seçilmiş CloudStream dizini."""
import concurrent.futures
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

UPSTREAM = "https://raw.githubusercontent.com/dizifilmcloud/seyir-tr/"
BASE = "https://raw.githubusercontent.com/dizifilmcloud/SeyirV2/builds/"
CATEGORIES = {"Film","Dizi","Film ve dizi","Belgesel","Anime ve çizgi film"}
ORIGINS = {
    "MRC":"https://raw.githubusercontent.com/lepotane/MRC-builds/",
    "Kekik":"https://raw.githubusercontent.com/feroxx/Kekik-cloudstream/",
    "BTVault":"https://raw.githubusercontent.com/baristomruk-max/BTVault/",
    "UlgenCS3":"https://gitlab.com/ulgenzade/ulgencs3/-/raw/"
}
def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def download(url):
    with urlopen(url, timeout=30) as resp:
        require(resp.url == url, "Beklenmeyen yönlendirme")
        body = resp.read(6291457)
    require(len(body) <= 6291456, "Boyut aşıldı")
    return body

def verify(item, record, state, pins, get):
    name = item["internalName"]
    key = record["secili"]
    source, ident = key.split("__", 1)
    obs = next(s for s in record["kaynaklar"] if s["id"] == key)
    if not all(obs.get(f) == "ok" for f in ("site","search","detail","video")):
        return None
    if obs["reason"] != "frame" or obs["package"] != "verified" or obs.get("hold"):
        return None
    group = state["grup"][name]
    require(group["id"] == key and not group["off"] and group["ver"] == obs["version"], name)
    require(item["fileHash"] == group["hash"] == state["aday"][key]["hash"], name)
    require(item["language"] == "tr" and item["apiVersion"] == 1 and item["version"] in (-1,obs["version"]), name)
    require(re.fullmatch("[a-f0-9]{40}",pins[source]) and re.fullmatch("[a-zA-Z0-9_.-]+",ident), name)
    url = ORIGINS[source] + pins[source] + "/" + ident + ".cs3"
    require(item["url"] == url, name)
    data = get(url)
    require(len(data) == item["fileSize"] and "sha256-" + hashlib.sha256(data).hexdigest() == item["fileHash"], name)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(len(set(z.namelist())) == len(z.namelist()) <= 500, name)
        require(sum(i.file_size for i in z.infolist()) < 24*1024*1024, name)
        require(z.getinfo("manifest.json").file_size <= 16384, name)
        manifest = json.loads(z.read("manifest.json"))
        require(manifest["name"] == ident and manifest["version"] == obs["version"], name)
        require(z.read("classes.dex").startswith(b"dex\n") and z.testzip() is None, name)
    return dict(item)

def select(items, report, state, get=download):
    require(not report["koruma"] and report["surum"] == 2, "Kaynak ölçümü yetersiz")
    records = {r["ad"]:r for r in report["liste"]}
    def pick(item):
        rec = records.get(item["internalName"])
        if not rec or rec["durum"] not in ("oynadi","yedek") or item["status"] != 1:
            return None
        extra = item["internalName"] in {"CanliTV","vavooSpor"} and rec["secili"] == "BTVault__"+item["internalName"]
        if not extra and item["name"].split(" · ")[0] not in CATEGORIES:
            return None
        return verify(item, rec, state, report["kaynaklar"], get)
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        out = [item for item in pool.map(pick,items) if item]
    for key in ("internalName","url"):
        require(out and len({i[key] for i in out}) == len(out), "Boş veya tekrarlanan kayıt")
    return out

def render(out, report, dest):
    repo = dict(name="SeyirV2",description=f"{len(out)} eklenti · Film, dizi, anime, belgesel, TV ve spor",manifestVersion=1,pluginLists=[BASE+"plugins.json"])
    for name, value in (("repo",repo),("plugins",out)):
        (dest / (name+".json")).write_text(json.dumps(value,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    title = ["# SeyirV2", "", "CloudStream'de **Ayarlar → Eklentiler → Depo ekle** yolunu açıp şu adresi yapıştırın.", "", "```text", BASE+"repo.json", "```", "",
             "## Son kontrol", "", report["saat"]+" · [Seyir TR Android ölçümleri](https://github.com/dizifilmcloud/seyir-tr/blob/main/KATALOG.md)", "",
             "Listede site, arama, içerik sayfası ve örnek videoda ilk kare kontrollerinden geçen eklentiler bulunur. Paket adresleri kaynak sürümüne sabitlenir. Dosya boyutu, SHA-256 özeti ve arşiv yapısı ayrıca kontrol edilir.", "",
             "| Eklenti | Kaynak | Sürüm |", "|---|---|---:|"]
    for item in out:
        rec=next(r for r in report["liste"] if r["ad"]==item["internalName"])
        sel=next(s for s in rec["kaynaklar"] if s["id"]==rec["secili"])
        title.append(f'| {item["name"]} | {sel["src"]} | {sel["version"]} |')
    title += ["", "Android testi bir örneği kapsar. Bölüm, dil, ülke ve internet bağlantısına göre sonuç değişebilir. Üçüncü taraf eklentileri cihazda kod çalıştırır. Yalnızca güvendiğiniz eklentileri ve erişim hakkınız olan içerikleri kullanın.",
              "", "[Kekik ve BTVault paket kontrolü](KAYNAKLAR.md) · [İlk 53 sitenin 28 Aralık 2026 tarihli karşılaştırması](KONTROL.md) · [Önceki test eklentisinin sonuçları](TEST_RESULTS.md)", "",
              "SeyirV2_source.zip ve SeyirFeed.cs3 ilk deneme sürümüne aittir. Güncel dizini sec.py oluşturur."]
    (dest/"README.md").write_text("\n".join(title)+"\n",encoding="utf-8")

if __name__ == "__main__":
    revision = json.loads(download("https://api.github.com/repos/dizifilmcloud/seyir-tr/commits/main"))["sha"]
    require(re.fullmatch("[a-f0-9]{40}",revision), "Geçersiz kaynak sürümü")
    items, report, state = [json.loads(download(UPSTREAM + revision + "/" + file + ".json")) for file in ("plugins","durum","kayit")]
    age = (datetime.now(timezone.utc)-datetime.fromisoformat(report["saat"])).total_seconds()
    require(-600 < age < 86400, "Seyir TR ölçümü güncel değil")
    render(select(items,report,state),report,Path.cwd())
