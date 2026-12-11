#include "stdafx.h"

#ifdef ENABLE_CHAR_SWITCH_LINGER

#include <vector>
#include <unordered_set>

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "desc.h"
#include "desc_client.h"
#include "desc_manager.h"
#include "char.h"
#include "char_manager.h"
#include "item.h"
#include "packet.h"
#include "cmd.h"
#include "affect.h"
#include "pvp.h"
#include "messenger_manager.h"
#include "guild.h"
#include "guild_manager.h"
#include "party.h"
#include "dungeon.h"
#include "war_map.h"
#include "questmanager.h"
#include "building.h"
#include "marriage.h"
#include "wedding.h"
#include "arena.h"
#include "sectree_manager.h"
#include "log.h"
#ifdef ENABLE_FFA_EVENT
#include "ffa_event.h"
#endif
#ifdef ENABLE_ITEM_SHOP_SYSTEM
#include "item_shop.h"
#endif
#ifdef ENABLE_LUCKY_DRAW
#include "LuckyDraw.h"
#endif
#include "char_switch.h"

// char_affect.cpp
extern void SendAffectAddPacket(LPDESC d, CAffect * pkAff);
// input_login.cpp (etkinlik bonus duyurulari; LC_TEXT metinleri orada)
extern void CharSwitch_SendBonusInfo(LPCHARACTER ch);

namespace
{
	const int	CS_DEFAULT_TTL_SEC		= 900;		// bekleyen karakterin oyunda kalma suresi (event flag: charswitch_ttl)
	const int	CS_MIN_TTL_SEC			= 60;
	const int	CS_MAX_TTL_SEC			= 7200;
	const int	CS_MAX_LINK_FAILS		= 5;		// bir oturumun yanlis anahtarla esleme denemesi siniri
	const DWORD	CS_ARM_WINDOW_MS		= 20000;	// "relog" cevabindan sonra soket kopusu bu sure icinde beklemeye cevrilir
	const DWORD	CS_COMMIT_WINDOW_MS		= 15000;	// "ok" cevabindan sonra commit bekleme suresi
	const DWORD	CS_HOLD_TIMEOUT_MS		= 45000;	// client yukleme ekraninda en fazla bu kadar kalabilir
	const DWORD	CS_SWITCH_COOLDOWN_MS	= 2000;		// iki gecis arasi en az sure

	// bekleyen (soketsiz) veya yukleme bekleyen DESC handle'lari; isaretci tutulmaz, her kullanimda handle ile aranir
	std::unordered_set<DWORD>	s_setTracked;
	bool						s_bSweepRunning = false;

	bool IsDisabled()
	{
		return quest::CQuestManager::instance().GetEventFlag("charswitch_off") != 0;
	}

	int GetTTL()
	{
		int iTTL = quest::CQuestManager::instance().GetEventFlag("charswitch_ttl");

		if (iTTL <= 0)
			iTTL = CS_DEFAULT_TTL_SEC;

		return MINMAX(CS_MIN_TTL_SEC, iTTL, CS_MAX_TTL_SEC);
	}

	// Esleme anahtari: client bu iki sayiyi tasir, bekleyen karakterle yeniden eslemek icin gonderir.
	void NewToken(LPDESC d)
	{
		DESC::SCharSwitch & cs = d->CS();

		cs.adwToken[0] = (DWORD) thecore_random() ^ ((DWORD) thecore_random() << 16) ^ d->GetLoginKey();
		cs.adwToken[1] = (DWORD) thecore_random() ^ ((DWORD) thecore_random() << 13) ^ get_dword_time() ^ (d->GetHandle() << 20);

		if (!cs.adwToken[0])
			cs.adwToken[0] = 1;
		if (!cs.adwToken[1])
			cs.adwToken[1] = 1;
	}

	bool IsPlayablePhase(LPDESC d)
	{
		return d->IsPhase(PHASE_GAME) || d->IsPhase(PHASE_DEAD);
	}

	void SendClientPhase(LPDESC d, BYTE bPhase)
	{
		// DESC'in sunucu tarafindaki fazi degismez (PHASE_GAME/DEAD kalir); yalniz client'a faz bildirilir
		TPacketGCPhase pack;
		pack.header = HEADER_GC_PHASE;
		pack.phase = bPhase;
		d->Packet(&pack, sizeof(pack));
	}

	void Fail(LPCHARACTER ch, const char * c_pszMsg)
	{
		if (c_pszMsg)
			ch->ChatPacket(CHAT_TYPE_INFO, "%s", c_pszMsg);

		ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_fail");
	}

