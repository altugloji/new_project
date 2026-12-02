#include "stdafx.h"
#include "config.h"
#include "desc_client.h"
#include "desc_manager.h"
#include "char.h"
#include "char_manager.h"
#include "p2p.h"
#ifdef ENABLE_GIFT_SEND_SYSTEM
#include "gift.h"
#endif
#include "guild.h"
#include "guild_manager.h"
#include "party.h"
#include "messenger_manager.h"
#include "empire_text_convert.h"
#include "unique_item.h"
#include "xmas_event.h"
#include "affect.h"
#include "locale_service.h"
#include "item_manager.h"
#include "questmanager.h"
#include "skill.h"
#include "threeway_war.h"
#ifdef ENABLE_IKASHOP_SEARCH
#include "ikashop_search.h"
#endif
#ifdef ENABLE_LUCKY_DRAW
#include "LuckyDraw.h"
#endif
#ifdef ENABLE_WS_TOURNAMENT
#include "ws_tournament.h"
#endif
#ifdef ENABLE_ORB_EVENT
#include "orb_event.h"
#endif
#ifdef __BL_CLIENT_LOCALE_STRING__
	#include "buffer_manager.h"
#endif

////////////////////////////////////////////////////////////////////////////////
// Input Processor
CInputP2P::CInputP2P()
{
	BindPacketInfo(&m_packetInfoGG);
}

void CInputP2P::Login(LPDESC d, const char * c_pData) const
{
	P2P_MANAGER::instance().Login(d, (TPacketGGLogin *) c_pData);
}

void CInputP2P::Logout(LPDESC d, const char * c_pData) const
{
	const auto p = (TPacketGGLogout *) c_pData;
	P2P_MANAGER::instance().Logout(p->szName);
}

int CInputP2P::Relay(LPDESC d, const char * c_pData, size_t uiBytes) const
{
	const auto p = (TPacketGGRelay *) c_pData;

	if (uiBytes < sizeof(TPacketGGRelay) + p->lSize)
		return -1;

	if (p->lSize < 0)
	{
		sys_err("invalid packet length %d", p->lSize);
		d->SetPhase(PHASE_CLOSE);
		return -1;
	}

	sys_log(0, "InputP2P::Relay : %s size %d", p->szName, p->lSize);

	const LPCHARACTER pkChr = CHARACTER_MANAGER::instance().FindPC(p->szName);

	const auto c_pbData = (const BYTE *) (c_pData + sizeof(TPacketGGRelay));

	if (!pkChr)
		return p->lSize;

	if (*c_pbData == HEADER_GC_WHISPER)
	{
		if (pkChr->IsBlockMode(BLOCK_WHISPER))
		{
			return p->lSize;
		}

		char buf[1024];
		memcpy(buf, c_pbData, MIN(p->lSize, sizeof(buf)));

		const auto p2 = (TPacketGCWhisper*) buf;

		const BYTE bToEmpire = (p2->bType >> 4);
		p2->bType = p2->bType & 0x0F;
		if(p2->bType == 0x0F) {
			p2->bType = WHISPER_TYPE_SYSTEM;
		} else {
			if (!pkChr->IsEquipUniqueGroup(UNIQUE_GROUP_RING_OF_LANGUAGE))
				if (bToEmpire >= 1 && bToEmpire <= 3 && pkChr->GetEmpire() != bToEmpire)
				{
					ConvertEmpireText(bToEmpire,
							buf + sizeof(TPacketGCWhisper),
							p2->wSize - sizeof(TPacketGCWhisper),
							10+2*pkChr->GetSkillPower(SKILL_LANGUAGE1 + bToEmpire - 1));
				}
		}

		pkChr->GetDesc()->Packet(buf, p->lSize);
	}
	else
		pkChr->GetDesc()->Packet(c_pbData, p->lSize);

	return (p->lSize);
}

#ifdef ENABLE_FULL_NOTICE
int CInputP2P::Notice(LPDESC d, const char * c_pData, size_t uiBytes, bool bBigFont) const
#else
int CInputP2P::Notice(LPDESC d, const char * c_pData, size_t uiBytes)
#endif
{
	const auto p = (TPacketGGNotice *) c_pData;

	if (uiBytes < sizeof(TPacketGGNotice) + p->lSize)
		return -1;

	if (p->lSize < 0)
	{
		sys_err("invalid packet length %d", p->lSize);
		d->SetPhase(PHASE_CLOSE);
		return -1;
	}

	char szBuf[256+1];
	strlcpy(szBuf, c_pData + sizeof(TPacketGGNotice), MIN(p->lSize + 1, sizeof(szBuf)));
#ifdef ENABLE_FULL_NOTICE
	SendNotice(szBuf, bBigFont);
#else
	SendNotice(szBuf);
#endif
	return (p->lSize);
}

