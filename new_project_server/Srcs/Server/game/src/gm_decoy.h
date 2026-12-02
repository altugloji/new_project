#ifndef __INC_GM_DECOY_H__
#define __INC_GM_DECOY_H__

#ifdef ENABLE_GM_DECOY

#include "typedef.h"

// GM yemi (sahte GM paketi): GM dedektoru kullanan clienti surekli yanlis alarma sokar.
//
// GM olmayan her oyuncuya ~1 dakikada bir, YALNIZ ona (unicast) sahte bir "gorunmez GM
// gorus alanina girdi" paket dizisi gonderilir (CHARACTER_ADD + CHAR_ADDITIONAL_INFO:
// gmlist'ten gercek bir GM adi, AFF_YMIR + AFF_INVISIBILITY, PK_MODE_PROTECT), birkac
// saniye sonra CHARACTER_DEL ile geri alinir. Paketler, ENABLE_GM_STEALTH'ten ONCE gercek
// bir /invisible GM yaklastiginda giden paketlerle ayni bicimdedir -> dedektor ayirt edemez.
//
// Stok client gorunmez karakteri cizmez, ismini gostermez, minimap'e koymaz ve tiklatmaz
// (InstanceBase.cpp / PythonMiniMap.cpp IsInvisibility kontrolleri): normal oyuncu hicbir
// sey gormez. Sahte karakter sunucuda YOKTUR (VID yalniz o cliente bildirilir).
//
// GORUNUM: sahte GM izleyicinin KENDI irki/ekipmani/binegi ile gider. Stok client gorunmez
// karakterin de modelini diskten yukler; farkli gorunum = her yemde anlik takilma
// (2026-11-25 canli sikayet). Izleyicinin kendi kaynaklari hep bellekte oldugu icin yuk yok.
//
// Calisma aninda ayar (event flag, tum core'lara yayilir; restart gerekmez):
//   /eventflag gm_decoy_off 1    -> kapat (0 = ac)
//   /eventflag gm_decoy_sec 120  -> ortalama aralik (saniye; 0 veya <10 = varsayilan 60)
// NOT: test_server'da herkes GM sayildigi icin yem gonderilmez.

// Oyuncu oyuna girdiginde (Entergame) cagrilir: yem zamanlayicisini kurar; gercek GM ise
// seviyesini sonraki yemlerin isim etiketinde kullanmak uzere kaydeder.
void GMDecoy_OnEnterGame(LPCHARACTER ch);

#endif // ENABLE_GM_DECOY

#endif