	// Karakter "bekleyen" olabilir mi? Olamiyorsa oyuncuya gosterilecek aciklama doner.
	const char * CheckCanLinger(LPCHARACTER ch)
	{
		if (!ch || !ch->GetDesc())
			return "Karakter bulunamadi.";

		// WarpSet karakteri sectree'den cikarir: sectree yoksa isinlanma suruyor demektir
		if (!ch->GetSectree())
			return "Isinlanma sirasinda karakter degistirilemez.";

		if (ch->IsObserverMode())
			return "Izleyici modunda karakter degistirilemez.";

		if (ch->GetExchange() || ch->GetMyShop() || ch->GetShopOwner() || ch->IsOpenSafebox() || ch->IsCubeOpen()
#ifdef OFFLINE_SHOP
			|| ch->IsEditingShop()
#endif
#ifdef ENABLE_SAFE_TRADE_SYSTEM
			|| ch->GetSafeTrade() || ch->IsSafeTradeClaiming()
#endif
			)
			return "Ticaret, pazar veya depo penceresi acikken karakter degistirilemez.";

#ifdef ENABLE_BOT_CONTROL
		if (ch->IsAtBotControl())
			return "Bot kontrolu sirasinda karakter degistirilemez.";
#endif

		const long lMapIndex = ch->GetMapIndex();

		if (lMapIndex >= 10000 || ch->GetDungeon() || ch->GetWarMap())
			return "Bu haritada karakter degistirilemez.";

		if (lMapIndex == 113 ||
			CArenaManager::instance().IsArenaMap(lMapIndex) ||
			CWarMapManager::instance().IsWarMap(lMapIndex) ||
			marriage::WeddingManager::instance().IsWeddingMap(lMapIndex)
#ifdef ENABLE_FFA_EVENT
			|| CFFAManager::instance().IsFFAMap(lMapIndex)
#endif
			)
			return "Bu haritada karakter degistirilemez.";

		quest::PC * pPC = quest::CQuestManager::instance().GetPCForce(ch->GetPlayerID());

		if (pPC && pPC->IsRunning())
			return "Gorev penceresi acikken karakter degistirilemez.";

		return nullptr;
	}

	void Unlink(LPDESC d)
	{
		const DWORD dwPartner = d->CS().dwPartnerHandle;
		d->CS().dwPartnerHandle = 0;

		if (!dwPartner)
			return;

		LPDESC pkPartner = DESC_MANAGER::instance().FindByHandle(dwPartner);

		if (pkPartner && pkPartner->CS().dwPartnerHandle == d->GetHandle())
			pkPartner->CS().dwPartnerHandle = 0;
	}

	// d'nin esli, gecise hazir bekleyen oturumu (yoksa nullptr)
	LPDESC GetLinkedGhost(LPDESC d)
	{
		const DWORD dwPartner = d->CS().dwPartnerHandle;

		if (!dwPartner)
			return nullptr;

		LPDESC pkGhost = DESC_MANAGER::instance().FindByHandle(dwPartner);

		if (!pkGhost || pkGhost == d)
			return nullptr;

		DESC::SCharSwitch & gcs = pkGhost->CS();

		if (gcs.dwPartnerHandle != d->GetHandle() || gcs.bLinger != DESC::CS_LINGER_ON || gcs.bHold)
			return nullptr;

		LPCHARACTER pkGhostCh = pkGhost->GetCharacter();

		if (!pkGhostCh || pkGhostCh->GetDesc() != pkGhost || !IsPlayablePhase(pkGhost))
			return nullptr;

		if (!pkGhostCh->GetSectree())
			return nullptr;

		return pkGhost;
	}

	LPDESC FindGhostByToken(DWORD dwToken1, DWORD dwToken2)
	{
		if (!dwToken1 || !dwToken2)
			return nullptr;

		for (auto it = s_setTracked.begin(); it != s_setTracked.end(); ++it)
		{
			LPDESC pkGhost = DESC_MANAGER::instance().FindByHandle(*it);

			if (!pkGhost)
				continue;

			const DESC::SCharSwitch & gcs = pkGhost->CS();

			if (gcs.bLinger == DESC::CS_LINGER_ON && gcs.adwToken[0] == dwToken1 && gcs.adwToken[1] == dwToken2)
				return pkGhost;
		}

		return nullptr;
	}