int CInputP2P::MonarchNotice(LPDESC d, const char * c_pData, size_t uiBytes) const
{
	const auto p = (TPacketGGMonarchNotice *) c_pData;

	if (uiBytes < p->lSize + sizeof(TPacketGGMonarchNotice))
		return -1;

	if (p->lSize < 0)
	{
		sys_err("invalid packet length %d", p->lSize);
		d->SetPhase(PHASE_CLOSE);
		return -1;
	}

	char szBuf[256+1];
	strlcpy(szBuf, c_pData + sizeof(TPacketGGMonarchNotice), MIN(p->lSize + 1, sizeof(szBuf)));
	SendMonarchNotice(p->bEmpire, szBuf);
	return (p->lSize);
}

int CInputP2P::MonarchTransfer(LPDESC d, const char* c_pData) const
{
	const auto p = (TPacketMonarchGGTransfer*) c_pData;
	const LPCHARACTER pTargetChar = CHARACTER_MANAGER::instance().FindByPID(p->dwTargetPID);

	if (pTargetChar != nullptr)
	{
		const unsigned int qIndex = quest::CQuestManager::instance().GetQuestIndexByName("monarch_transfer");

		if (qIndex != 0)
		{
			pTargetChar->SetQuestFlag("monarch_transfer.x", p->x);
			pTargetChar->SetQuestFlag("monarch_transfer.y", p->y);
			quest::CQuestManager::instance().Letter(pTargetChar->GetPlayerID(), qIndex, 0);
		}
	}

	return 0;
}

int CInputP2P::Guild(LPDESC d, const char* c_pData, size_t uiBytes) const
{
	const auto p = (TPacketGGGuild *) c_pData;
	uiBytes -= sizeof(TPacketGGGuild);
	c_pData += sizeof(TPacketGGGuild);

	CGuild * g = CGuildManager::instance().FindGuild(p->dwGuild);

	switch (p->bSubHeader)
	{
		case GUILD_SUBHEADER_GG_CHAT:
			{
				if (uiBytes < sizeof(TPacketGGGuildChat))
					return -1;

				const auto p = (TPacketGGGuildChat *) c_pData;

				if (g)
					g->P2PChat(p->szText);

				return sizeof(TPacketGGGuildChat);
			}

		case GUILD_SUBHEADER_GG_SET_MEMBER_COUNT_BONUS:
			{
				if (uiBytes < sizeof(int))
					return -1;

				const int iBonus = *((int *) c_pData);
				CGuild* pGuild = CGuildManager::instance().FindGuild(p->dwGuild);
				if (pGuild)
				{
					pGuild->SetMemberCountBonus(iBonus);
				}
				return sizeof(int);
			}
		default:
			sys_err ("UNKNOWN GUILD SUB PACKET");
			break;
	}
	return 0;
}

struct FuncShout
{
	const char * m_str;
	BYTE m_bEmpire;

#if defined(__BL_CLIENT_LOCALE_STRING__)
	bool m_bCanFormat;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	const char* m_szCountry;
	FuncShout(const char* str, BYTE bEmpire, bool bCanFormat, const char* szCountry) : m_str(str), m_bEmpire(bEmpire), m_bCanFormat(bCanFormat), m_szCountry(szCountry)
#else
	FuncShout(const char* str, BYTE bEmpire, bool bCanFormat) : m_str(str), m_bEmpire(bEmpire), m_bCanFormat(bCanFormat)
#endif
#else
	FuncShout(const char* str, BYTE bEmpire) : m_str(str), m_bEmpire(bEmpire)
#endif
	{
	}

