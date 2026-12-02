#include "stdafx.h"
#include "../../common/CommonDefines.h"

#ifdef ENABLE_GM_DECOY

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "../../common/tables.h"
#include "packet.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "event.h"
#include "gm.h"
#include "questmanager.h"
#include "gm_decoy.h"

#include <cmath>
#include <cstring>
#include <iterator>
#include <map>
#include <string>

namespace
{
	// Ortalama aralik (saniye) ve +-%25 oynama: sabit periyot = dedektorun filtreleyebilecegi imza.
	const int c_iDefaultIntervalSec = 60;
	const int c_iMinIntervalSec     = 10;	// event flag ile verilebilecek en kucuk ortalama
	// Oyuna giristen sonraki ilk yem (afekt/gorus yuklemesi otursun).
	const int c_iFirstDelayMinSec   = 20;
	const int c_iFirstDelayMaxSec   = 60;
	// Sahte GM'in "gorus alaninda" kaldigi sure.
	const int c_iLifeMinSec         = 4;
	const int c_iLifeMaxSec         = 12;
	// Oyuncuya uzaklik (gorus mesafesi icinde, dibinde degil).
	const int c_iSpawnDistMin       = 600;
	const int c_iSpawnDistMax       = 2500;
	// Oyuncu henuz oyun fazinda degilse (yukleniyor) yeniden deneme.
	const int c_iRetrySec           = 5;

	// GORUNUM (2026-11-25 duzeltmesi): sahte GM, IZLEYICININ KENDI gorunumuyle gider (irk,
	// zirh, silah, sac, kusak, binek). Gerekce: stok client gorunmez karakter icin de tam bir
	// instance kurar ve modelini/dokularini/animasyonunu diskten ESZAMANLI yukler; kullanilmayan
	// kaynagi 30 sn sonra bellekten atar (EterLib/ResourceManager.cpp c_Deleting_Wait_Time).
	// Eski surum her yemde rastgele bir GM adina gore FARKLI irk/ekipman yolluyordu -> ~60 sn'de
	// bir soguk yukleme = tum oyuncularda anlik takilma (canli sikayet). Izleyicinin kendi
	// karakterinin kaynaklari ise her zaman bellektedir -> disk okuma yok, takilma yok.
	// Karakter gorunmez oldugu icin oyuncu fark gormez; dedektor ada ve AFF_YMIR'e bakar.
	std::map<std::string, DWORD> s_mapGMLevel;			// GM adi -> son gorulen gercek seviye
	std::map<DWORD, DWORD> s_mapToken;					// PID -> gecerli zamanlayici jetonu
	DWORD s_dwTokenSeq = 0;

	bool IsDecoyEnabled()
	{
		return quest::CQuestManager::instance().GetEventFlag("gm_decoy_off") == 0;
	}

	int NextIntervalSec()
	{
		int iBase = quest::CQuestManager::instance().GetEventFlag("gm_decoy_sec");
		if (iBase < c_iMinIntervalSec)
			iBase = c_iDefaultIntervalSec;

		return number(iBase * 3 / 4, iBase * 5 / 4);
	}

	// Seviye yalniz isim etiketindeki yazidir (kaynak yuklemez): GM bu core'a girdiyse gercek
	// seviyesi, girmediyse azami seviye.
	DWORD GetDecoyLevel(const std::string& c_rstName)
	{
		const std::map<std::string, DWORD>::const_iterator it = s_mapGMLevel.find(c_rstName);
		return (it != s_mapGMLevel.end()) ? it->second : (DWORD) gPlayerMaxLevel;
	}

	// gmlist'ten rastgele bir GM adi. Liste bossa false (yem gonderilmez).
	bool PickGMName(std::string& r_stName)
	{
		if (g_map_GM.empty())
			return false;

		std::map<std::string, tGM>::const_iterator it = g_map_GM.begin();
		std::advance(it, number(0, (int) g_map_GM.size() - 1));
		r_stName = it->first;
		return !r_stName.empty();
	}

