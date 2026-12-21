# Axiom doğrulaması — 21 Aralık 2026

Yerel değişiklikler içeren 16cc2ac kaynak ağacı, Linux x86_64, Python 3.11.16 ve Z3 5.5.0.0 ile sınandı. Son LLVM hata ayıklama düzeltmesi dahil çalıştırılan regresyonda **1692 test geçti, iki modül atlandı**. Süre 648,72 saniye.

Ayrı bir kaynak kopyasında aşağıdaki komutlar kullanıldı.

```bash
make bootstrap
AXIOM_SKIP_REDTEAM=1 python -m pytest -n 3 -q --dist=loadfile --tb=short -rs
```

Atlanan modüller test_redteam_hardening.py ve test_redteam_libs.py. Bu sonuç bu iki modülü kapsamıyor. Bootstrap, Python derleme kontrolü, make fmt-check, bash -n tools/test_wheel.sh ve git diff --check başarılı. Bu turda ürün kodu değişmedi.

Performans için HEAD sürümü ile yerel düzeltmeleri içeren sürüm aynı benchmarks/run_benchmarks.py kaynaklarından C ve LLVM ile -O3 kullanılarak derlendi. Her başarılı ikili için bir ısınma ve yedi ölçüm yapıldı. Sürüm sırası dönüşümlü seçildi. Aşağıdaki süreler ortanca değerlerdir. Tüm başarılı çıktılar beklenen sonuçlarla eşleşti. Bu ölçümler regresyon bittikten sonra alındı.

| İş | Arka uç | Önce (ms) | Sonra (ms) | Sonra / önce |
|---|---|---:|---:|---:|
| fib | c | 5.018 | 5.088 | 1.01× |
| fib | llvm | 3.835 | 8.443 | 2.20× |
| concat | c | 3.307 | 3.225 | 0.98× |
| concat | llvm | 7.317 | 7.804 | 1.07× |
| push | c | 2.152 | 2.800 | 1.30× |
| push | llvm | 120 sn zaman aşımı | 30 sn zaman aşımı | — |
| base64 | c | SIGSEGV | 12.608 | — |
| base64 | llvm | SIGSEGV | 10.278 | — |
| matmul | c | 1.798 | 1.735 | 0.96× |
| matmul | llvm | 1.705 | 1.694 | 0.99× |

Base64 eski sürümde iki arka uçta da SIGSEGV verdi. Yeni sürümde ikisi de doğru çıktıyı verdi. Bu, metin sahipliği düzeltmesinin daha uzun bir iş yükündeki ek kanıtıdır.

LLVM Fibonacci örneği yaklaşık 2,20 kat süre aldı. Yeni taşma kontrollerinin çağrı maliyeti ayrıca optimize edilmeli. Örneklerin çoğu birkaç milisaniye sürdüğü için küçük oran farkları kesin performans iddiası olarak yorumlanmamalı. Sonuçlar tek makinedeki bu iş yüklerini kapsıyor.

LLVM push örneği 100000 ekleme içeriyor. Eski sürüm 120 saniyede, yeni sürüm 30 saniyede tamamlanmadı. Farklı zaman sınırları nedeniyle bu satırdan hız oranı çıkarılamaz. axiom/codegen_llvm.py içindeki array_push yolu her eklemede yeni tampon ayırıp eski içeriği kopyalıyor. Büyüyen diziler için bu yolun kapasite ve sahiplik davranışı ayrıca ele alınmalı. Kök neden çalışması ve düzeltmesi bu turda tamamlanmadı.

Yayın öncesi açık işler LLVM dizi büyütmenin iyileştirilmesi, taşma kontrolü maliyetinin azaltılması, mevcut paket lisans uyarıları ve güncel uzak CI/platform doğrulamasıdır. Z3 hâlâ matematiksel tamsayılarla çalışıyor. Yeni sınır testleri tüm 64 bit aritmetiğinin biçimsel doğruluğunu kanıtlamıyor. Bu çalışmada commit, push, etiket veya yayın yapılmadı.

Ham test günlüğü, karşılaştırma betiği, ortam bilgisi ve performans örnekleri /home/mimar/Documents/Codex/2026-12-21/axiom-final/ altında saklandı.