	void operator () (LPDESC d) const
	{
#ifdef ENABLE_NEWSTUFF
		if (!d->GetCharacter() || (!g_bGlobalShoutEnable && d->GetCharacter()->GetGMLevel() == GM_PLAYER && d->GetEmpire() != m_bEmpire))
			return;
#else
		if (!d->GetCharacter() || (d->GetCharacter()->GetGMLevel() == GM_PLAYER && d->GetEmpire() != m_bEmpire))
			return;
#endif
#if defined(__BL_CLIENT_LOCALE_STRING__)
		struct packet_chat pack_chat;
		pack_chat.header = HEADER_GC_CHAT;
		pack_chat.size = sizeof(struct packet_chat) + strlen(m_str);
		pack_chat.type = CHAT_TYPE_SHOUT;
		pack_chat.id = 0;
		pack_chat.bEmpire = m_bEmpire;
		pack_chat.bCanFormat = m_bCanFormat;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
		strlcpy(pack_chat.szCountry, m_szCountry, sizeof(pack_chat.szCountry));
#endif
		TEMP_BUFFER buf;
		buf.write(&pack_chat, sizeof(struct packet_chat));
		buf.write(m_str, strlen(m_str));

		d->Packet(buf.read_peek(), buf.size());

		if (test_server)
			sys_log(0, "SEND_COMMAND %s %s", d->GetCharacter()->GetName(), m_str);
#else
		d->GetCharacter()->ChatPacket(CHAT_TYPE_SHOUT, "%s", m_str);
#endif
	}
};

#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
void SendShout(const char* szText, BYTE bEmpire, bool bCanFormat, const char* szCountry)
#else
#if defined(__BL_CLIENT_LOCALE_STRING__)
void SendShout(const char* szText, BYTE bEmpire, bool bCanFormat)
#else
void SendShout(const char* szText, BYTE bEmpire)
#endif
#endif
{
	const DESC_MANAGER::DESC_SET & c_ref_set = DESC_MANAGER::instance().GetClientSet();
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	std::for_each(c_ref_set.begin(), c_ref_set.end(), FuncShout(szText, bEmpire, bCanFormat, szCountry));
#else
#if defined(__BL_CLIENT_LOCALE_STRING__)
	std::for_each(c_ref_set.begin(), c_ref_set.end(), FuncShout(szText, bEmpire, bCanFormat));
#else
	std::for_each(c_ref_set.begin(), c_ref_set.end(), FuncShout(szText, bEmpire));
#endif
#endif
}

void CInputP2P::Shout(const char * c_pData) const
{
	const auto p = (TPacketGGShout *) c_pData;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	SendShout(p->szText, p->bEmpire, p->bCanFormat, p->szCountry);
#else
#if defined(__BL_CLIENT_LOCALE_STRING__)
	SendShout(p->szText, p->bEmpire, p->bCanFormat);
#else
	SendShout(p->szText, p->bEmpire);
#endif
#endif
}

void CInputP2P::Disconnect(const char * c_pData) const
{
	const auto p = (TPacketGGDisconnect *) c_pData;

	const LPDESC d = DESC_MANAGER::instance().FindByLoginName(p->szLogin);

	if (!d)
		return;

	if (!d->GetCharacter())
	{
		d->SetPhase(PHASE_CLOSE);
	}
	else
		d->DisconnectOfSameLogin();
}

void CInputP2P::Setup(LPDESC d, const char * c_pData) const
{
	const auto p = (TPacketGGSetup *) c_pData;
	sys_log(0, "P2P: Setup %s:%d", d->GetHostName(), p->wPort);
	d->SetP2P(d->GetHostName(), p->wPort, p->bChannel);
}

void CInputP2P::MessengerAdd(const char * c_pData) const
{
	const auto p = (TPacketGGMessenger *) c_pData;
	sys_log(0, "P2P: Messenger Add %s %s", p->szAccount, p->szCompanion);
	MessengerManager::instance().__AddToList(p->szAccount, p->szCompanion);
}

void CInputP2P::MessengerRemove(const char * c_pData) const
{
	const auto p = (TPacketGGMessenger *) c_pData;
	sys_log(0, "P2P: Messenger Remove %s %s", p->szAccount, p->szCompanion);
	MessengerManager::instance().__RemoveFromList(p->szAccount, p->szCompanion);
}

#ifdef ENABLE_MESSENGER_BLOCK
void CInputP2P::MessengerBlockAdd(const char * c_pData) const
{
	const auto p = (TPacketGGMessenger *) c_pData;
	sys_log(0, "P2P: Messenger Block Add %s %s", p->szAccount, p->szCompanion);
	MessengerManager::instance().__AddToBlockList(p->szAccount, p->szCompanion);
}