	void SendState(LPDESC d)
	{
		LPCHARACTER ch = d->GetCharacter();

		if (!ch)
			return;

		LPDESC pkGhost = GetLinkedGhost(d);

		if (!pkGhost)
		{
			ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_state 0 - 0 0 0");
			return;
		}

		const DESC::SCharSwitch & gcs = pkGhost->CS();
		int iLeft = (int) gcs.dwExpire - (int) get_global_time();

		if (iLeft < 0)
			iLeft = 0;

		ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_state 1 %s %d %u %u",
				pkGhost->GetCharacter()->GetName(), iLeft, gcs.adwToken[0], gcs.adwToken[1]);
	}

	// ------------------------------------------------------------------
	// Periyodik tarama: bekleme suresi dolanlar ve yuklemede takilanlar
	// ------------------------------------------------------------------
	EVENTINFO(charswitch_sweep_info)
	{
		int	iDummy;

		charswitch_sweep_info() : iDummy(0) {}
	};

	EVENTFUNC(charswitch_sweep_event)
	{
		if (s_setTracked.empty())
		{
			s_bSweepRunning = false;
			return 0;
		}

		const DWORD dwNow = get_dword_time();
		const DWORD dwNowGlobal = (DWORD) get_global_time();
		const bool bDisabled = IsDisabled();

		const std::vector<DWORD> vecHandles(s_setTracked.begin(), s_setTracked.end());

		for (size_t i = 0; i < vecHandles.size(); ++i)
		{
			const DWORD dwHandle = vecHandles[i];
			LPDESC d = DESC_MANAGER::instance().FindByHandle(dwHandle);

			if (!d || d->IsPhase(PHASE_CLOSE))
			{
				s_setTracked.erase(dwHandle);
				continue;
			}

			DESC::SCharSwitch & cs = d->CS();

			if (cs.bHold)
			{
				if (dwNow - cs.dwHoldTime > CS_HOLD_TIMEOUT_MS)
				{
					sys_log(0, "CHARSWITCH: hold timeout, closing handle %u", dwHandle);
					d->SetPhase(PHASE_CLOSE);
					s_setTracked.erase(dwHandle);
				}

				continue;
			}

			if (cs.bLinger == DESC::CS_LINGER_ON)
			{
				if (bDisabled || dwNowGlobal >= cs.dwExpire || !d->GetCharacter())
				{
					sys_log(0, "CHARSWITCH: linger expired, closing handle %u (%s)", dwHandle,
							d->GetCharacter() ? d->GetCharacter()->GetName() : "-");
					d->SetPhase(PHASE_CLOSE);	// normal cikis: karakter kaydedilir, esli client'a OnDescDestroy haber verir
					s_setTracked.erase(dwHandle);
				}

				continue;
			}

			s_setTracked.erase(dwHandle);
		}

		return PASSES_PER_SEC(1);
	}

	void Track(LPDESC d)
	{
		s_setTracked.insert(d->GetHandle());

		if (s_bSweepRunning)
			return;

		s_bSweepRunning = true;

		charswitch_sweep_info * info = AllocEventInfo<charswitch_sweep_info>();
		event_create(charswitch_sweep_event, info, PASSES_PER_SEC(1));
	}

	void OnBecomeGhost(LPCHARACTER ch)
	{
		ch->SetCharSwitchGhost(true);

		// cikis geri sayimi varsa iptal (karakter cikmiyor, bekliyor)
		if (ch->m_pkTimedEvent)
			event_cancel(&ch->m_pkTimedEvent);
	}

	// ------------------------------------------------------------------
	// Client'a karakter verisi (yukleme ekrani + oyuna giris esitlemesi)
	// ------------------------------------------------------------------
	void SendQuickslots(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();

		for (int i = 0; i < QUICKSLOT_MAX_NUM; ++i)
		{
			TQuickslot * pSlot = nullptr;

			if (!ch->GetQuickslot(i, &pSlot) || !pSlot || pSlot->type == 0)
				continue;

			struct packet_quickslot_add pack;
			pack.header	= HEADER_GC_QUICKSLOT_ADD;
			pack.pos	= i;
			pack.slot	= *pSlot;
			d->Packet(&pack, sizeof(pack));
		}
	}

	// CHARACTER::SetItem icindeki HEADER_GC_ITEM_SET paketi ile ayni icerik
	void SendItemSet(LPDESC d, const TItemPos & Cell, LPITEM pItem)
	{
		TPacketGCItemSet pack;
		memset(&pack, 0, sizeof(pack));
		pack.header = HEADER_GC_ITEM_SET;
		pack.Cell = Cell;

		pack.count = pItem->GetCount();
		pack.vnum = pItem->GetVnum();
		pack.flags = pItem->GetFlag();
		pack.anti_flags	= pItem->GetAntiFlag();
		pack.highlight = (Cell.window_type == DRAGON_SOUL_INVENTORY);

		thecore_memcpy(pack.alSockets, pItem->GetSockets(), sizeof(pack.alSockets));
		thecore_memcpy(pack.aAttr, pItem->GetAttributes(), sizeof(pack.aAttr));

#ifdef ENABLE_ITEM_ENCHANT_USE_COUNT
		pack.dwEnchantUseCount = pItem->GetEnchantUseCount();
#endif
#ifdef ENABLE_ITEM_UPGRADE_OWNER
		strlcpy(pack.szUpgradeOwner, pItem->GetUpgradeOwner(), sizeof(pack.szUpgradeOwner));
#endif
#ifdef ENABLE_SOULBIND_SYSTEM
		pack.sealbind = pItem->GetSealBindTime();
#endif

		d->Packet(&pack, sizeof(TPacketGCItemSet));
	}

	void SendItems(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();

		// envanter + kusanilanlar + kemer (ayni hucre dizisi)
		for (int i = 0; i < INVENTORY_AND_EQUIP_SLOT_MAX; ++i)
		{
			const TItemPos Cell(INVENTORY, i);
			const LPITEM pItem = ch->GetItem(Cell);

			if (pItem)
				SendItemSet(d, Cell, pItem);
		}

		for (int i = 0; i < DRAGON_SOUL_INVENTORY_MAX_NUM; ++i)
		{
			const TItemPos Cell(DRAGON_SOUL_INVENTORY, i);
			const LPITEM pItem = ch->GetItem(Cell);

			if (pItem)
				SendItemSet(d, Cell, pItem);
		}
	}

	// Client'i yukleme ekranina alir ve d'nin karakterini ana karakter olarak bildirir.
	// ENTERGAME gelene kadar d'ye baska paket gonderilmez (hold).
	void BeginHold(LPDESC d, bool bSwapped, const char * c_pszMsg)
	{
		LPCHARACTER ch = d->GetCharacter();
		DESC::SCharSwitch & cs = d->CS();

		cs.bHold = true;
		cs.bResultSwapped = bSwapped;
		cs.dwHoldTime = get_dword_time();
		cs.c_pszHoldMsg = c_pszMsg;
		Track(d);

		cs.bHoldBypass = true;

		SendClientPhase(d, PHASE_LOADING);

		// gecilen hesabin karakter listesi + lonca isareti anahtari (client karakter secim onbellegini yeniler;
		// client tarafi: PythonNetworkStreamPhaseLoading.cpp HEADER_GC_LOGIN_SUCCESS4)
		d->SendLoginSuccessPacket();

		ch->MainCharacterPacket();

		const long lMapIndex = ch->GetMapIndex();
		const TMapRegion * rMapRgn = SECTREE_MANAGER::instance().GetMapRegion(lMapIndex >= 10000 ? lMapIndex / 10000 : lMapIndex);

		if (rMapRgn)
			DESC_MANAGER::instance().SendClientPackageSDBToLoadMap(d, rMapRgn->strMapName.c_str());

		ch->PointsPacket();
		ch->SkillLevelPacket();

		cs.bHoldBypass = false;
	}

	// Zaten dunyada olan karakterin durumunu yeni baglanan client'a gonderir
	// (CInputLogin::Entergame'in client'a gonderdigi her seyin karsiligi; dunyaya yeniden ekleme YOK).
	void Resync(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();

		ch->CharSwitchResyncView();

		if (ch->IsDead())
		{
			TPacketGCDead pack;
			pack.header = HEADER_GC_DEAD;
			pack.vid = ch->GetVID();
			d->Packet(&pack, sizeof(pack));
		}

#if !defined(ENABLE_GF_ATLAS_MARK_INFO)
		SECTREE_MANAGER::instance().SendNPCPosition(ch);
#endif

		ch->PointsPacket();
		ch->SkillLevelPacket();

		// Esya ve hizli erisim cubugu oyun fazinda gonderilir: yukleme sirasinda degisen bir sey kacmaz
		SendItems(ch);
		SendQuickslots(ch);

		{
			const std::list<CAffect *> & rkAffects = ch->GetAffectContainer();

			for (auto it = rkAffects.begin(); it != rkAffects.end(); ++it)
			{
				if (*it)
					SendAffectAddPacket(d, *it);
			}
		}

		CPVPManager::instance().SendList(d);

		MessengerManager::instance().CharSwitchResendList(ch->GetName());

		CPartyManager::instance().SetParty(ch);

		{
			CGuild * pGuild = ch->GetGuild();

			if (pGuild)
			{
				pGuild->SendAllGradePacket(ch);
				pGuild->SendGuildInfoPacket(ch);
				pGuild->SendListPacket(ch);
				pGuild->SendSkillInfoPacket(ch);
				pGuild->SendEnemyGuild(ch);
			}
		}

		CGuildManager::instance().SendGuildWar(ch);

		building::CManager::instance().SendLandList(d, ch->GetMapIndex());

		{
			// es bilgisi (marriage::CManager::Login cagrilmaz: karsi tarafa yeniden "giris yapti" bildirimi gitmesin)
			marriage::TMarriage * pMarriage = marriage::CManager::instance().Get(ch->GetPlayerID());

			if (pMarriage && pMarriage->is_married)
			{
				TPacketGCLoverInfo pLover;
				pLover.header = HEADER_GC_LOVER_INFO;
				strlcpy(pLover.name,
						(pMarriage->m_pid1 == ch->GetPlayerID()) ? pMarriage->name2.c_str() : pMarriage->name1.c_str(),
						sizeof(pLover.name));
				pLover.love_point = pMarriage->GetMarriagePoint();
				d->Packet(&pLover, sizeof(pLover));

				if (pMarriage->IsOnline())
					ch->ChatPacket(CHAT_TYPE_COMMAND, "lover_login");
			}
		}

#ifdef ENABLE_ITEM_SHOP_SYSTEM
		CItemShopManager::instance().SendClientPacket(ch);
		ch->RefreshDragonCoin();
#endif

		TPacketGCTime p;
		p.bHeader = HEADER_GC_TIME;
		p.time = get_global_time();
		d->Packet(&p, sizeof(p));

		TPacketGCChannel p2;
		p2.header = HEADER_GC_CHANNEL;
		p2.channel = g_bChannel;
		d->Packet(&p2, sizeof(p2));

#ifdef ENABLE_GUILD_TOKEN_AUTH
		ch->SendGuildToken();
#endif

#ifdef ENABLE_LUCKY_DRAW
		if (CLuckyDraw::Instance().IsLuckyDrawActivated())
		{
			ch->ChatPacket(CHAT_TYPE_COMMAND, "lucky_draw_state 1");
			ch->ChatPacket(CHAT_TYPE_COMMAND, "lucky_draw_promo");
		}
#endif

		CharSwitch_SendBonusInfo(ch);

		if (ch->IsGM())
			ch->ChatPacket(CHAT_TYPE_COMMAND, "ConsoleEnable");

		quest::CQuestManager::instance().BroadcastEventFlagOnLogin(ch);

		ch->QuerySafeboxSize();

#ifdef SKILL_SELECT
		ch->CheckSkills();
#endif

		// Quest: beklerken yarim kalmis bir diyalog varsa kapat; login + letter tetikleyicileri
		// calisir (gorev mektuplari client'a yeniden gider). Login tetikleyicisi isinlayabilir:
		// bu yuzden EN SONDA cagrilir, sonrasinda ch kullanilmaz.
		const DWORD dwPID = ch->GetPlayerID();
		quest::CQuestManager & rkQuest = quest::CQuestManager::instance();
		quest::PC * pPC = rkQuest.GetPCForce(dwPID);

		if (pPC && pPC->IsRunning())
		{
			rkQuest.CloseState(*pPC->GetRunningQuestState());
			pPC->CancelRunning();
		}

		rkQuest.Login(dwPID);
	}

	// ------------------------------------------------------------------
	// Gecis (ayni baglanti uzerinde)
	// ------------------------------------------------------------------
	void DoCommit(LPDESC d)
	{
		DESC::SCharSwitch & cs = d->CS();
		cs.bCommitQueued = false;

		LPCHARACTER ch = d->GetCharacter();

		if (!ch || d->IsCSLinger() || cs.bHold || d->IsPhase(PHASE_CLOSE) || !IsPlayablePhase(d))
			return;

		if (!cs.dwCommitUntil)
			return;		// oncesinde kabul edilmis bir "go" yok: yok say

		const DWORD dwNow = get_dword_time();
		const bool bInWindow = (int) (cs.dwCommitUntil - dwNow) > 0;

		cs.dwCommitUntil = 0;
		cs.dwLastSwitchTime = dwNow ? dwNow : 1;

		// "go" ile "commit" arasina sunucu kaynakli isinlanma girdi: karakter sectree'den cikti ve client'a
		// HEADER_GC_WARP gitti; client yeni adrese baglaniyor. Yukleme protokolu GONDERME (hold'a girme),
		// isinlanma normal akisiyla tamamlansin.
		if (!ch->GetSectree())
			return;

		LPDESC pkGhost = nullptr;
		const char * c_pszErr = nullptr;

		if (!bInWindow)
			c_pszErr = "Gecis istegi zaman asimina ugradi.";
		else if (IsDisabled())
			c_pszErr = "Karakter gecis sistemi su an kapali.";
		else if ((c_pszErr = CheckCanLinger(ch)) == nullptr)
		{
			pkGhost = GetLinkedGhost(d);

			if (!pkGhost)
				c_pszErr = "Bekleyen karakter artik oyunda degil.";
		}

		if (!pkGhost)
		{
			// client oyun penceresini kapatip yukleme ekraninda bekliyor: ayni karakteri yeniden yukle
			BeginHold(d, false, c_pszErr);
			return;
		}

		LPCHARACTER pkGhostCh = pkGhost->GetCharacter();

		if (!d->CharSwitchGiveTransportTo(pkGhost))
		{
			BeginHold(d, false, "Gecis yapilamadi.");
			return;
		}

		DESC_MANAGER::instance().CharSwitchRebindHandshake(pkGhost->GetHandshake(), pkGhost);

		// d artik bekleyen oturum
		DESC::SCharSwitch & gcs = pkGhost->CS();

		NewToken(d);
		cs.dwArmTime = 0;
		cs.dwExpire = (DWORD) get_global_time() + GetTTL();
		Track(d);
		OnBecomeGhost(ch);

		// pkGhost artik canli oturum
		gcs.adwToken[0] = gcs.adwToken[1] = 0;
		gcs.bLinkFails = 0;
		gcs.dwExpire = 0;
		gcs.dwArmTime = 0;
		gcs.dwCommitUntil = 0;
		gcs.dwLastSwitchTime = cs.dwLastSwitchTime;
		pkGhostCh->SetCharSwitchGhost(false);

		sys_log(0, "CHARSWITCH: %s -> %s (in-place, %s)", ch->GetName(), pkGhostCh->GetName(), pkGhost->GetHostName());

		BeginHold(pkGhost, true, nullptr);
	}

	EVENTINFO(charswitch_commit_info)
	{
		DWORD	dwHandle;

		charswitch_commit_info() : dwHandle(0) {}
	};

	EVENTFUNC(charswitch_commit_event)
	{
		const auto info = dynamic_cast<charswitch_commit_info *>(event->info);

		if (info == nullptr)
		{
			sys_err("charswitch_commit_event> <Factor> Null pointer");
			return 0;
		}

		LPDESC d = DESC_MANAGER::instance().FindByHandle(info->dwHandle);

		if (d)
			DoCommit(d);

		return 0;
	}

	// ------------------------------------------------------------------
	// Komutlar
	// ------------------------------------------------------------------
	void CmdGo(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();
		DESC::SCharSwitch & cs = d->CS();

		if (cs.bHold || cs.bCommitQueued || d->IsCSLinger())
			return;

		if (IsDisabled())
		{
			Fail(ch, "Karakter gecis sistemi su an kapali.");
			return;
		}

		const DWORD dwNow = get_dword_time();

		if (cs.dwLastSwitchTime && dwNow - cs.dwLastSwitchTime < CS_SWITCH_COOLDOWN_MS)
		{
			Fail(ch, "Biraz bekleyip tekrar dene.");
			return;
		}

		const char * c_pszErr = CheckCanLinger(ch);

		if (c_pszErr)
		{
			Fail(ch, c_pszErr);
			return;
		}

		LPDESC pkGhost = GetLinkedGhost(d);

		if (pkGhost)
		{
			// ayni core'da esli bekleyen var: baglanti koparmadan gecis
			cs.dwArmTime = 0;
			cs.dwCommitUntil = dwNow + CS_COMMIT_WINDOW_MS;

			if (!cs.dwCommitUntil)
				cs.dwCommitUntil = 1;

			ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_ok %d", (int) pkGhost->GetCharacter()->GetEmpire());
			return;
		}

		// esli bekleyen yok (ilk gecis ya da diger karakter baska core'da): client diger hesaba normal
		// giris yapacak; bu oturum soketi kopunca kapanmak yerine beklemeye gecer
		Unlink(d);
		NewToken(d);
		cs.dwCommitUntil = 0;
		cs.dwArmTime = dwNow ? dwNow : 1;

		ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_relog %u %u", cs.adwToken[0], cs.adwToken[1]);
	}

	void CmdCommit(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();
		DESC::SCharSwitch & cs = d->CS();

		if (cs.bHold || cs.bCommitQueued || d->IsCSLinger() || !cs.dwCommitUntil)
			return;

		// Soket/tampon takasi paket isleme dongusunun (ProcessInput) icinde yapilamaz: bir pulse sonraya birak
		cs.bCommitQueued = true;

		charswitch_commit_info * info = AllocEventInfo<charswitch_commit_info>();
		info->dwHandle = d->GetHandle();
		event_create(charswitch_commit_event, info, 1);
	}

	void CmdLink(LPCHARACTER ch, DWORD dwToken1, DWORD dwToken2)
	{
		LPDESC d = ch->GetDesc();
		DESC::SCharSwitch & cs = d->CS();

		if (cs.bHold || d->IsCSLinger())
			return;

		// anahtar deneme-yanilma ile bulunamasin: oturum basina sinirli sayida yanlis deneme
		if (IsDisabled() || cs.bLinkFails >= CS_MAX_LINK_FAILS)
		{
			SendState(d);
			return;
		}

		LPDESC pkGhost = FindGhostByToken(dwToken1, dwToken2);

		if (!pkGhost)
		{
			// burada degil: baska core'da, suresi dolmus ya da oyundan cikmis
			++cs.bLinkFails;
			SendState(d);
			return;
		}

		// zaten esli
		if (pkGhost == d || !pkGhost->GetCharacter() || pkGhost->CS().dwPartnerHandle == d->GetHandle())
		{
			SendState(d);
			return;
		}

		if (pkGhost->GetAccountTable().id == d->GetAccountTable().id)
		{
			SendState(d);
			return;
		}

		Unlink(d);
		Unlink(pkGhost);

		cs.dwPartnerHandle = pkGhost->GetHandle();
		cs.dwArmTime = 0;
		pkGhost->CS().dwPartnerHandle = d->GetHandle();
		pkGhost->CS().dwExpire = (DWORD) get_global_time() + GetTTL();

		sys_log(0, "CHARSWITCH: link %s <-> %s (waiting)", ch->GetName(), pkGhost->GetCharacter()->GetName());

		SendState(d);
	}

	void CmdDrop(LPCHARACTER ch)
	{
		LPDESC d = ch->GetDesc();

		if (d->CS().bHold || d->IsCSLinger())
			return;

		LPDESC pkGhost = GetLinkedGhost(d);

		if (pkGhost)
		{
			sys_log(0, "CHARSWITCH: drop %s (by %s)", pkGhost->GetCharacter()->GetName(), ch->GetName());
			pkGhost->SetPhase(PHASE_CLOSE);		// normal cikis; OnDescDestroy client'a durum gonderir
			return;
		}

		SendState(d);
	}
}