	// Yem bu oyuncuya su an gonderilebilir mi?
	bool CanReceiveDecoy(LPCHARACTER ch)
	{
		if (!IsDecoyEnabled())
			return false;

		if (ch->GetGMLevel() > GM_PLAYER)
			return false;	// GM'lere (ve test_server'da herkese) gonderilmez

		if (ch->IsObserverMode() || ch->IsWarping() || !ch->GetSectree())
			return false;

		// Donusmus (polymorph) oyuncunun kendi PC modeli clientte yuklu olmayabilir -> soguk
		// yukleme riski; donusum bitene kadar yem gonderilmez.
		if (ch->IsPolymorphed())
			return false;

		return true;
	}

	// Sahte GM'i oyuncuya unicast eder; gonderilen VID'i (basarisizsa 0) dondurur.
	// Paket dizisi CHARACTER::EncodeInsertPacket'in bir PC icin gonderdigiyle aynidir.
	DWORD SendDecoy(LPCHARACTER ch)
	{
		const LPDESC d = ch->GetDesc();
		if (!d)
			return 0;

		std::string stName;
		if (!PickGMName(stName))
			return 0;

		const float fAngle = (float) number(0, 359) * 3.14159265f / 180.0f;
		const int iDist = number(c_iSpawnDistMin, c_iSpawnDistMax);

		// gercek AllocVID: wire'da gercek bir karakter VID'inden ayirt edilemez, carpisma olmaz
		const DWORD dwVID = CHARACTER_MANAGER::instance().AllocVID();

		TPacketGCCharacterAdd pack;
		memset(&pack, 0, sizeof(pack));
		pack.header = HEADER_GC_CHARACTER_ADD;
		pack.dwVID = dwVID;
		pack.bType = CHAR_TYPE_PC;
		pack.angle = (float) number(0, 359);
		pack.x = ch->GetX() + (long) (cosf(fAngle) * (float) iDist);
		pack.y = ch->GetY() + (long) (sinf(fAngle) * (float) iDist);
		pack.z = 0;
		// izleyicinin kendi irki/hizlari (bkz. GORUNUM notu): clientte zaten yuklu kaynaklar
		pack.wRaceNum = ch->GetRaceNum();
		pack.bMovingSpeed = (BYTE) ch->GetLimitPoint(POINT_MOV_SPEED);
		pack.bAttackSpeed = (BYTE) ch->GetLimitPoint(POINT_ATT_SPEED);
		pack.bStateFlag = 0;

		// GM logosu + gorunmezlik: gercek /invisible GM'in tasidigi iki bit.
		// Gorunmezlik SART: stok client karakteri cizmez/isim gostermez/minimap'e koymaz.
		TAffectFlag afDecoy;
		afDecoy.Set(AFF_YMIR);
		afDecoy.Set(AFF_INVISIBILITY);
		pack.dwAffectFlag[0] = afDecoy.bits[0];
		pack.dwAffectFlag[1] = afDecoy.bits[1];

		TPacketGCCharacterAdditionalInfo addPacket;
		memset(&addPacket, 0, sizeof(addPacket));
		addPacket.header = HEADER_GC_CHAR_ADDITIONAL_INFO;
		addPacket.dwVID = dwVID;
		strlcpy(addPacket.name, stName.c_str(), sizeof(addPacket.name));
		// izleyicinin kendi ekipman gorunumu ve binegi: hepsi clientte bellekte
		addPacket.awPart[CHR_EQUIPPART_ARMOR] = ch->GetPart(PART_MAIN);
		addPacket.awPart[CHR_EQUIPPART_WEAPON] = ch->GetPart(PART_WEAPON);
		addPacket.awPart[CHR_EQUIPPART_HEAD] = ch->GetPart(PART_HEAD);
		addPacket.awPart[CHR_EQUIPPART_HAIR] = ch->GetPart(PART_HAIR);
#ifdef ENABLE_ACCE_COSTUME_SYSTEM
		addPacket.awPart[CHR_EQUIPPART_ACCE] = ch->GetPart(PART_ACCE);
#endif
		// Her zaman izleyicinin imparatorlugu: baska imparatorluk + gorunmez karakter, stok
		// clientte savrulan kilicin "dusman oyuncuya" carpmasina (bos vurus paketi) yol acardi.
		addPacket.bEmpire = ch->GetEmpire();
		addPacket.dwGuildID = 0;
		addPacket.dwLevel = GetDecoyLevel(stName);
		addPacket.sAlignment = 0;
		addPacket.bPKMode = PK_MODE_PROTECT;	// SetPlayerProto GM'leri PROTECT'e alir
		addPacket.dwMountVnum = ch->GetMountVnum();
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
		strlcpy(addPacket.country, d->GetCountryName().c_str(), sizeof(addPacket.country));
#endif

		d->Packet(&pack, sizeof(pack));
		d->Packet(&addPacket, sizeof(addPacket));

		sys_log(1, "GM_DECOY: add vid=%u name=%s to pid=%u player=%s", dwVID, stName.c_str(), ch->GetPlayerID(), ch->GetName());
		return dwVID;
	}