void CInputP2P::MessengerBlockRemove(const char * c_pData) const
{
	const auto p = (TPacketGGMessenger *) c_pData;
	sys_log(0, "P2P: Messenger Block Remove %s %s", p->szAccount, p->szCompanion);
	MessengerManager::instance().__RemoveFromBlockList(p->szAccount, p->szCompanion);
}
#endif

void CInputP2P::FindPosition(LPDESC d, const char* c_pData) const
{
	const auto p = (TPacketGGFindPosition*) c_pData;
	LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(p->dwTargetPID);
#ifdef ENABLE_CMD_WARP_IN_DUNGEON
	if (ch)
#else
	if (ch && ch->GetMapIndex() < 10000)
#endif
	{
		TPacketGGWarpCharacter pw;
		pw.header = HEADER_GG_WARP_CHARACTER;
		pw.pid = p->dwFromPID;
		pw.x = ch->GetX();
		pw.y = ch->GetY();
#ifdef ENABLE_CMD_WARP_IN_DUNGEON
		pw.mapIndex = (ch->GetMapIndex() < 10000) ? 0 : ch->GetMapIndex();
#endif
#ifdef WARP_CH_UPDATE
		pw.byChannel = g_bChannel;
#endif
		d->Packet(&pw, sizeof(pw));
	}
}

void CInputP2P::WarpCharacter(const char* c_pData) const
{
	auto p = (TPacketGGWarpCharacter*) c_pData;
	LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(p->pid);
#ifdef ENABLE_CMD_WARP_IN_DUNGEON
	if (ch)
		ch->WarpSet(p->x, p->y, p->mapIndex
#ifdef WARP_CH_UPDATE
						, p->byChannel
#endif
					);
#else
	if (ch)
		ch->WarpSet(p->x, p->y);
#endif
}

void CInputP2P::GuildWarZoneMapIndex(const char* c_pData) const
{
	const auto p = (TPacketGGGuildWarMapIndex*) c_pData;
	CGuildManager & gm = CGuildManager::instance();

	sys_log(0, "P2P: GuildWarZoneMapIndex g1(%u) vs g2(%u), mapIndex(%d)", p->dwGuildID1, p->dwGuildID2, p->lMapIndex);

	CGuild * g1 = gm.FindGuild(p->dwGuildID1);
	CGuild * g2 = gm.FindGuild(p->dwGuildID2);

	if (g1 && g2)
	{
		g1->SetGuildWarMapIndex(p->dwGuildID2, p->lMapIndex);
		g2->SetGuildWarMapIndex(p->dwGuildID1, p->lMapIndex);
	}
}

void CInputP2P::Transfer(const char * c_pData) const
{
	const auto p = (TPacketGGTransfer *) c_pData;

	const LPCHARACTER ch = CHARACTER_MANAGER::instance().FindPC(p->szName);

	if (ch)
		ch->WarpSet(p->lX, p->lY);
}

void CInputP2P::XmasWarpSanta(const char * c_pData) const
{
	const auto p =(TPacketGGXmasWarpSanta *) c_pData;

	if (p->bChannel == g_bChannel && map_allow_find(p->lMapIndex))
	{
		const int	iNextSpawnDelay = 50 * 60;

		xmas::SpawnSanta(p->lMapIndex, iNextSpawnDelay);

		TPacketGGXmasWarpSantaReply pack_reply;
		pack_reply.bHeader = HEADER_GG_XMAS_WARP_SANTA_REPLY;
		pack_reply.bChannel = g_bChannel;
		P2P_MANAGER::instance().Send(&pack_reply, sizeof(pack_reply));
	}
}

void CInputP2P::XmasWarpSantaReply(const char* c_pData) const
{
	const auto p = (TPacketGGXmasWarpSantaReply*) c_pData;

	if (p->bChannel == g_bChannel)
	{
		CharacterVectorInteractor i;

		if (CHARACTER_MANAGER::instance().GetCharactersByRaceNum(xmas::MOB_SANTA_VNUM, i))
		{
			auto it = i.begin();

			while (it != i.end()) {
				M2_DESTROY_CHARACTER(*it++);
			}
		}
	}
}

