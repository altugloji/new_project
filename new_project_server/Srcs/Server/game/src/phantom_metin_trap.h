#pragma once

#include "../../common/CommonDefines.h"

#ifdef ENABLE_PHANTOM_METIN_TRAP

#include "typedef.h"

// Phantom metin tuzagi (sahte tas honeypot, tar-pit):
// Listedeki bir tas kesilince (liste + tas bazli seviye siniri: phantom_metin_trap.cpp
// c_aPhantomStones) katile unicast edilir: GERCEK tas vnum'u (kesilen tasla ayni) +
// bType=STONE ile sahte bir CHARACTER_ADD paketi gonderilir.
// DOGUM (2026-11-25): tas olur olmez degil, 5-40 sn rastgele gecikmeyle, oyuncunun 15-40 m
// cevresinde; paketteki yon rastgele, hizlar olen gercek tasin degerleri. Gerekce: clientless
// bot phantom'u "olumden 0 sn sonra, sabit bantta beliren metin" diye eliyordu.
// GORUNMEZLIK (2026-11-25, kullanici karari; c_bPhantomInvisible): phantom AFF_INVISIBILITY
// bitiyle gider -> stok client tasi CIZMEZ, ismini gostermez, tiklatmaz; insan oyuncu ona
// vuramaz, dolayisiyla esigi asan = stok-disi client ve enforce guvenle acilabilir.
// BEDELI: gercek bir tas tam candayken bu biti tasimaz -> biti kontrol eden bot phantom'u
// atlayabilir; ayni bit taslarda STONE_SMOKE2 oldugu icin bos noktada hafif duman gorunur
// ve gorunmez carpisma kalir. (2026-09-12..2026-11-24 arasi bit kapaliydi.)
// Tas ASLA olmez: vurana sahte hasar/HP% paketi gonderilir (HP %1 tabanina iner), boylece
// bot oyalanip vurmaya devam eder; vuruldukca kaybolmaz (omru her vuruSta tazelenir).
// HIC saldirilmazsa 30sn sonra kaybolur.
// Tespit olcutu: oyuncunun phantom'lara harcadigi KUMULATIF AKTIF saldiri suresi
// (c_iSustainLogSec=75sn; zincir halkalari boyunca tasinir) -> phantom_trap.log + sys_err.
// Enforce (/phantom_trap_enforce) ACIKsa esik asilinca account BLOCK + aninda DC.
// Ana anahtar: /phantom_trap, CONFIG: phantom_trap / phantom_trap_enforce.

// Tas oldugunde tetikleyici (char_battle.cpp CHARACTER::Dead icinden cagrilir).
void PhantomTrap_OnStoneKilled(LPCHARACTER pkStone, LPCHARACTER pkKiller);

// Client'tan hedef VID tasiyan paketlerde CHARACTER_MANAGER::Find'dan ONCE cagrilir.
// dwVID kayitli bir phantom'a aitse loglar/cezalandirir ve true doner (paket yutulur).
bool PhantomTrap_CheckHit(LPCHARACTER ch, DWORD dwVID, const char* c_pszPacket);

#endif
