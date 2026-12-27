# SeyirV2 — 0.2

SeyirV2, CloudStream için Kotlin tabanlı bir deneme eklentisi ve kaynak bağlantı denetim aracıdır.
Deneme eklentisi için özel olarak hazırlanmış, 5 saniyelik sessiz H.264 MP4 video içerir.

## Eklentiyi yükleme

GitHub yayın dalındaki kurulum adresi:

```
https://raw.githubusercontent.com/dizifilmcloud/SeyirV2/builds/repo.json
```

CloudStream > Ayarlar > Eklentiler > Depo ekle menüsüne bu adres girilir.
Repo manifesti, eklenti listesi, .cs3 dosyası ve özgün test video dosyası derleme ve yayın aşamasında aynı dalda yer alır.
Eklentide yalnızca özgün test kaydı vardır; 53 site için yeni oynatma eklentileri bulunmaz.

## Bağlantı denetimi

```sh
python -m unittest discover -s tests -v
python scripts/check_sources.py
```

`reports/health.csv` ve `reports/health.json` dosyaları 53 internet kaynağının HTTP durumunu ve topluluk depolarındaki eklenti adı eşleşmelerini gösterir.
HTTP, DNS, TLS, bağlantı sıfırlama, zaman aşımı ve şüpheli sayfa durumları ayrı tutulur. HTML kontrolü video oynatma testi değildir.
Üçüncü taraf film veya ses dosyası indirilmez.

## Derleme

JDK 17, Gradle 8.13 ve Android API 35 gerekir. GitHub Actions testleri çalıştırır, repo adresini yapılandırır, eklentiyi derler ve derleme başarılı olursa `builds` dalını yayımlar. Yayınlanacak dosyaların varlığı kontrol edilir. Önceki derlemeler dal geçmişinde korunur.

```sh
export GITHUB_REPOSITORY=owner/SeyirV2
python scripts/prepare_release.py "$GITHUB_REPOSITORY" /tmp/seyir-release
gradle make makePluginsJson ensureJarCompatibility
python scripts/prepare_release.py "$GITHUB_REPOSITORY" /tmp/seyir-release --assemble
```

Resmî API kaynakları: https://github.com/recloudstream/cloudstream ve https://github.com/recloudstream/extensions

## Connection reset

Bu hata sunucu, ağ yolu veya TLS kaynaklı olabilir. Eklenti geçici soket hatasında bir kez yeniden dener ve sertifika doğrulamasını devre dışı bırakmaz.
CloudStream 4.9.1 ile Android 9 emülatöründe özgün test videosunun uygulama içi oynatımı doğrulandı. Fiziksel Android cihazı ve GitHub üzerinden gerçek ağ koşulları ayrı test gerektirir.