void CInputP2P::LoginPing(LPDESC d, const char * c_pData) const
{
	const auto p = (TPacketGGLoginPing *) c_pData;

	if (!g_pkAuthMasterDesc) // If I am master, I have to broadcast
		P2P_MANAGER::instance().Send(p, sizeof(TPacketGGLoginPing), d);
}

// BLOCK_CHAT
void CInputP2P::BlockChat(const char * c_pData) const
{
	const auto p = (TPacketGGBlockChat *) c_pData;

	const LPCHARACTER ch = CHARACTER_MANAGER::instance().FindPC(p->szName);

	if (ch)
	{
		sys_log(0, "BLOCK CHAT apply name %s dur %d", p->szName, p->lBlockDuration);
		ch->AddAffect(AFFECT_BLOCK_CHAT, POINT_NONE, 0, AFF_NONE, p->lBlockDuration, 0, true);
	}
	else
	{
		sys_log(0, "BLOCK CHAT fail name %s dur %d", p->szName, p->lBlockDuration);
	}
}
// END_OF_BLOCK_CHAT
//

void CInputP2P::IamAwake(LPDESC d, const char * c_pData) const
{
	std::string hostNames;
	P2P_MANAGER::instance().GetP2PHostNames(hostNames);
	sys_log(0, "P2P Awakeness check from %s. My P2P connection number is %d. and details...\n%s", d->GetHostName(), P2P_MANAGER::instance().GetDescCount(), hostNames.c_str());
}

#ifdef DC_P2P_UPDATE
void CInputP2P::GGDCP2PUpdate(const char * c_pData)
{
	const TPacketGGDCP2PUpdate* p = reinterpret_cast<const TPacketGGDCP2PUpdate*>(c_pData);

	LPDESC d = DESC_MANAGER::instance().FindByCharacterName(p->szName);
	if (!d)
		return;

	sys_log(0, "P2P: DC_P2P_UPDATE %s", p->szName);

	DESC_MANAGER::instance().DestroyLoginKey(d);
	DESC_MANAGER::instance().DestroyDesc(d);
}
#endif

#ifdef METIN35_ADMIN_PANEL
void CInputP2P::GGAdminPanel()
{
	ReadAdminPanelData();
}
#endif

#ifdef ENABLE_GM_ONLY_LOGIN
void CInputP2P::GGGMOnlyLogin()
{
	LoadGMOnlyLogin();
}
#endif