// ----------------------------------------------------------------------
// Disariya acik kancalar
// ----------------------------------------------------------------------
namespace charswitch
{
	bool OnSocketDead(LPDESC d)
	{
		if (!d || d->GetType() != DESC_TYPE_ACCEPTOR)
			return false;

		DESC::SCharSwitch & cs = d->CS();

		if (cs.bLinger != DESC::CS_LINGER_NONE)
			return true;	// zaten isaretli: kapatma

		if (!cs.dwArmTime)
			return false;

		if (get_dword_time() - cs.dwArmTime > CS_ARM_WINDOW_MS)
		{
			cs.dwArmTime = 0;
			return false;
		}

		if (d->IsPhase(PHASE_CLOSE) || d->m_pkDisconnectEvent || cs.bHold || !IsPlayablePhase(d))
			return false;

		LPCHARACTER ch = d->GetCharacter();

		if (!ch || IsDisabled() || CheckCanLinger(ch) != nullptr)
			return false;

		// Soket bu dongude kapatilamaz (ayni fd icin bekleyen olaylar olabilir): isaretle,
		// DESC_MANAGER::DestroyClosed bir sonraki dongunun basinda sonuclandirir.
		cs.bLinger = DESC::CS_LINGER_PENDING;
		return true;
	}

	void OnDestroyClosedTick(LPDESC d)
	{
		DESC::SCharSwitch & cs = d->CS();

		if (cs.bLinger != DESC::CS_LINGER_PENDING)
			return;

		LPCHARACTER ch = d->GetCharacter();

		if (!ch || d->IsPhase(PHASE_CLOSE) || d->m_pkDisconnectEvent || !IsPlayablePhase(d))
		{
			// arada kapanmasina karar verilmis: normal yoldan kapansin
			cs.bLinger = DESC::CS_LINGER_NONE;

			if (!d->IsPhase(PHASE_CLOSE))
				d->SetPhase(PHASE_CLOSE);

			return;
		}

		DESC_MANAGER::instance().CharSwitchReleaseTransport(d);	// soket kapanir, bLinger = CS_LINGER_ON

		cs.dwArmTime = 0;
		cs.dwCommitUntil = 0;
		cs.bCommitQueued = false;
		cs.bHold = false;
		cs.bHoldBypass = false;
		cs.dwExpire = (DWORD) get_global_time() + GetTTL();

		Track(d);
		OnBecomeGhost(ch);

		sys_log(0, "CHARSWITCH: %s is now waiting (ttl %d sec)", ch->GetName(), GetTTL());
	}