	void SendDecoyDelete(LPCHARACTER ch, DWORD dwVID)
	{
		const LPDESC d = ch->GetDesc();
		if (!d)
			return;

		TPacketGCCharacterDelete pack;
		pack.header = HEADER_GC_CHARACTER_DEL;
		pack.id = dwVID;
		d->Packet(&pack, sizeof(pack));
	}

	EVENTINFO(gm_decoy_event_info)
	{
		DWORD dwPID;
		DWORD dwToken;
		DWORD dwLiveVID;	// 0 = su an bu oyuncuda canli sahte GM yok

		gm_decoy_event_info() : dwPID(0), dwToken(0), dwLiveVID(0) {}
	};

	// Oyuncu basina tek zamanlayici; iki durum arasinda gider gelir:
	//   canli yem yok -> yem gonder, omru kadar bekle
	//   canli yem var -> sil paketi gonder, bir sonraki araliga kadar bekle
	// Karakter isaretcisi TUTULMAZ (her atista PID ile aranir): warp/cikista sarkan isaretci olmaz.
	EVENTFUNC(gm_decoy_event)
	{
		gm_decoy_event_info* info = dynamic_cast<gm_decoy_event_info*>(event->info);
		if (info == NULL)
			return 0;

		// Yeni bir Entergame bu oyuncu icin taze zamanlayici kurduysa eskisi sessizce biter
		// (ayni core icinde harita degisimi: ayni PID, yeni karakter nesnesi).
		const std::map<DWORD, DWORD>::iterator itToken = s_mapToken.find(info->dwPID);
		if (itToken == s_mapToken.end() || itToken->second != info->dwToken)
			return 0;

		const LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(info->dwPID);
		if (!ch || !ch->GetDesc())
		{
			s_mapToken.erase(itToken);	// oyuncu cikti
			return 0;
		}

		// Yukleme fazinda (karakter yaratildi, Entergame gelmedi): client instance listesi
		// zaten sifirlandi; canli yemi unut, kisa sure sonra yeniden bak.
		if (!ch->GetDesc()->IsPhase(PHASE_GAME))
		{
			info->dwLiveVID = 0;
			return PASSES_PER_SEC(c_iRetrySec);
		}

		if (info->dwLiveVID != 0)
		{
			SendDecoyDelete(ch, info->dwLiveVID);
			info->dwLiveVID = 0;
			return PASSES_PER_SEC(NextIntervalSec());
		}

		if (!CanReceiveDecoy(ch))
			return PASSES_PER_SEC(NextIntervalSec());

		info->dwLiveVID = SendDecoy(ch);
		if (info->dwLiveVID == 0)
			return PASSES_PER_SEC(NextIntervalSec());

		return PASSES_PER_SEC(number(c_iLifeMinSec, c_iLifeMaxSec));
	}
}

void GMDecoy_OnEnterGame(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC() || !ch->GetDesc())
		return;

	// Gercek GM (gmlist'te kayitli): seviyesini kaydet, yem gonderme.
	if (ch->GetGMLevel() > GM_PLAYER)
	{
		if (g_map_GM.find(ch->GetName()) != g_map_GM.end())
			s_mapGMLevel[ch->GetName()] = (DWORD) ch->GetLevel();
		return;
	}

	// Jetonu yenile: bu PID icin bekleyen eski zamanlayici (varsa) ilk atisinda biter.
	const DWORD dwToken = ++s_dwTokenSeq;
	s_mapToken[ch->GetPlayerID()] = dwToken;

	gm_decoy_event_info* info = AllocEventInfo<gm_decoy_event_info>();
	info->dwPID = ch->GetPlayerID();
	info->dwToken = dwToken;
	event_create(gm_decoy_event, info, PASSES_PER_SEC(number(c_iFirstDelayMinSec, c_iFirstDelayMaxSec)));
}

#endif // ENABLE_GM_DECOY
