#ifndef __INC_QUICKSELL_DRIP_H__
#define __INC_QUICKSELL_DRIP_H__

#ifdef ENABLE_QUICKSELL_DRIP_DETECT

#include "typedef.h"

// F5 hizli sil/sat (WJ_NEW_DROP_DIALOG) uzerinden "tek tek" satis/silme tespiti (YALNIZ LOG).
//
// Bu sunucuda NPC'ye satis yok; esya satmanin/silmenin tek yolu F5 penceresidir.
//
// OLCUM (2026-11-26, clientless bot paneli, at ustunde metin keserken):
//   gercek client : esyalar pencereye eklenir, "Sat"/"Sil" + onay sorusu; onaylaninca secilen
//                   TUM esyalarin paketi AYNI ANDA gider (uideleteitem.py Sat()/Sil() dongusu).
//   clientless bot: her esya AYRI paket, 0.9-2.1 sn arayla (cogu 1.2 / 1.5 sn); 23 pakette
//                   ayni anda gelen YOK, 23'unde de karakter o sirada vuruyordu.
//
// TANIMLAR
//   islem  : birbirine c_dwBurstGapMs'den (250 ms) yakin gelen paket grubu.
//            1 paket = "tekli islem", 2+ paket = "toplu islem" (gercek pencerenin davranisi).
//   seri   : aralari c_dwRunGapMs'yi (5 sn) asmayan art arda tekli islemler. Toplu islem ya da
//            uzun ara seriyi bitirir.
//
// Seri bittiginde en az quicksell_drip_min (varsayilan 8) tekli islem iceriyorsa RUN satiri
// yazilir. Ceza YOKTUR: once gercek oyuncularin F5 kullanimi logdan gorulecek, esik ve ban
// sonra eklenecek. Oyuncu basina oturum ozeti (SESSION) de yazilir: tekli/toplu islem
// sayilari = gercek oyuncu tabani.
//
// Calisma aninda ayar (event flag; restart gerekmez):
//   /eventflag quicksell_drip_off 1   -> kapat (varsayilan 0 = acik)
//   /eventflag quicksell_drip_min N   -> RUN icin en az tekli islem (0 = varsayilan 8)
//
// Log: <locale>/quicksell_drip_YYYYMMDD.log  (combo_multihit ile ayni klasor)
//   RUN     : ops (tekli islem), sells/deletes, ok (sunucunun kabul ettigi), dur_ms,
//             gap_min/med/max (ms), fast_gaps (3 sn ve alti aralik / toplam aralik),
//             combat_ops (islem aninda son 1.5 sn icinde vurmus), riding_ops,
//             session_* (o ana kadarki oturum toplamlari)
//   SESSION : 10 dk sessizlikten sonra oyuncu ozeti (singles, bursts, burst_items, max_run)

// CG_ITEM_SELL / CG_ITEM_DELETE islendikten sonra cagrilir. bOk: sunucu islemi kabul etti mi.
void QuickSellDrip_OnPacket(LPCHARACTER ch, bool bSell, bool bOk);

#endif // ENABLE_QUICKSELL_DRIP_DETECT

#endif