int CInputP2P::Analyze(LPDESC d, BYTE bHeader, const char * c_pData)
{
	if (test_server)
		sys_log(0, "CInputP2P::Analyze[Header %d]", bHeader);

	int iExtraLen = 0;

	switch (bHeader)
	{
		case HEADER_GG_SETUP:
			Setup(d, c_pData);
			break;

		case HEADER_GG_LOGIN:
			Login(d, c_pData);
			break;

		case HEADER_GG_LOGOUT:
			Logout(d, c_pData);
			break;

		case HEADER_GG_RELAY:
			if ((iExtraLen = Relay(d, c_pData, m_iBufferLeft)) < 0)
				return -1;
			break;
#ifdef ENABLE_FULL_NOTICE
		case HEADER_GG_BIG_NOTICE:
			if ((iExtraLen = Notice(d, c_pData, m_iBufferLeft, true)) < 0)
				return -1;
			break;
#endif
		case HEADER_GG_NOTICE:
			if ((iExtraLen = Notice(d, c_pData, m_iBufferLeft)) < 0)
				return -1;
			break;

		case HEADER_GG_SHUTDOWN:
			sys_err("Accept shutdown p2p command from %s.", d->GetHostName());
			Shutdown(10);
			break;

		case HEADER_GG_GUILD:
			if ((iExtraLen = Guild(d, c_pData, m_iBufferLeft)) < 0)
				return -1;
			break;

		case HEADER_GG_SHOUT:
			Shout(c_pData);
			break;

		case HEADER_GG_DISCONNECT:
			Disconnect(c_pData);
			break;

		case HEADER_GG_MESSENGER_ADD:
			MessengerAdd(c_pData);
			break;

		case HEADER_GG_MESSENGER_REMOVE:
			MessengerRemove(c_pData);
			break;

		case HEADER_GG_FIND_POSITION:
			FindPosition(d, c_pData);
			break;

		case HEADER_GG_WARP_CHARACTER:
			WarpCharacter(c_pData);
			break;

		case HEADER_GG_GUILD_WAR_ZONE_MAP_INDEX:
			GuildWarZoneMapIndex(c_pData);
			break;

		case HEADER_GG_TRANSFER:
			Transfer(c_pData);
			break;

		case HEADER_GG_XMAS_WARP_SANTA:
			XmasWarpSanta(c_pData);
			break;

		case HEADER_GG_XMAS_WARP_SANTA_REPLY:
			XmasWarpSantaReply(c_pData);
			break;

		case HEADER_GG_RELOAD_CRC_LIST:
			LoadValidCRCList();
			break;

		case HEADER_GG_CHECK_CLIENT_VERSION:
			CheckClientVersion();
			break;

		case HEADER_GG_LOGIN_PING:
			LoginPing(d, c_pData);
			break;

		case HEADER_GG_BLOCK_CHAT:
			BlockChat(c_pData);
			break;

		case HEADER_GG_MONARCH_NOTICE:
			if ((iExtraLen = MonarchNotice(d, c_pData, m_iBufferLeft)) < 0)
				return -1;
			break;

		case HEADER_GG_MONARCH_TRANSFER :
			MonarchTransfer(d, c_pData);
			break;

		case HEADER_GG_CHECK_AWAKENESS:
			IamAwake(d, c_pData);
			break;

#ifdef DC_P2P_UPDATE
		case HEADER_GG_DC_P2P_UPDATE:
			GGDCP2PUpdate(c_pData);
			break;
#endif

#ifdef METIN35_ADMIN_PANEL
		case HEADER_GG_ADMIN_PANEL:
			GGAdminPanel();
			break;
#endif

#ifdef ENABLE_GM_ONLY_LOGIN
		case HEADER_GG_GM_ONLY_LOGIN:
			GGGMOnlyLogin();
			break;
#endif

#ifdef ENABLE_BOT_CONTROL_SOFT_MODE
		case HEADER_GG_BOT_CONTROL_ENFORCE:
		{
			const TPacketGGBotControlEnforce* pEnforce = (const TPacketGGBotControlEnforce*)c_pData;
			g_bBotControlEnforce = (pEnforce->byEnforce != 0);
			sys_log(0, "BOTCONTROL: P2P sert mod guncellendi: %d", g_bBotControlEnforce ? 1 : 0);
		}
		break;
#endif

#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
		case HEADER_GG_CLIENTLESS_TRAP:
		{
			const TPacketGGClientlessTrap* pTrap = (const TPacketGGClientlessTrap*)c_pData;
			g_bClientlessTrap = (pTrap->byEnable != 0);
			sys_log(0, "CLIENTLESS_TRAP: P2P sistem guncellendi: %d", g_bClientlessTrap ? 1 : 0);
		}
		break;
#endif

#ifdef ENABLE_PHANTOM_METIN_TRAP
		case HEADER_GG_PHANTOM_TRAP:
		{
			const TPacketGGPhantomTrap* pPhantom = (const TPacketGGPhantomTrap*)c_pData;
			g_bPhantomTrap = (pPhantom->byEnable != 0);
			g_bPhantomTrapEnforce = (pPhantom->byEnforce != 0);	// clientless-trap'in aksine iki bayrak da uygulanir
			sys_log(0, "PHANTOM_TRAP: P2P guncellendi enable=%d enforce=%d", g_bPhantomTrap ? 1 : 0, g_bPhantomTrapEnforce ? 1 : 0);
		}
		break;
#endif

#ifdef ENABLE_RELOAD_ETC_DROP_ITEM
		case HEADER_GG_RELOAD_ETC_DROP:
			ITEM_MANAGER::instance().ReloadEtcDropItemFile();
			break;
#endif

#ifdef ENABLE_RELOAD_MOB_DROP_ITEM
		case HEADER_GG_RELOAD_MOB_DROP:
			// sonuc loglanir: uzak core'da hata GM'e gorunmez, tek iz bu makinenin syserr/syslog'u
			if (ITEM_MANAGER::instance().ReloadMobDropItemFile())
				sys_log(0, "P2P: mob_drop_item + drop_item_group reloaded");
			else
				sys_err("P2P: mob_drop_item reload FAILED on this core, keeping previous drop tables");
			break;
#endif

#ifdef ENABLE_RELOAD_SPAM_DB
		case HEADER_GG_RELOAD_SPAM_DB:
			{
				// sorgu asenkron: sonuc AccountDB thread'inden doner; sorgu hatasinda eski liste
				// korunur (bkz. AccountDB::AnalyzeReturnQuery, QID_SPAM_DB)
				extern void LoadSpamDB();
				LoadSpamDB();
				sys_log(0, "P2P: spam_db reload requested");
			}
			break;
#endif

#ifdef ENABLE_GIFT_SEND_SYSTEM
		case HEADER_GG_GIFT_NOTIFY:
			GiftNotify(c_pData);
			break;
#endif

#ifdef ENABLE_IKASHOP_SEARCH
		case HEADER_GG_IKASHOP_SOLD:
		{
			// Uzak satis bildirimi: canli tezgah bu core'daysa kirmizi ghost + oto-kapanis;
			// sahip bu core'da online ise gift yenileme. Dupe korumasi SQL claim'dedir.
			const TPacketGGIkaShopSold * pSold = (const TPacketGGIkaShopSold *) c_pData;
			CIkaShopSearchManager::Instance().OnShopItemSold(pSold->dwOwnerPID, pSold->dwItemDBID);
		}
		break;
#endif

#ifdef ENABLE_LUCKY_DRAW
		case HEADER_GG_LUCKY_DRAW:
			LuckyDraw(d, c_pData);
			break;
#endif

#ifdef ENABLE_MESSENGER_BLOCK
		case HEADER_GG_MESSENGER_BLOCK_ADD:
			MessengerBlockAdd(c_pData);
			break;

		case HEADER_GG_MESSENGER_BLOCK_REMOVE:
			MessengerBlockRemove(c_pData);
			break;
#endif

#ifdef ENABLE_WS_TOURNAMENT
		case HEADER_GG_WS_TOURNAMENT:
			CWSTournamentManager::instance().OnP2P(reinterpret_cast<const TPacketGGWSTournament*>(c_pData));
			break;

		case HEADER_GG_WS_BRACKET:
			// host kendi snapshot'ini yerelde uygular; ikinci bir (yanlis-config) host'un yayini cache'i ezmesin
			if (!CWSTournamentManager::instance().IsHostCore())
				CWSTournamentManager::instance().ApplySnapshot(reinterpret_cast<const TPacketGGWSBracket*>(c_pData));
			break;
#endif

#ifdef ENABLE_ORB_EVENT
		case HEADER_GG_ORB_EVENT:
			// Kure Avi: master core siralama snapshot'i (sub 1) / odul sonucu (sub 2); master kendi snapshot'ini OnP2P icinde yok sayar
			COrbEventManager::instance().OnP2P(reinterpret_cast<const TPacketGGOrbEvent*>(c_pData));
			break;
#endif

	}

	return (iExtraLen);
}

