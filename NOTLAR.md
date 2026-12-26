# Notlar

## Ne denedim?
Önce programı 3 deneme hakkıyla çalıştırdım. Ankara için 72 satır veri geldi ve toplam 12 istek atıldı. Sonra projenin bir kopyasını oluşturup `DENEME_SAYISI` değerini 3'ten 5'e çıkardım. Bu sefer toplam istek sayısı 18 oldu. 429, 503 ve zaman aşımı senaryoları 5'er kez denendi, 404 ve 400 ise yine 1 kez denendi.

## Ne yanlış gitti?
README dosyasını Not Defteri ile açtığımda dosya düz metin yerine biçimli görünümde açıldı. Böyle kaydedersem tablo ve kod işaretleri bozulabilirdi. Ayrıca Chrome, GitHub sayfasını Türkçeye çevirdiği için dosya adları yanlış görünüyordu. Örneğin `istemci.py` dosyası `sürücüsü.py` olarak yazıyordu.

## Nasıl düzelttim?
README'yi o görünümde kaydetmedim, düzgün halini klasöre koyup GitHub'a yükledim. Tarayıcıda çeviriyi kapatınca dosya adları doğru göründü, yani dosyalarda bir sorun yokmuş. Deneme sayısını kopya klasörde değiştirdiğim için asıl çıktı dosyalarım da değişmedi.

## Ne öğrendim?
404 ve 400 hatalarında tekrar denemek işe yaramaz, çünkü adres veya parametre yanlıştır. 429, 503 ve zaman aşımı ise geçici olabilir, bu yüzden tekrar denemek mantıklıdır. Deneme sayısını artırınca program daha çok istek atıyor ve daha uzun sürüyor.