	void OnDescDestroy(LPDESC d)
	{
		if (!d)
			return;

		DESC::SCharSwitch & cs = d->CS();

		if (d->GetHandle())
			s_setTracked.erase(d->GetHandle());

		const DWORD dwPartner = cs.dwPartnerHandle;
		cs.dwPartnerHandle = 0;

		if (!dwPartner)
			return;

		LPDESC pkPartner = DESC_MANAGER::instance().FindByHandle(dwPartner);

		if (!pkPartner || pkPartner == d)
			return;

		DESC::SCharSwitch & pcs = pkPartner->CS();

		if (pcs.dwPartnerHandle != d->GetHandle())
			return;

		pcs.dwPartnerHandle = 0;

		if (cs.bLinger == DESC::CS_LINGER_ON)
		{
			// bekleyen karakter oyundan cikti: kontrol edilen tarafa haber ver
			if (pkPartner->GetCharacter() && !pkPartner->IsCSLinger() && !pkPartner->IsPhase(PHASE_CLOSE))
				pkPartner->GetCharacter()->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_state 0 - 0 0 0");

			return;
		}

		// canli oturum kapaniyor
		if (pcs.bLinger == DESC::CS_LINGER_ON && !pkPartner->IsPhase(PHASE_CLOSE))
		{
			const LPCHARACTER ch = d->GetCharacter();
			const bool bWarping = ch && !ch->GetSectree();	// WarpSet sectree'den cikarir

			// Isinlanmada bekleyen karakter kalir (client yeni oturumdan anahtarla yeniden esler);
			// oyuncu oyundan ciktiysa bekleyen karakter de cikar.
			if (!bWarping)
			{
				sys_log(0, "CHARSWITCH: owner left, closing waiting handle %u", dwPartner);
				pkPartner->SetPhase(PHASE_CLOSE);
			}
		}
	}

