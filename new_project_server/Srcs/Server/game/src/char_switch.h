#ifndef __INC_METIN_II_GAME_CHAR_SWITCH_H__
#define __INC_METIN_II_GAME_CHAR_SWITCH_H__

// Karakter Gecisi (ENABLE_CHAR_SWITCH_LINGER)
//
// Tek client ile oynayan oyuncu, baska hesabindaki ikinci karakterine gecerken ilk karakteri
// oyunda birakabilir. Oyunda kalan karakterin DESC'i "bekleyen oturum"a donusur: soketi yoktur,
// karakteri dunyada durur. Iki oturum ayni core'daysa gecis baglanti koparilmadan yapilir:
// client soketi (transport) iki DESC arasinda yer degistirir, hesap/karakter (oturum) yerinde kalir.
//
// Client -> Server (sohbet komutu):
//   /charswitch go            gecis istegi
//   /charswitch commit        client oyun penceresini kapatti, gecisi uygula
//   /charswitch link <t1> <t2> bekleyen karakterle esles (her oyuna giriste)
//   /charswitch drop          bekleyen karakteri oyundan cikar
//   /charswitch state         durumu sor
//
// Server -> Client (CHAT_TYPE_COMMAND):
//   charswitch_ok <imparatorluk>          esli bekleyen var: client commit gondersin
//   charswitch_relog <t1> <t2>            esli bekleyen yok: client diger hesaba normal giris yapsin
//   charswitch_fail                       istek reddedildi (aciklama CHAT_TYPE_INFO ile gider)
//   charswitch_done <0|1>                 yukleme bitti: 1 = diger karaktere gecildi
//   charswitch_state <0|1> <isim> <kalan_sn> <t1> <t2>
//
// Event flag'ler: charswitch_off (1 = sistem kapali), charswitch_ttl (bekleme suresi, saniye)

#ifdef ENABLE_CHAR_SWITCH_LINGER

namespace charswitch
{
	// io_loop: client soketi koptu. true donerse DESC kapatilmaz, bekleyen oturuma donusur.
	bool	OnSocketDead(LPDESC d);

	// DESC_MANAGER::DestroyClosed: soket kopusu isaretlenmis DESC'i sonuclandirir.
	void	OnDestroyClosedTick(LPDESC d);

	// DESC::Destroy: esli oturumu ayirir; canli oturum bittiyse bekleyeni de cikarir.
	void	OnDescDestroy(LPDESC d);

	// CInputMain: client yukleme ekranini bitirdi (hold durumunda HEADER_CG_ENTERGAME).
	void	OnEnterGame(LPDESC d);
}

#endif

#endif
