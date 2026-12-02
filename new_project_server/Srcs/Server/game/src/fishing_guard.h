#ifndef __INC_FISHING_GUARD_H__
#define __INC_FISHING_GUARD_H__

#ifdef ENABLE_FISHING_GUARD

#include "typedef.h"

// Balik botu tespiti (YALNIZ sunucu; client/db degisikligi yok).
//
// Ilke: bot hicbir engel / mesaj GORMEZ. Tespit sessizdir, ceza da sessizdir (golge ceza):
// olta normal calisir ama kazanc sifirlanir. Bot yazari neyin yakaladigini bilemez.
//
// 1) SAHTE VURUS
//    Atislarin bir kisminda, olta atildiktan 120-320 ms sonra gercegiyle BIREBIR ayni
//    "balik vurdu" (REACT) paketi yollanir. Gercek client o an olta atma animasyonundadir
//    (en kisa 1.33 sn) ve IsFishing()==false oldugu icin paketi yok sayar: oyuncu hicbir sey
//    gormez. Paketi dinleyip ceken bot ise ceker. Sahte vurustan sonraki 6 sn icinde gelen
//    cekis "tuzaga dustu" sayilir ve bota siradan bir "balik kacti" (FAIL) olarak doner.
//    Son 6 sahte vurusun 5'inde cekis -> golge ceza.
//    (Gercek oyuncu ancak olta atip 6 sn icinde iptal ederse tek bir kayit alir; 6'da 5 olmaz.)
//
// 2) AYNI NOKTAYA DONUS
//    Mob kesme gorevi atandiginda olta noktasi kaydedilir. Oyuncu gorev sirasinda noktadan
//    en az 15 m uzakta kesim yapar ve AYNI karakter instance'i ile (isinlanma / relog yok)
//    onceki noktaya 1 birim (1 cm) hassasiyetle geri donup olta atarsa bu "birebir donus"tur.
//    Insan tiklayarak ayni santimetreye basamaz; bot kayitli koordinata yurur.
//    Art arda 4 birebir donus -> golge ceza. Isinlanarak (donus parsomeni vb.) gelen ya da
//    noktadan hic uzaklasmadan gorevi bitiren oyuncu SAYILMAZ (SKIP), serisi de bozulmaz.
//
// 3) GOLGE CEZA
//    Quest flag "fishguard.shadow": 0 = yok, 1 = kalici (elle), >1 = bitis zamani (unix).
//    Golgedeyken vuruslarin %70'i bos, %30'u en degersiz baliktir (27802).
//    Elle ver / kaldir (GM):  /setqf fishguard.shadow 1 <isim>   |   /setqf fishguard.shadow 0 <isim>
//
// Calisirken ayar (event flag; restart gerekmez):
//   /eventflag fish_fake_pct N      -> sahte vuruslu atis yuzdesi. 0 = varsayilan (20), -1 = kapali
//   /eventflag fish_return_streak N -> golge icin art arda birebir donus sayisi. 0 = varsayilan (4)
//   /eventflag fish_shadow_days N   -> golge suresi (gun). 0 = varsayilan (7)
//   /eventflag fish_shadow_off 1    -> golge ceza UYGULANMAZ, yalniz log (mevcut golgeler de askiya alinir)
//
// Log: <locale>/fishing_guard_YYYYMMDD.log  (locale/germany/)
//   FAKE-PULL     : sahte vurusta cekis (since_ms = sahte vurustan kac ms sonra)
//   RETURN        : gorev sonrasi ilk olta atisi. result=EXACT (birebir) / DIFF (farkli nokta) / SKIP(neden)
//   SHADOW-SET    : golge ceza verildi        SHADOW-RENEW : suresi uzatildi
//   SHADOW-SKIP   : fish_shadow_off acik, ceza verilmedi
//   SHADOW-ACTIVE : golgedeki karakter hala balik tutuyor (her 50 vurusta bir satir)

// --- golge ceza ---
bool FishGuard_IsShadowed(LPCHARACTER ch);
void FishGuard_OnShadowBite(LPCHARACTER ch);

// --- sahte vurus ---
bool FishGuard_RollFakeBite();
void FishGuard_OnFakeResolved(LPCHARACTER ch, bool bPulled, DWORD dwSinceMs);

// --- ayni noktaya donus ---
void FishGuard_OnKillQuestAssigned(LPCHARACTER ch);	// mob kesme gorevi atandi (olta noktasinda)
void FishGuard_OnKill(LPCHARACTER ch);					// oyuncu bir yaratik kesti
void FishGuard_OnCast(LPCHARACTER ch);					// yeni olta atildi

#endif // ENABLE_FISHING_GUARD

#endif
