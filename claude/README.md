# Claude.ai için beceri (skill)

Bu klasördeki **karar-derlemeleri** becerisi, Claude'a bu arşivde nasıl arama yapacağını ve künyeyi nasıl aktaracağını öğretir. Arşivin kendisi içinde değildir. Claude, gerekli dosyaları herkese açık GitHub adreslerinden kendisi okur.

## Kurulum (bir kez)

1. **[karar-derlemeleri.zip](https://github.com/hasanimer/karar-derlemeleri/raw/main/claude/karar-derlemeleri.zip)** dosyasını indirin. Açmayın, olduğu gibi kullanın.
2. [claude.ai/plugins](https://claude.ai/plugins) sayfasını açın (sol menüde **Plugins**), **Add → Upload plugin** ile dosyayı seçin. Menünüzde hâlâ **Customize** görünüyorsa: **Customize → Skills → + → Create skill → Upload a skill**.
3. Listede **karar-derlemeleri** açık görünüyorsa kurulum tamam.

Ücretsiz plan dahil bütün planlarda kullanılabilir. Bölüm görünmüyorsa **Ayarlar → Capabilities** altında dosya oluşturma ve kod çalıştırma (Code execution and file creation) seçeneğini açın. Menü adları değişebilir; güncel adımlar: [Claude'da skill kullanımı](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## Claude Code ve kuruluş plugin'i olarak (depodan güncellenir)

Bu depo aynı zamanda bir Claude plugin marketplace'idir (`.claude-plugin/marketplace.json`, plugin kökü `claude/`). Terminalde:

```bash
claude plugin marketplace add hasanimer/karar-derlemeleri --sparse .claude-plugin claude
```

```bash
claude plugin install karar-derlemeleri@karar-derlemeleri
```

`--sparse` yalnız beceri dosyalarını indirir; o olmadan arşivin tamamı (1 GB'tan fazla) iner.

ZIP'i yeniden yüklemek gerekmez, ancak bu tür marketplace'lerde otomatik güncelleme varsayılan olarak kapalıdır. Güncellemek için oturum içinde `/plugin marketplace update karar-derlemeleri` ya da terminalde `claude plugin update karar-derlemeleri@karar-derlemeleri` çalıştırın. Claude kuruluş yönetiminde plugin kaynağı olarak GitHub deposu `hasanimer/karar-derlemeleri` gösterilebilir.

## Kullanım

Yeni bir sohbette sorunuzu düz Türkçe yazın. Örnek:

> Kiralananın yeniden inşası veya imarı nedeniyle tahliye davasında onaylı projenin dava açılırken sunulması şart mı? Emsal karar derlemelerinden bir Yargıtay kararı bul; künyeyi derlemede yazdığı gibi, kısa alıntıyla ve kaynak bağlantısıyla ver.

Claude künyeyi derlemede yazdığı gibi, alıntıyı kelimesi kelimesine ve derleme sayfası ile varsa UYAP tam metin bağlantısıyla verir. Dilekçeye almadan önce kararın tam metnini ve güncelliğini resmî kaynaktan doğrulayın.

## Dosyalar

- `karar-derlemeleri.zip`: claude.ai'ye yüklenecek dosya (içinde yalnız `karar-derlemeleri/SKILL.md`).
- `karar-derlemeleri/SKILL.md`: aynı becerinin okunabilir kaynağı; plugin de bu dosyayı kullanır (`.claude-plugin/plugin.json`). Değiştirirseniz ZIP'i yeniden oluşturun: `karar-derlemeleri/` klasörü ZIP'in kökünde olmalı, açıklama (description) en çok 200 karakter.

Codex ve benzeri araçlar için becerinin özgün sürümü `.agents/skills/karar-derlemeleri/SKILL.md` dosyasındadır.

Derlemeler: Av. Hakan Dimdik ([@hakandimdik](https://x.com/hakandimdik)).