#ifdef ENABLE_GIFT_SEND_SYSTEM
void CInputP2P::GiftNotify(const char* c_pData) const
{
	// Baska core'da online olan aliciya canli hediye bildirimi teslimati.
	CGiftManager::instance().OnP2PGiftNotify(c_pData);
}
#endif

#ifdef ENABLE_LUCKY_DRAW
void CInputP2P::LuckyDraw(LPDESC d, const char* c_pData)
{
	const TPacketGGLuckyDraw* p = (const TPacketGGLuckyDraw*)c_pData;
	if (p->bArg == 1)		// baslat (sure = bArg_2)
		CLuckyDraw::Instance().StartLuckyDraw(p->bArg_2);
	if (p->bArg == 2)		// katilimci sayisini yenile
		CLuckyDraw::Instance().RequestLuckyDrawJoiners();
	if (p->bArg == 3)		// config yenile
		CLuckyDraw::Instance().RequestLuckyDraw();
	if (p->bArg == 4)		// kazanan bilgisi yenile
		CLuckyDraw::Instance().RequestWinnerInfo();
	if (p->bArg == 5) {		// kazananlar belirlendi: kazanan + config yenile
		CLuckyDraw::Instance().RequestWinnerInfo();
		CLuckyDraw::Instance().RequestLuckyDraw();
#ifdef GIFT_SYSTEM
		// bArg_2 = 1: cekilis az once bitti, oduller hediye kutusuna yazildi -> bu core'daki kazananlari bilgilendir
		if (p->bArg_2 == 1)
			CLuckyDraw::Instance().NotifyWinners();
#endif
	}
}
#endif
//archive's 6b9a24beef838d9382c750a6b44ccdb4