	void OnEnterGame(LPDESC d)
	{
		if (!d)
			return;

		LPCHARACTER ch = d->GetCharacter();
		DESC::SCharSwitch & cs = d->CS();

		if (!ch || !cs.bHold)
			return;

		cs.bHold = false;
		cs.bHoldBypass = false;
		d->SetPong(true);	// hold sirasinda atilan ping client'a gitmedi

		SendClientPhase(d, PHASE_GAME);

		// Sonuc ve durum ILK gider: client, isinlanma gibi paketlerden once oturum bilgisini gunceller
		ch->ChatPacket(CHAT_TYPE_COMMAND, "charswitch_done %d", cs.bResultSwapped ? 1 : 0);
		SendState(d);

		if (cs.c_pszHoldMsg)
		{
			ch->ChatPacket(CHAT_TYPE_INFO, "%s", cs.c_pszHoldMsg);
			cs.c_pszHoldMsg = nullptr;
		}

		sys_log(0, "CHARSWITCH: resync %s (swapped %d)", ch->GetName(), cs.bResultSwapped ? 1 : 0);

		Resync(ch);
	}
}

// Kendi gorunumunu ve gorus alanindaki her seyi (oyuncu, mob, yerdeki item) client'a yeniden gonderir.
// Karakter zaten dunyada oldugu icin digerlerine yeniden duyurulmaz.
void CHARACTER::CharSwitchResyncView()
{
	if (!GetDesc())
		return;

	EncodeInsertPacket(this);

	std::vector<LPENTITY> vecEntities;
	vecEntities.reserve(m_map_view.size());

	for (auto it = m_map_view.begin(); it != m_map_view.end(); ++it)
		vecEntities.push_back(it->first);

	for (size_t i = 0; i < vecEntities.size(); ++i)
	{
		const LPENTITY pkEnt = vecEntities[i];

		if (!pkEnt || pkEnt == this || pkEnt->IsObserverMode())
			continue;

		pkEnt->EncodeInsertPacket(this);
	}
}

ACMD(do_charswitch)
{
	if (!ch || !ch->IsPC() || !ch->GetDesc())
		return;

	char arg1[32], arg2[32], arg3[32];
	const char * c_pszRest = one_argument(argument, arg1, sizeof(arg1));
	two_arguments(c_pszRest, arg2, sizeof(arg2), arg3, sizeof(arg3));

	if (!*arg1)
		return;

	if (!strcmp(arg1, "go"))
		CmdGo(ch);
	else if (!strcmp(arg1, "commit"))
		CmdCommit(ch);
	else if (!strcmp(arg1, "link"))
	{
		DWORD dwToken1 = 0, dwToken2 = 0;
		str_to_number(dwToken1, arg2);
		str_to_number(dwToken2, arg3);
		CmdLink(ch, dwToken1, dwToken2);
	}
	else if (!strcmp(arg1, "drop"))
		CmdDrop(ch);
	else if (!strcmp(arg1, "state"))
	{
		if (!ch->GetDesc()->CS().bHold && !ch->GetDesc()->IsCSLinger())
			SendState(ch->GetDesc());
	}
}

#endif
