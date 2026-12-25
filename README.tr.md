# bassgen

Akor dizisi girer, bassline MIDI çıkar. bassgen, yazdığın ya da MIDI olarak verdiğin bir akor dizisi için çok sayıda bassline varyantı üretir. Dinler, birini seçer ve DAW'ında düzenlersin. Parçayı kendin yazmanın yerine geçmez, yaratıcı blokajı kırmak için bir başlangıç noktasıdır.

English: [README.md](README.md)

## Özellikler

- Giriş: yazılmış akorlar (`Am F7 C/E Gsus4 Dm:2 G:0.5`) veya akor MIDI dosyası
- Tür presetleri: **trap (808)**, **rock**, **metal** ve trap ritmi + rock notalarından oluşan **hybrid**
- Role göre etiketli notalar (kök, beşli, oktav, yaklaşma, gerilim), her stilin menziline oturtulur
- Yerel web arayüzü: piano roll önizleme, tarayıcıda dinleme, MIDI indirme
- Seed'li ve tekrarlanabilir: aynı seed aynı sonucu verir
- Bağımlılıklar: [mido](https://github.com/mido/mido) ve [musiccore](https://github.com/latifyorum/musiccore)

## Hızlı başlangıç

```bash
git clone https://github.com/latifyorum/bassgen.git
cd bassgen
python -m pip install -r requirements.txt

bassgen-web                       # http://127.0.0.1:8765 adresini açar
```

![BassGen web arayüzü](docs/screenshots/bassgen.png)

Komut satırı:

```bash
bassgen --text "Am F C G" --style rock --n 8 --out out
bassgen --chords examples/am_f_c_g.mid --style metal --template gallop --bars 8 --seed 7
```

Kurulum komutu BassGen'i ve GitHub'da belirli bir commit'e sabitlenmiş Musiccore paketini kurar. Kurulum sırasında Git erişilebilir olmalı.

## Web arayüzünde dinleme ve indirme

**Önizleme sesi** menüsünden Swagbass elektro bası veya Meatbass akustik kontrbası seç. **Akorları da çal** piyano eşliği ekler. **Space** veya **Dinle**, seçili bas partisini çalar ya da durdurur. Ayar açıklaması için **ⓘ** simgesinin üzerine gel veya klavyeyle odaklan.

Alt çubukta varyasyonları **☆** ile işaretleyip **Yıldızlı MIDI’ler** düğmesiyle ayrı MIDI dosyaları içeren tek bir ZIP indirebilirsin. [Musiccore çalışma alanında](https://github.com/latifyorum/musiccore#musiccore-workspace) her modülde bir varyasyon seçip **Birlikte dinle** kutusunu işaretleyerek üç partiyi aynı anda başlatabilirsin.

## Yazılan akorlar

`Am F7 C/E Gsus4 Dm:2 G:0.5`: boşluk, virgül ya da `|` ile ayrılır. Kurallar `musiccore`'daki ortak kurallardır (tüm türler ve takma adlar için onun README'sine bak):

- bassgen'in tanımadığı akor türü hatadır; asla sessizce düz majör akora dönüşmez.
- `:N` akor süresidir, ölçü cinsinden (varsayılan 1). N pozitif ve 0.25'in katı olmalı, ondalık için nokta kullan: `C:0.5`, `Am:1.5`.
- **Slash akorlar**: `C/E` akorunun ilk vuruşunda kök yerine bas nota (E) çalınır. O akorun sonraki notaları yine kök, beşli, oktav gibi kökten türer. Slash akora yarım ton yaklaşma, onun bas notasına yaklaşır. Piano roll etiketi `C/E` gösterir.
- Akorun ailesi (maj / min / dim / sus) aralıklarından çıkar: küçük üçlü ve eksik beşli dim, küçük üçlü min, büyük üçlü (aug dahil) maj, üçlü yoksa (`5`, `sus2`, `sus4`, `7sus4`) sus.

## Stiller

| Stil | Ritim | Notalar | Menzil |
|---|---|---|---|
| `trap` | Boşluklu, uzun 808 notaları, her 4. barda küçük fill | kök, beşli, oktav | E1-G2 |
| `rock` | 8'lik motor, itişli ve senkoplu kalıplar | kök, beşli, oktav, sonraki akora yarım ton yaklaşma | E1-D#3 |
| `metal` | Pedal 8'lik/16'lık, gallop, chug, kısa staccato notalar | çoğunlukla kök, nadiren b2 gerilimi | C1-F2 |
| `hybrid` | Trap ritimleri | Rock tarzı nota seçimi | E1-C3 |

Stiller `bassgen/styles.py` içinde düz veri olarak duruyor. Kendi stilini eklemek için yeni bir `Style(...)` satırı yazman yeter.

## Nasıl çalışır

```
akorlar -> parser -> ritim (şablonlar) -> perde (roller) -> MIDI çıktısı
                  \_______ her aşamayı tek bir Style preset'i yönetir _______/
```

## Sınırlar ve yol haritası

- Akor MIDI dosyalarında kök tespiti basit bir triad şablon eşleştirmesi; slash akorları tespit etmez (yazılan `C/E` çalışır)
- Slash akorun bas notası, akorun ritim şablonundaki ilk vuruşunda çalar; şablonun akorun tam başladığı yerde vuruşu yoksa (genelde ölçünün ortasında başlayan akorlar, örn. bir `:0.5`'ten sonra) akorun içine düşen ilk vuruş bas notayı çalar
- Ritim yalnızca şablonlardan geliyor. Planlanan: ritmi kick veya gitar riff MIDI'sine kilitlemek
- Planlanan: varyant puanlama (kick çakışması, uyum, yoğunluk), 808 için slide ve ghost note

## Test

```bash
pip install pytest
python -m pytest
```

## Lisans

MIT, bkz. [LICENSE](LICENSE).
