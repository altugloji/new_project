#ifndef __INC_COMBO_MULTIHIT_H__
#define __INC_COMBO_MULTIHIT_H__

#ifdef ENABLE_COMBO_MULTIHIT_DETECT

#include "typedef.h"

// Kombo basina cift vurus tespiti (clientless bot imzasi).
//
// OLCUM (2026-11-25, ayni karakter, at ustunde, 8003):
//   gercek client : her komboda ayni hedefe TAM 1 saldiri paketi (156 komboda 0 istisna)
//   clientless bot: her komboda ayni hedefe 2 saldiri paketi (kombo vurusu + "AoE" vurusu);
//                   kombo araligini gercek clientten uzun tutup (460 ms) hasari boyle 1.6x yapiyor.
//
// KURAL: bir hedefe art arda c_iEvalCombos (20) kombo boyunca ortalama >= 1.5 normal vurus
// (CG_ATTACK tip 0) gelmisse bu bir "ihlal"dir. Ortalama kullanilir (pencere basina sayim
// degil): gec gelen tek bir vurus paketi komsu pencereye kaysa bile toplam degismez.
// Beceri vuruslari (tip > 0) sayilmaz.
//
// Calisma aninda ayar (event flag; tum core'lara yayilir, restart gerekmez):
//   /eventflag combo_multihit 1       -> sistemi ac (SADECE log), 0 = kapali (varsayilan)
//   /eventflag combo_multihit_ban 1   -> ban ac: yalniz BINEKTEYKEN olusan ihlaller sayilir
//                                        (olcumle dogrulanan tek durum)
//   /eventflag combo_multihit_ban 2   -> ban ac: yaya ihlaller de sayilir (once logdan dogrula!)
//   /eventflag combo_multihit_ban 0   -> ban kapali (varsayilan)
//   /eventflag combo_multihit_all_jobs 1 -> tum siniflari izle (varsayilan 0 = YALNIZ savasci;
//                                        bilinen bot yalniz savasci oynatiyor)
// Ban: c_iBanWindowSec (10 dk) icinde c_iBanStrikes (3) ihlal -> account BLOCK + DC.
// GM'ler asla banlanmaz; saatlik ban tavani c_iMaxBansPerHour (20).
//
// Log: <locale>/combo_multihit_YYYYMMDD.log (pickup_auth_failures ile ayni klasor)
//   STRIKE : ihlal (her biri ayrintili)        NOTE : esik alti ama ayni komboda cift vurus var
//   BLOCK  : ban uygulandi                     BLOCK-SKIP : ban atlandi (GM / tavan / SQL)

// CG_MOVE FUNC_COMBO / FUNC_ATTACK alindiginda (yeni kombo penceresi baslar).
void ComboMultiHit_OnCombo(LPCHARACTER ch);

// CG_ATTACK tip 0 (normal vurus) gecerli bir hedefe alindiginda.
void ComboMultiHit_OnAttack(LPCHARACTER ch, LPCHARACTER victim);

#endif // ENABLE_COMBO_MULTIHIT_DETECT

#endif
