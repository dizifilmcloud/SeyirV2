# SeyirV2 v0.2 — test sonuçları

28 Aralık 2026, Türkiye saati.

- Python birim testleri: 9/9 başarılı.
- Özgün H.264 video: 640×360, 5 saniye, 120 kare, ses akışı yok; FFmpeg çözümleme başarılı.
- Android Gradle Plugin 8.13.2, Gradle 8.13 ve Kotlin 2.3.0 ile CloudStream .cs3 derlemesi başarılı.
- CloudStream make, makePluginsJson, ensureJarCompatibility görevleri başarılı.
- .cs3 arşiv, DEX başlığı, manifest, SHA-256 ve dosya boyutu doğrulaması başarılı.
- 53 kaynağın HTML bağlantı denetimi: 52 katalog adayı, 1 HTTP 502 (HiAnimeTR); 18 eklenti adı eşleşmesi. Bu sayılar oynatma testi değildir.
- CloudStream 4.9.1 resmî APK, Android 9 (API 28) x86_64 emülatörüne kuruldu.
- Yerel HTTPS test deposu, eklenti listesi ve .cs3 paketi HTTP 200 ile indirildi; uygulama günlüğü: `Loaded plugin SeyirFeed successfully`.
- SeyirV2 kataloğu ve poster uygulamada görüntülendi. Dahili ExoPlayer: `Rendered first frame`; oynatılan özgün videonun 2,5 saniyelik karesi ekranda görüldü. Videonun bitişine ilişkin NextEpisode olayları kaydedildi.
- İlk depo listesi isteğinde CloudStream'in NetworkOnMainThreadException hatası oluştu. Yerel sunucuda JSON başlıkları ve gövdesi birlikte yazılarak yeniden denendi; sonraki kurulum ve oynatma geçti.
- Yerel test derlemesinde yalnızca HTTPS adresi test sunucusuna göre değiştirildi. GitHub ağ bağlantısı ve fiziksel cihaz ayrıca doğrulanmalıdır.
- 53 üçüncü taraf kaynak için oynatma veya eklenti işlevi doğrulanmamıştır.
