#ifndef __INC_PACKET_H__
#define __INC_PACKET_H__
#include "stdafx.h"
#include <cstddef>

#ifdef GUILD_LARGE_ICON
	#include "MarkImage.h"
#endif

enum
{
	HEADER_CG_HANDSHAKE				= 0xff,
#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
	HEADER_CG_HANDSHAKE_REAL		= 0xa0,	// clientless tuzak: gercek client bu yeni CG header'i gonderir
#endif
	HEADER_CG_PONG					= 0xfe,
	HEADER_CG_TIME_SYNC				= 0xfc,

	HEADER_CG_LOGIN					= 1,
	HEADER_CG_ATTACK				= 2,
	HEADER_CG_CHAT					= 3,
	HEADER_CG_CHARACTER_CREATE		= 4,
	HEADER_CG_CHARACTER_DELETE		= 5,
	HEADER_CG_CHARACTER_SELECT		= 6,
	HEADER_CG_MOVE					= 7,
	HEADER_CG_SYNC_POSITION			= 8,
	HEADER_CG_ENTERGAME				= 10,

	HEADER_CG_ITEM_USE				= 11,
	HEADER_CG_ITEM_DROP				= 12,
	HEADER_CG_ITEM_MOVE				= 13,
	HEADER_CG_ITEM_PICKUP_AUTH		= 14,	// authenticated 13-byte format
	HEADER_CG_ITEM_PICKUP			= 15,	// legacy 5-byte emergency format

	HEADER_CG_QUICKSLOT_ADD			= 16,
	HEADER_CG_QUICKSLOT_DEL			= 17,
	HEADER_CG_QUICKSLOT_SWAP		= 18,
	HEADER_CG_WHISPER				= 19,
	HEADER_CG_ITEM_DROP2			= 20,
#ifdef WJ_NEW_DROP_DIALOG
	HEADER_CG_ITEM_DELETE			= 21,
	HEADER_CG_ITEM_SELL				= 22,
#endif
	HEADER_CG_ON_CLICK				= 26,
	HEADER_CG_EXCHANGE				= 27,
	HEADER_CG_CHARACTER_POSITION	= 28,
	HEADER_CG_SCRIPT_ANSWER			= 29,
	HEADER_CG_QUEST_INPUT_STRING	= 30,
	HEADER_CG_QUEST_CONFIRM			= 31,

	HEADER_CG_SHOP					= 50,
	HEADER_CG_FLY_TARGETING			= 51,
	HEADER_CG_USE_SKILL				= 52,
	HEADER_CG_ADD_FLY_TARGETING		= 53,
	HEADER_CG_SHOOT					= 54,
	HEADER_CG_MYSHOP				= 55,
#ifdef OFFLINE_SHOP
	HEADER_CG_OFFLINE_SHOP_EDIT		= 56,
	HEADER_CG_SHOP_SEARCH			= 57,	// Pazar Arama: kategori bazli sahis-dukkan arama istegi
#endif

	HEADER_CG_ITEM_USE_TO_ITEM		= 60,
	HEADER_CG_TARGET			 	= 61,

	HEADER_CG_TEXT					= 64,
	HEADER_CG_WARP					= 65,
	HEADER_CG_SCRIPT_BUTTON			= 66,
	HEADER_CG_MESSENGER				= 67,

	HEADER_CG_MALL_CHECKOUT			= 69,
	HEADER_CG_SAFEBOX_CHECKIN		= 70,
	HEADER_CG_SAFEBOX_CHECKOUT		= 71,

	HEADER_CG_PARTY_INVITE			= 72,
	HEADER_CG_PARTY_INVITE_ANSWER	= 73,
	HEADER_CG_PARTY_REMOVE			= 74,
	HEADER_CG_PARTY_SET_STATE		= 75,
	HEADER_CG_PARTY_USE_SKILL		= 76,
	HEADER_CG_SAFEBOX_ITEM_MOVE		= 77,
	HEADER_CG_PARTY_PARAMETER		= 78,

	HEADER_CG_GUILD					= 80,
	HEADER_CG_ANSWER_MAKE_GUILD		= 81,

	HEADER_CG_FISHING				= 82,

	HEADER_CG_ITEM_GIVE				= 83,

#ifdef ENABLE_IKASHOP_SEARCH
	HEADER_CG_NEW_OFFLINESHOP		= 84,	// IKASHOP arama: FILTER / BUY / VIEW_SHOP istegi (sabit 80 bayt)
#endif

	HEADER_CG_EMPIRE				= 90,

	HEADER_CG_REFINE				= 96,

	HEADER_CG_MARK_LOGIN			= 100,
	HEADER_CG_MARK_CRCLIST			= 101,
	HEADER_CG_MARK_UPLOAD			= 102,
	HEADER_CG_MARK_IDXLIST			= 104,

	HEADER_CG_HACK					= 105,
	HEADER_CG_CHANGE_NAME			= 106,
	HEADER_CG_LOGIN2				= 109,
	HEADER_CG_DUNGEON				= 110,
	HEADER_CG_LOGIN3				= 111,

	HEADER_CG_GUILD_SYMBOL_UPLOAD	= 112,
	HEADER_CG_SYMBOL_CRC			= 113,

	// SCRIPT_SELECT_ITEM
	HEADER_CG_SCRIPT_SELECT_ITEM	= 114,

#ifdef ENABLE_KADIM_EFSUN_SYSTEM
	HEADER_CG_ITEM_USE_NEW_ATTRIBUTE	= 189,
#endif
	// END_OF_SCRIPT_SELECT_ITEM

#ifdef __SEND_TARGET_INFO__
	HEADER_CG_TARGET_INFO_LOAD		= 116,
#endif


#ifdef KYGN_CHEST_INFO
	HEADER_CG_GET_CHEST_INFO		= 119,
#endif

	HEADER_CG_DRAGON_SOUL_REFINE	= 205,
	HEADER_CG_STATE_CHECKER			= 206,
#ifdef ENABLE_CUBE_RENEWAL
	HEADER_CG_CUBE_RENEWAL				= 224,
#endif
#ifdef ENABLE_BOT_CONTROL
	HEADER_CG_BOT_CONTROL				= 225,
#endif
#ifdef ENABLE_CHARACTER_CHEST
	HEADER_CG_CHARACTER_CHEST			= 231,
#endif
#ifdef ENABLE_BULK_POTION_PANEL
	HEADER_CG_BULK_POTION				= 232,
#endif
#ifdef ENABLE_GM_PLAYER_PANEL
	HEADER_CG_GM_PLAYER_PANEL			= 233,
#endif
#ifdef ENABLE_SAFE_TRADE_SYSTEM
	HEADER_CG_SAFETRADE				= 234,
#endif
#ifdef ENABLE_WS_TOURNAMENT
	HEADER_CG_WS_TOURNAMENT				= 235,
#endif
#ifdef ENABLE_GM_ATLAS_PLAYERS
	HEADER_CG_GM_ATLAS_PLAYERS			= 236,
#endif
#ifdef ENABLE_GIFT_SEND_SYSTEM
	HEADER_CG_GIFT_LIST					= 226,
	HEADER_CG_GIFT_FIND					= 227,
	HEADER_CG_GIFT_SEND					= 228,
	HEADER_CG_GIFT_RANK					= 229,
#endif

	HEADER_CG_CLIENT_VERSION2		= 0xf1,

	/********************************************************/
	HEADER_GC_TIME_SYNC							= 0xfc,
	HEADER_GC_PHASE								= 0xfd,
	HEADER_GC_HANDSHAKE							= 0xff,

	HEADER_GC_CHARACTER_ADD						= 1,
	HEADER_GC_CHARACTER_DEL						= 2,
	HEADER_GC_MOVE								= 3,
	HEADER_GC_CHAT								= 4,
	HEADER_GC_SYNC_POSITION						= 5,

	HEADER_GC_LOGIN_SUCCESS						= 6,
	HEADER_GC_LOGIN_SUCCESS_NEWSLOT				= 32,
	HEADER_GC_LOGIN_FAILURE						= 7,

	HEADER_GC_CHARACTER_CREATE_SUCCESS			= 8,
	HEADER_GC_CHARACTER_CREATE_FAILURE			= 9,
	HEADER_GC_CHARACTER_DELETE_SUCCESS			= 10,
	HEADER_GC_CHARACTER_DELETE_WRONG_SOCIAL_ID	= 11,

	HEADER_GC_ATTACK							= 12,
	HEADER_GC_STUN								= 13,
	HEADER_GC_DEAD								= 14,

	HEADER_GC_MAIN_CHARACTER_OLD				= 15,
	HEADER_GC_CHARACTER_POINTS					= 16,
	HEADER_GC_CHARACTER_POINT_CHANGE			= 17,
	HEADER_GC_CHANGE_SPEED						= 18,
	HEADER_GC_CHARACTER_UPDATE					= 19,

	HEADER_GC_ITEM_DEL							= 20,
	HEADER_GC_ITEM_SET							= 21,
	HEADER_GC_ITEM_USE							= 22,
	HEADER_GC_ITEM_DROP							= 23,
	HEADER_GC_ITEM_UPDATE						= 25,

	HEADER_GC_ITEM_GROUND_ADD					= 26,
	HEADER_GC_ITEM_GROUND_DEL					= 27,

	HEADER_GC_QUICKSLOT_ADD						= 28,
	HEADER_GC_QUICKSLOT_DEL						= 29,
	HEADER_GC_QUICKSLOT_SWAP					= 30,

	HEADER_GC_ITEM_OWNERSHIP					= 31,

	HEADER_GC_WHISPER							= 34,

	HEADER_GC_MOTION							= 36,
	HEADER_GC_PARTS								= 37,

	HEADER_GC_SHOP								= 38,
	HEADER_GC_SHOP_SIGN							= 39,

	HEADER_GC_DUEL_START						= 40,
	HEADER_GC_PVP                               = 41,
	HEADER_GC_EXCHANGE							= 42,
	HEADER_GC_CHARACTER_POSITION				= 43,

	HEADER_GC_PING								= 44,
	HEADER_GC_SCRIPT							= 45,
	HEADER_GC_QUEST_CONFIRM						= 46,

#ifdef OFFLINE_SHOP
	HEADER_GC_SHOP_SEARCH						= 47,	// Pazar Arama: bulunan dukkanlarin listesi (vid + x + y)
#endif

	HEADER_GC_MOUNT								= 61,
	HEADER_GC_OWNERSHIP							= 62,
	HEADER_GC_TARGET			 				= 63,
#ifdef __GEM_SYSTEM__
	HEADER_GC_GEM 								= 64,
#endif
	HEADER_GC_WARP								= 65,

	HEADER_GC_ADD_FLY_TARGETING					= 69,
	HEADER_GC_CREATE_FLY						= 70,
	HEADER_GC_FLY_TARGETING						= 71,
	HEADER_GC_SKILL_LEVEL_OLD					= 72,
	HEADER_GC_SKILL_LEVEL						= 76,

	HEADER_GC_MESSENGER							= 74,
	HEADER_GC_GUILD								= 75,

	HEADER_GC_PARTY_INVITE						= 77,
	HEADER_GC_PARTY_ADD							= 78,
	HEADER_GC_PARTY_UPDATE						= 79,
	HEADER_GC_PARTY_REMOVE						= 80,
	HEADER_GC_QUEST_INFO						= 81,
	HEADER_GC_REQUEST_MAKE_GUILD				= 82,
	HEADER_GC_PARTY_PARAMETER					= 83,

	HEADER_GC_SAFEBOX_SET						= 85,
	HEADER_GC_SAFEBOX_DEL						= 86,
	HEADER_GC_SAFEBOX_WRONG_PASSWORD			= 87,
	HEADER_GC_SAFEBOX_SIZE						= 88,

	HEADER_GC_FISHING							= 89,

	HEADER_GC_EMPIRE							= 90,

	HEADER_GC_PARTY_LINK						= 91,
	HEADER_GC_PARTY_UNLINK						= 92,

	HEADER_GC_REFINE_INFORMATION_OLD			= 95,

	HEADER_GC_VIEW_EQUIP						= 99,

	HEADER_GC_MARK_BLOCK						= 100,
	HEADER_GC_MARK_IDXLIST						= 102,

	HEADER_GC_TIME								= 106,
	HEADER_GC_CHANGE_NAME						= 107,

	HEADER_GC_DUNGEON							= 110,

	HEADER_GC_WALK_MODE							= 111,
	HEADER_GC_SKILL_GROUP						= 112,
	HEADER_GC_MAIN_CHARACTER					= 113,

	HEADER_GC_SEPCIAL_EFFECT					= 114,

	HEADER_GC_NPC_POSITION						= 115,

	HEADER_GC_LOGIN_KEY							= 118,
	HEADER_GC_REFINE_INFORMATION				= 119,
	HEADER_GC_CHANNEL							= 121,

	HEADER_GC_TARGET_UPDATE						= 123,
	HEADER_GC_TARGET_DELETE						= 124,
	HEADER_GC_TARGET_CREATE						= 125,

	HEADER_GC_AFFECT_ADD						= 126,
	HEADER_GC_AFFECT_REMOVE						= 127,

	HEADER_GC_MALL_OPEN							= 122,
	HEADER_GC_MALL_SET							= 128,
	HEADER_GC_MALL_DEL							= 129,

	HEADER_GC_LAND_LIST							= 130,
	HEADER_GC_LOVER_INFO						= 131,
	HEADER_GC_LOVE_POINT_UPDATE					= 132,

	HEADER_GC_SYMBOL_DATA						= 133,

	// MINING
	HEADER_GC_DIG_MOTION						= 134,
	// END_OF_MINING

	HEADER_GC_DAMAGE_INFO						= 135,
	HEADER_GC_CHAR_ADDITIONAL_INFO				= 136,

	// SUPPORT_BGM
	HEADER_GC_MAIN_CHARACTER3_BGM				= 137,
	HEADER_GC_MAIN_CHARACTER4_BGM_VOL			= 138,
	// END_OF_SUPPORT_BGM

#ifdef ENABLE_IKASHOP_SEARCH
	HEADER_GC_NEW_OFFLINESHOP					= 139,	// IKASHOP arama: RESULT / RESULT_DELETE / POPUP cevabi (dinamik boyut)
#endif

	HEADER_GC_AUTH_SUCCESS						= 150,

	HEADER_GC_PANAMA_PACK						= 151,

	//HYBRID CRYPT
	HEADER_GC_HYBRIDCRYPT_KEYS					= 152,
	HEADER_GC_HYBRIDCRYPT_SDB					= 153, // SDB means Supplmentary Data Blocks
	//HYBRID CRYPT

#ifdef ENABLE_GUILD_TOKEN_AUTH
	HEADER_GC_GUILD_TOKEN						= 161,
#endif

#ifdef __SEND_TARGET_INFO__
	HEADER_GC_TARGET_INFO						= 163,
#endif

#ifdef ENABLE_ITEM_SHOP_SYSTEM
	HEADER_GC_ITEM_SHOP							= 167,
#endif

#ifdef KYGN_CHEST_INFO
	HEADER_GC_SET_CHEST_REWARDS					= 170,
#endif

	HEADER_GC_SPECIFIC_EFFECT					= 208,

	HEADER_GC_DRAGON_SOUL_REFINE				= 209,
	HEADER_GC_RESPOND_CHANNELSTATUS				= 210,
#ifdef ENABLE_CUBE_RENEWAL
	HEADER_GC_CUBE_RENEWAL								= 227,
#endif
#ifdef ENABLE_BOT_CONTROL
	HEADER_GC_BOT_CONTROL = 229,
#endif
#ifdef ENABLE_EXCHANGE_LOG
	HEADER_GC_EXCHANGE_LOG						= 235,
#endif
#ifdef ENABLE_CHARACTER_CHEST
	HEADER_GC_CHARACTER_CHEST					= 236,
#endif
#ifdef ENABLE_GM_PLAYER_PANEL
	HEADER_GC_GM_PLAYER_PANEL					= 237,
#endif
#ifdef ENABLE_SAFE_TRADE_SYSTEM
	HEADER_GC_SAFETRADE							= 238,
#endif
#ifdef ENABLE_GIFT_SEND_SYSTEM
	HEADER_GC_GIFT_LIST							= 239,
	HEADER_GC_GIFT_FIND_RESULT					= 240,
	HEADER_GC_GIFT_SEND_RESULT					= 241,
	HEADER_GC_GIFT_EP							= 242,
	HEADER_GC_GIFT_NOTIFY						= 243,
	HEADER_GC_GIFT_POINT						= 244,
	HEADER_GC_GIFT_RANK							= 245,
#endif
#ifdef ENABLE_LUCKY_DRAW
	HEADER_GC_LUCKYDRAW_INFO					= 246,
#endif
#ifdef ENABLE_WS_TOURNAMENT
	HEADER_GC_WS_TOURNAMENT						= 247,
	HEADER_GC_SKILL_COOLDOWN					= 231,	// WS turnuva: raunt basi skill sifirlama (Eski_A paritesi)
#endif
#ifdef ENABLE_GM_ATLAS_PLAYERS
	HEADER_GC_GM_ATLAS_PLAYERS					= 248,
#endif
	/////////////////////////////////////////////////////////////////////////////

	HEADER_GG_LOGIN								= 1,
	HEADER_GG_LOGOUT							= 2,
	HEADER_GG_RELAY								= 3,
	HEADER_GG_NOTICE							= 4,
	HEADER_GG_SHUTDOWN							= 5,
	HEADER_GG_GUILD								= 6,
	HEADER_GG_DISCONNECT						= 7,
	HEADER_GG_SHOUT								= 8,
	HEADER_GG_SETUP								= 9,
	HEADER_GG_MESSENGER_ADD						= 10,
	HEADER_GG_MESSENGER_REMOVE					= 11,
	HEADER_GG_FIND_POSITION						= 12,
	HEADER_GG_WARP_CHARACTER					= 13,
	HEADER_GG_GUILD_WAR_ZONE_MAP_INDEX			= 15,
	HEADER_GG_TRANSFER							= 16,
	HEADER_GG_XMAS_WARP_SANTA					= 17,
	HEADER_GG_XMAS_WARP_SANTA_REPLY				= 18,
	HEADER_GG_RELOAD_CRC_LIST					= 19,
	HEADER_GG_LOGIN_PING						= 20,
	HEADER_GG_CHECK_CLIENT_VERSION				= 21,
	HEADER_GG_BLOCK_CHAT						= 22,

	HEADER_GG_MONARCH_NOTICE					= 26,
	HEADER_GG_MONARCH_TRANSFER					= 27,

	HEADER_GG_CHECK_AWAKENESS					= 29,
#ifdef ENABLE_FULL_NOTICE
	HEADER_GG_BIG_NOTICE						= 30,
#endif

#ifdef ENABLE_ITEM_SHOP_SYSTEM
	HEADER_GG_NESNE								= 34,
#endif

#ifdef DC_P2P_UPDATE
	HEADER_GG_DC_P2P_UPDATE						= 35,
#endif

#ifdef METIN35_ADMIN_PANEL
	HEADER_GG_ADMIN_PANEL						= 36,
#endif

#ifdef ENABLE_GM_ONLY_LOGIN
	HEADER_GG_GM_ONLY_LOGIN						= 38,
#endif

	// bilerek ifdef'siz: define kapali derlenen core bu header'i tanimazsa P2P linkini koparir
	// (input.cpp UNKNOWN HEADER -> PHASE_CLOSE); kayit kossulsuz, gonderici/isleyici define'lidir
	HEADER_GG_RELOAD_ETC_DROP					= 37,

#ifdef ENABLE_BOT_CONTROL_SOFT_MODE
	HEADER_GG_BOT_CONTROL_ENFORCE				= 39,
#endif
#ifdef ENABLE_GIFT_SEND_SYSTEM
	HEADER_GG_GIFT_NOTIFY						= 40,
#endif
#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
	HEADER_GG_CLIENTLESS_TRAP					= 41,
#endif
#ifdef ENABLE_IKASHOP_SEARCH
	HEADER_GG_IKASHOP_SOLD						= 42,	// uzak satis: canli tezgahi tasiyan core'da kirmizi ghost + oto-kapanis senkronu
#endif
	HEADER_GG_RELOAD_MOB_DROP					= 43,	// bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu)

#ifdef ENABLE_LUCKY_DRAW
	HEADER_GG_LUCKY_DRAW						= 44,
#endif

#ifdef ENABLE_MESSENGER_BLOCK
	HEADER_GG_MESSENGER_BLOCK_ADD				= 45,
	HEADER_GG_MESSENGER_BLOCK_REMOVE			= 46,
#endif

	// bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu): kayit kosulsuz, gonderici/isleyici define'lidir
	HEADER_GG_WS_TOURNAMENT						= 47,
	HEADER_GG_WS_BRACKET						= 48,	// bilerek ifdef'siz (bkz. 47 notu); bracket snapshot yayini

	// bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu): kayit kosulsuz, gonderici/isleyici define'lidir
	HEADER_GG_PHANTOM_TRAP						= 49,

	// bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu): kayit kosulsuz, gonderici/isleyici define'lidir
	HEADER_GG_RELOAD_SPAM_DB					= 50,

	// bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu): kayit kosulsuz, gonderici/isleyici define'lidir
	HEADER_GG_ORB_EVENT							= 51,	// Kure Avi: master core siralama snapshot'i (sub 1) + odul sonucu (sub 2)

};

#pragma pack(1)
typedef struct SPacketGGSetup
{
	BYTE	bHeader;
	WORD	wPort;
	BYTE	bChannel;
} TPacketGGSetup;

typedef struct SPacketGGLogin
{
	BYTE	bHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	DWORD	dwPID;
	BYTE	bEmpire;
	long	lMapIndex;
	BYTE	bChannel;
	BYTE	bLevel;
} TPacketGGLogin;

typedef struct SPacketGGLogout
{
	BYTE	bHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketGGLogout;

typedef struct SPacketGGRelay
{
	BYTE	bHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	long	lSize;
} TPacketGGRelay;

typedef struct SPacketGGNotice
{
	BYTE	bHeader;
	long	lSize;
} TPacketGGNotice;

typedef struct SPacketGGMonarchNotice
{
	BYTE	bHeader;
	BYTE	bEmpire;
	long	lSize;
} TPacketGGMonarchNotice;

//FORKED_ROAD
typedef struct SPacketGGForkedMapInfo
{
	BYTE	bHeader;
	BYTE	bPass;
	BYTE	bSungzi;
} TPacketGGForkedMapInfo;
//END_FORKED_ROAD
typedef struct SPacketGGShutdown
{
	BYTE	bHeader;
} TPacketGGShutdown;

typedef struct SPacketGGGuild
{
	BYTE	bHeader;
	BYTE	bSubHeader;
	DWORD	dwGuild;
} TPacketGGGuild;

enum
{
	GUILD_SUBHEADER_GG_CHAT,
	GUILD_SUBHEADER_GG_SET_MEMBER_COUNT_BONUS,
};

typedef struct SPacketGGGuildChat
{
	BYTE	bHeader;
	BYTE	bSubHeader;
	DWORD	dwGuild;
	char	szText[CHAT_MAX_LEN + 1];
} TPacketGGGuildChat;

typedef struct SPacketGGParty
{
	BYTE	header;
	BYTE	subheader;
	DWORD	pid;
	DWORD	leaderpid;
} TPacketGGParty;

enum
{
	PARTY_SUBHEADER_GG_CREATE,
	PARTY_SUBHEADER_GG_DESTROY,
	PARTY_SUBHEADER_GG_JOIN,
	PARTY_SUBHEADER_GG_QUIT,
};

typedef struct SPacketGGDisconnect
{
	BYTE	bHeader;
	char	szLogin[LOGIN_MAX_LEN + 1];
} TPacketGGDisconnect;

typedef struct SPacketGGShout
{
	BYTE	bHeader;
	BYTE	bEmpire;
	char	szText[CHAT_MAX_LEN + 1];
#if defined(__BL_CLIENT_LOCALE_STRING__)
	bool	bCanFormat;
#endif
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	char    szCountry[COUNTRY_NAME_MAX_LEN + 1];
#endif
} TPacketGGShout;

typedef struct SPacketGGXmasWarpSanta
{
	BYTE	bHeader;
	BYTE	bChannel;
	long	lMapIndex;
} TPacketGGXmasWarpSanta;

typedef struct SPacketGGXmasWarpSantaReply
{
	BYTE	bHeader;
	BYTE	bChannel;
} TPacketGGXmasWarpSantaReply;

typedef struct SPacketGGMessenger
{
	BYTE        bHeader;
	char        szAccount[CHARACTER_NAME_MAX_LEN + 1];
	char        szCompanion[CHARACTER_NAME_MAX_LEN + 1];
} TPacketGGMessenger;

typedef struct SPacketGGFindPosition
{
	BYTE header;
	DWORD dwFromPID;
	DWORD dwTargetPID;
} TPacketGGFindPosition;

typedef struct SPacketGGWarpCharacter
{
	BYTE header;
	DWORD pid;
	long x;
	long y;
#ifdef ENABLE_CMD_WARP_IN_DUNGEON
	int mapIndex;
#endif
#ifdef WARP_CH_UPDATE
	BYTE	byChannel;
#endif
} TPacketGGWarpCharacter;

//  HEADER_GG_GUILD_WAR_ZONE_MAP_INDEX	    = 15,

typedef struct SPacketGGGuildWarMapIndex
{
	BYTE bHeader;
	DWORD dwGuildID1;
	DWORD dwGuildID2;
	long lMapIndex;
} TPacketGGGuildWarMapIndex;

typedef struct SPacketGGTransfer
{
	BYTE	bHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	long	lX, lY;
} TPacketGGTransfer;

typedef struct SPacketGGLoginPing
{
	BYTE	bHeader;
	char	szLogin[LOGIN_MAX_LEN + 1];
} TPacketGGLoginPing;

typedef struct SPacketGGBlockChat
{
	BYTE	bHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	long	lBlockDuration;
} TPacketGGBlockChat;

typedef struct command_text
{
	BYTE	bHeader;
} TPacketCGText;

typedef struct command_handshake
{
	BYTE	bHeader;
	DWORD	dwHandshake;
	DWORD	dwTime;
	long	lDelta;
} TPacketCGHandshake;

typedef struct command_login
{
	BYTE	header;
	char	login[LOGIN_MAX_LEN + 1];
	char	passwd[PASSWD_MAX_LEN + 1];
} TPacketCGLogin;

typedef struct command_login2
{
	BYTE	header;
	char	login[LOGIN_MAX_LEN + 1];
	DWORD	dwLoginKey;
	DWORD	adwClientKey[4];
} TPacketCGLogin2;

typedef struct command_login3
{
	BYTE	header;
	char	login[LOGIN_MAX_LEN + 1];
	char	passwd[PASSWD_MAX_LEN + 1];
	DWORD	adwClientKey[4];
#ifdef METIN35_ADMIN_PANEL
	BYTE	versionKey;
#endif
} TPacketCGLogin3;

typedef struct packet_login_key
{
	BYTE	bHeader;
	DWORD	dwLoginKey;
} TPacketGCLoginKey;

typedef struct command_player_select
{
	BYTE	header;
	BYTE	index;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	char	country[COUNTRY_NAME_MAX_LEN + 1];
#endif
} TPacketCGPlayerSelect;

typedef struct command_player_delete
{
	BYTE	header;
	BYTE	index;
	char	private_code[8];
} TPacketCGPlayerDelete;

typedef struct command_player_create
{
	BYTE        header;
	BYTE        index;
	char        name[CHARACTER_NAME_MAX_LEN + 1];
	WORD        job;
	BYTE	shape;
	BYTE	Con;
	BYTE	Int;
	BYTE	Str;
	BYTE	Dex;
} TPacketCGPlayerCreate;

typedef struct command_player_create_success
{
	BYTE		header;
	BYTE		bAccountCharacterIndex;
	TSimplePlayer	player;
} TPacketGCPlayerCreateSuccess;

typedef struct command_attack
{
	BYTE	bHeader;
	BYTE	bType;
	DWORD	dwVID;
	BYTE	bCRCMagicCubeProcPiece;
	BYTE	bCRCMagicCubeFilePiece;
} TPacketCGAttack;

enum EMoveFuncType
{
	FUNC_WAIT,
	FUNC_MOVE,
	FUNC_ATTACK,
	FUNC_COMBO,
	FUNC_MOB_SKILL,
	_FUNC_SKILL,
	FUNC_MAX_NUM,
	FUNC_SKILL = 0x80,
};

typedef struct command_move
{
	BYTE	bHeader;
	BYTE	bFunc;
	BYTE	bArg;
	BYTE	bRot;
	long	lX;
	long	lY;
	DWORD	dwTime;
} TPacketCGMove;

typedef struct command_sync_position_element
{
	DWORD	dwVID;
	long	lX;
	long	lY;
} TPacketCGSyncPositionElement;

typedef struct command_sync_position
{
	BYTE	bHeader;
	WORD	wSize;
} TPacketCGSyncPosition;

typedef struct command_chat
{
	BYTE	header;
	WORD	size;
	BYTE	type;
} TPacketCGChat;

typedef struct command_whisper
{
	BYTE	bHeader;
	WORD	wSize;
	char 	szNameTo[CHARACTER_NAME_MAX_LEN + 1];
} TPacketCGWhisper;

typedef struct command_entergame
{
	BYTE	header;
} TPacketCGEnterGame;

typedef struct command_item_use
{
	BYTE 	header;
	TItemPos 	Cell;
} TPacketCGItemUse;

typedef struct command_item_use_to_item
{
	BYTE	header;
	TItemPos	Cell;
	TItemPos	TargetCell;
} TPacketCGItemUseToItem;

typedef struct command_item_drop
{
	BYTE 	header;
	TItemPos 	Cell;
	DWORD	gold;
#if defined(ENABLE_CHEQUE_SYSTEM) && !defined(DISABLE_CHEQUE_DROP)
	DWORD	cheque;
#endif
} TPacketCGItemDrop;

typedef struct command_item_drop2
{
	BYTE 	header;
	TItemPos 	Cell;
	DWORD	gold;
#if defined(ENABLE_CHEQUE_SYSTEM) && !defined(DISABLE_CHEQUE_DROP)
	DWORD	cheque;
#endif
	BYTE	count;
} TPacketCGItemDrop2;

typedef struct command_item_move
{
	BYTE 	header;
	TItemPos	Cell;
	TItemPos	CellTo;
	BYTE	count;
} TPacketCGItemMove;

typedef struct command_item_pickup
{
	BYTE 	header;
	DWORD	vid;
} TPacketCGItemPickup;

static_assert(sizeof(TPacketCGItemPickup) == 5, "TPacketCGItemPickup legacy wire size changed");

typedef struct command_item_pickup_auth
{
	BYTE 	header;
	DWORD	vid;
	DWORD	sequence;
	DWORD	hash;
} TPacketCGItemPickupAuth;

static_assert(sizeof(TPacketCGItemPickupAuth) == 13, "TPacketCGItemPickupAuth wire size changed");
static_assert(offsetof(TPacketCGItemPickupAuth, sequence) == 5, "TPacketCGItemPickupAuth sequence offset changed");
static_assert(offsetof(TPacketCGItemPickupAuth, hash) == 9, "TPacketCGItemPickupAuth hash must be the last field");

typedef struct command_quickslot_add
{
	BYTE	header;
	BYTE	pos;
	TQuickslot	slot;
} TPacketCGQuickslotAdd;

typedef struct command_quickslot_del
{
	BYTE	header;
	BYTE	pos;
} TPacketCGQuickslotDel;

typedef struct command_quickslot_swap
{
	BYTE	header;
	BYTE	pos;
	BYTE	change_pos;
} TPacketCGQuickslotSwap;

enum
{
	SHOP_SUBHEADER_CG_END,
	SHOP_SUBHEADER_CG_BUY,
	SHOP_SUBHEADER_CG_SELL,
	SHOP_SUBHEADER_CG_SELL2
};

typedef struct command_shop_buy
{
	BYTE	count;
} TPacketCGShopBuy;

typedef struct command_shop_sell
{
	BYTE	pos;
	BYTE	count;
} TPacketCGShopSell;

typedef struct command_shop
{
	BYTE	header;
	BYTE	subheader;
} TPacketCGShop;

typedef struct command_on_click
{
	BYTE	header;
	DWORD	vid;
} TPacketCGOnClick;

enum
{
	EXCHANGE_SUBHEADER_CG_START,	/* arg1 == vid of target character */
	EXCHANGE_SUBHEADER_CG_ITEM_ADD,	/* arg1 == position of item */
	EXCHANGE_SUBHEADER_CG_ITEM_DEL,	/* arg1 == position of item */
	EXCHANGE_SUBHEADER_CG_ELK_ADD,	/* arg1 == amount of gold */
	EXCHANGE_SUBHEADER_CG_ACCEPT,	/* arg1 == not used */
	EXCHANGE_SUBHEADER_CG_CANCEL,	/* arg1 == not used */
#ifdef ENABLE_CHEQUE_SYSTEM
	EXCHANGE_SUBHEADER_CG_CHEQUE_ADD,
#endif
};

typedef struct command_exchange
{
	BYTE	header;
	BYTE	sub_header;
	DWORD	arg1;
	BYTE	arg2;
	TItemPos	Pos;
} TPacketCGExchange;

#ifdef ENABLE_SAFE_TRADE_SYSTEM
enum ESafeTradeSubCG
{
	SAFETRADE_SUBCG_OPEN,
	SAFETRADE_SUBCG_ADD_ITEM,
	SAFETRADE_SUBCG_REMOVE_ITEM,
	SAFETRADE_SUBCG_LOCK,
	SAFETRADE_SUBCG_CONFIRM,
	SAFETRADE_SUBCG_CANCEL,
	SAFETRADE_SUBCG_VIEW,
	SAFETRADE_SUBCG_CLAIM,
};
enum ESafeTradeSubGC
{
	SAFETRADE_SUBGC_OPEN,
	SAFETRADE_SUBGC_ITEM_SET,
	SAFETRADE_SUBGC_ITEM_DEL,
	SAFETRADE_SUBGC_STATUS,
	SAFETRADE_SUBGC_CLOSE,
	SAFETRADE_SUBGC_INCOMING,
	SAFETRADE_SUBGC_TEXT,
};

typedef struct command_safetrade
{
	BYTE		header;
	BYTE		subheader;
	DWORD		arg1;		// trade_id (VIEW/CLAIM)
	BYTE		arg2;		// depot_pos (ADD/REMOVE)
	TItemPos	pos;		// envanter pozisyonu (ADD_ITEM)
} TPacketCGSafeTrade;

typedef struct packet_safetrade
{
	BYTE		header;
	WORD		size;
	BYTE		subheader;
	DWORD		trade_id;
	BYTE		pos;		// depo hucresi / status / outgoing-flag / text-code
	DWORD		vnum;
	DWORD		count;
	long		alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
	// INCOMING: ardindan (count) adet TSafeTradeListEntry (tables.h) gelir
} TPacketGCSafeTrade;
#endif

typedef struct command_position
{
	BYTE	header;
	BYTE	position;
} TPacketCGPosition;

typedef struct command_script_answer
{
	BYTE	header;
	BYTE	answer;
	//char	file[32 + 1];
	//BYTE	answer[16 + 1];
} TPacketCGScriptAnswer;

typedef struct command_script_button
{
	BYTE        header;
	unsigned int	idx;
} TPacketCGScriptButton;

typedef struct command_quest_input_string
{
	BYTE header;
	char msg[64+1];
} TPacketCGQuestInputString;

typedef struct command_quest_confirm
{
	BYTE header;
	BYTE answer;
	DWORD requestPID;
} TPacketCGQuestConfirm;

typedef struct packet_quest_confirm
{
	BYTE header;
	char msg[64+1];
	long timeout;
	DWORD requestPID;
} TPacketGCQuestConfirm;

typedef struct packet_handshake
{
	BYTE	bHeader;
	DWORD	dwHandshake;
	DWORD	dwTime;
	long	lDelta;
} TPacketGCHandshake;

enum EPhase
{
	PHASE_CLOSE,
	PHASE_HANDSHAKE,
	PHASE_LOGIN,
	PHASE_SELECT,
	PHASE_LOADING,
	PHASE_GAME,
	PHASE_DEAD,

	PHASE_CLIENT_CONNECTING,
	PHASE_DBCLIENT,
	PHASE_P2P,
	PHASE_AUTH,
};

typedef struct packet_phase
{
	BYTE	header;
	BYTE	phase;
} TPacketGCPhase;

enum
{
	LOGIN_FAILURE_ALREADY	= 1,
	LOGIN_FAILURE_ID_NOT_EXIST	= 2,
	LOGIN_FAILURE_WRONG_PASS	= 3,
	LOGIN_FAILURE_FALSE		= 4,
	LOGIN_FAILURE_NOT_TESTOR	= 5,
	LOGIN_FAILURE_NOT_TEST_TIME	= 6,
	LOGIN_FAILURE_FULL		= 7
};

typedef struct packet_login_success
{
	BYTE		bHeader;
	TSimplePlayer	players[PLAYER_PER_ACCOUNT];
	DWORD		guild_id[PLAYER_PER_ACCOUNT];
	char		guild_name[PLAYER_PER_ACCOUNT][GUILD_NAME_MAX_LEN+1];

	DWORD		handle;
	DWORD		random_key;
} TPacketGCLoginSuccess;

typedef struct packet_auth_success
{
	BYTE	bHeader;
	DWORD	dwLoginKey;
	BYTE	bResult;
} TPacketGCAuthSuccess;

typedef struct packet_login_failure
{
	BYTE	header;
	char	szStatus[ACCOUNT_STATUS_MAX_LEN + 1];
} TPacketGCLoginFailure;

typedef struct packet_create_failure
{
	BYTE	header;
	BYTE	bType;
} TPacketGCCreateFailure;

enum
{
	ADD_CHARACTER_STATE_DEAD		= (1 << 0),
	ADD_CHARACTER_STATE_SPAWN		= (1 << 1),
	ADD_CHARACTER_STATE_GUNGON		= (1 << 2),
	ADD_CHARACTER_STATE_KILLER		= (1 << 3),
	ADD_CHARACTER_STATE_PARTY		= (1 << 4),
};

enum ECharacterEquipmentPart
{
	CHR_EQUIPPART_ARMOR,
	CHR_EQUIPPART_WEAPON,
	CHR_EQUIPPART_HEAD,
	CHR_EQUIPPART_HAIR,
#ifdef ENABLE_ACCE_COSTUME_SYSTEM
	CHR_EQUIPPART_ACCE,
#endif
	CHR_EQUIPPART_NUM,
};

typedef struct packet_add_char
{
	BYTE	header;
	DWORD	dwVID;

	float	angle;
	long	x;
	long	y;
	long	z;

	BYTE	bType;
	DWORD	wRaceNum; // @fixme501
	BYTE	bMovingSpeed;
	BYTE	bAttackSpeed;

	BYTE	bStateFlag;
	DWORD	dwAffectFlag[2];
#ifdef OFFLINE_SHOP
	BYTE	byIsMyShop;
#endif
} TPacketGCCharacterAdd;

typedef struct packet_char_additional_info
{
	BYTE    header;
	DWORD   dwVID;
	char    name[CHARACTER_NAME_MAX_LEN + 1];
	DWORD   awPart[CHR_EQUIPPART_NUM]; // @fixme502
	BYTE	bEmpire;
	DWORD   dwGuildID;
	DWORD   dwLevel;
	short	sAlignment;
	BYTE	bPKMode;
	DWORD	dwMountVnum;
#ifdef ENABLE_QUIVER_SYSTEM
	DWORD	dwArrow;
#endif
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	char    country[COUNTRY_NAME_MAX_LEN + 1];
#endif
} TPacketGCCharacterAdditionalInfo;

typedef struct packet_update_char
{
	BYTE	header;
	DWORD	dwVID;

	DWORD	awPart[CHR_EQUIPPART_NUM]; // @fixme502
	BYTE	bMovingSpeed;
	BYTE	bAttackSpeed;

	BYTE	bStateFlag;
	DWORD	dwAffectFlag[2];

	DWORD	dwGuildID;
	short	sAlignment;
	BYTE	bPKMode;
	DWORD	dwMountVnum;
#ifdef ENABLE_QUIVER_SYSTEM
	DWORD	dwArrow;
#endif
#ifdef NEW_SELECT_CHARACTER
	DWORD	dwLastPlaytime{};
#endif
} TPacketGCCharacterUpdate;

typedef struct packet_del_char
{
	BYTE	header;
	DWORD	id;
} TPacketGCCharacterDelete;

typedef struct packet_chat
{
	BYTE	header;
	WORD	size;
	BYTE	type;
	DWORD	id;
	BYTE	bEmpire;
#if defined(__BL_CLIENT_LOCALE_STRING__)
	bool	bCanFormat;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	char	szCountry[COUNTRY_NAME_MAX_LEN + 1];
	packet_chat() : bEmpire(0), bCanFormat(true)
	{
		memset(szCountry, 0, sizeof(szCountry));
	}
#else
	packet_chat() : bCanFormat(true) {}
#endif
#endif
} TPacketGCChat;

typedef struct packet_whisper
{
	BYTE	bHeader;
	WORD	wSize;
	BYTE	bType;
	char	szNameFrom[CHARACTER_NAME_MAX_LEN + 1];
#if defined(__BL_CLIENT_LOCALE_STRING__)
	bool	bCanFormat;
#if defined(__BL_MULTI_LANGUAGE_PREMIUM__)
	BYTE	bEmpire;
	char	szCountry[COUNTRY_NAME_MAX_LEN + 1];
	packet_whisper() : bCanFormat(true), bEmpire(0)
	{
		memset(szCountry, 0, sizeof(szCountry));
	}
#else
	packet_whisper() : bCanFormat(true) {}
#endif
#endif
} TPacketGCWhisper;

typedef struct packet_main_character
{
	BYTE        header;
	DWORD	dwVID;
	DWORD	wRaceNum; // @fixme501
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	long	lx, ly, lz;
	BYTE	empire;
	BYTE	skill_group;
} TPacketGCMainCharacter;

// SUPPORT_BGM
typedef struct packet_main_character3_bgm
{
	enum
	{
		MUSIC_NAME_LEN = 24,
	};

	BYTE    header;
	DWORD	dwVID;
	DWORD	wRaceNum; // @fixme501
	char	szChrName[CHARACTER_NAME_MAX_LEN + 1];
	char	szBGMName[MUSIC_NAME_LEN + 1];
	long	lx, ly, lz;
	BYTE	empire;
	BYTE	skill_group;
} TPacketGCMainCharacter3_BGM;

typedef struct packet_main_character4_bgm_vol
{
	enum
	{
		MUSIC_NAME_LEN = 24,
	};

	BYTE    header;
	DWORD	dwVID;
	DWORD	wRaceNum; // @fixme501
	char	szChrName[CHARACTER_NAME_MAX_LEN + 1];
	char	szBGMName[MUSIC_NAME_LEN + 1];
	float	fBGMVol;
	long	lx, ly, lz;
	BYTE	empire;
	BYTE	skill_group;
} TPacketGCMainCharacter4_BGM_VOL;
// END_OF_SUPPORT_BGM

typedef struct packet_points
{
	BYTE	header;
	INT		points[POINT_MAX_NUM];
} TPacketGCPoints;

typedef struct packet_skill_level
{
	BYTE		bHeader;
	TPlayerSkill	skills[SKILL_MAX_NUM];
} TPacketGCSkillLevel;

typedef struct packet_point_change
{
	int		header;
	DWORD	dwVID;
	BYTE	type;
	long	amount;
	long	value;
} TPacketGCPointChange;

typedef struct packet_stun
{
	BYTE	header;
	DWORD	vid;
} TPacketGCStun;

typedef struct packet_dead
{
	BYTE	header;
	DWORD	vid;
} TPacketGCDead;

struct TPacketGCItemDelDeprecated
{
	BYTE	header;
	TItemPos Cell;
	DWORD	vnum;
	BYTE	count;
	long	alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
};

typedef struct packet_item_set
{
	BYTE	header;
	TItemPos Cell;
	DWORD	vnum;
	BYTE	count;
	DWORD	flags;
	DWORD	anti_flags;
	bool	highlight;
	long	alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
#ifdef ENABLE_ITEM_ENCHANT_USE_COUNT
	DWORD	dwEnchantUseCount;
#endif
#ifdef ENABLE_ITEM_UPGRADE_OWNER
	char	szUpgradeOwner[CHARACTER_NAME_MAX_LEN + 1];
#endif
#ifdef ENABLE_SOULBIND_SYSTEM
	long	sealbind;
#endif
} TPacketGCItemSet;

typedef struct packet_item_del
{
	BYTE	header;
	BYTE	pos;
} TPacketGCItemDel;

struct packet_item_use
{
	BYTE	header;
	TItemPos Cell;
	DWORD	ch_vid;
	DWORD	victim_vid;
	DWORD	vnum;
};

struct packet_item_move
{
	BYTE	header;
	TItemPos Cell;
	TItemPos CellTo;
};

typedef struct packet_item_update
{
	BYTE	header;
	TItemPos Cell;
	BYTE	count;
	long	alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
#ifdef ENABLE_ITEM_ENCHANT_USE_COUNT
	DWORD	dwEnchantUseCount;
#endif
#ifdef ENABLE_ITEM_UPGRADE_OWNER
	char	szUpgradeOwner[CHARACTER_NAME_MAX_LEN + 1];
#endif
#ifdef ENABLE_SOULBIND_SYSTEM
	long	sealbind;
#endif
} TPacketGCItemUpdate;

typedef struct packet_item_ground_add
{
	BYTE	bHeader;
	long 	x, y, z;
	DWORD	dwVID;
	DWORD	dwVnum;
#ifdef ENABLE_ITEM_GROUND_EX
	DWORD count{};
	std::array<long, ITEM_SOCKET_MAX_NUM> sockets{};
	std::array<TPlayerItemAttribute, ITEM_ATTRIBUTE_MAX_NUM> attrs{};
#endif
} TPacketGCItemGroundAdd;

typedef struct packet_item_ownership
{
	BYTE	bHeader;
	DWORD	dwVID;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketGCItemOwnership;

typedef struct packet_item_ground_del
{
	BYTE	bHeader;
	DWORD	dwVID;
} TPacketGCItemGroundDel;

struct packet_quickslot_add
{
	BYTE	header;
	BYTE	pos;
	TQuickslot	slot;
};

struct packet_quickslot_del
{
	BYTE	header;
	BYTE	pos;
};

struct packet_quickslot_swap
{
	BYTE	header;
	BYTE	pos;
	BYTE	pos_to;
};

struct packet_motion
{
	BYTE	header;
	DWORD	vid;
	DWORD	victim_vid;
	WORD	motion;
};

enum EPacketShopSubHeaders
{
	SHOP_SUBHEADER_GC_START,
	SHOP_SUBHEADER_GC_END,
	SHOP_SUBHEADER_GC_UPDATE_ITEM,
	SHOP_SUBHEADER_GC_UPDATE_PRICE,
	SHOP_SUBHEADER_GC_OK,
	SHOP_SUBHEADER_GC_NOT_ENOUGH_MONEY,
	SHOP_SUBHEADER_GC_SOLDOUT,
	SHOP_SUBHEADER_GC_INVENTORY_FULL,
	SHOP_SUBHEADER_GC_INVALID_POS,
	SHOP_SUBHEADER_GC_SOLD_OUT,
	SHOP_SUBHEADER_GC_START_EX,
	SHOP_SUBHEADER_GC_NOT_ENOUGH_MONEY_EX,
#ifdef ENABLE_CHEQUE_SYSTEM
	SHOP_SUBHEADER_GC_NOT_ENOUGH_CHEQUE,
	SHOP_SUBHEADER_GC_NOT_ENOUGH_MONEY_CHEQUE,
#endif
#ifdef ENABLE_MULTISHOP
	SHOP_SUBHEADER_GC_NOT_ENOUGH_ITEM,
	SHOP_SUBHEADER_GC_NOT_ENOUGH_GEM,
#endif
};

typedef struct packet_shop_item
{
	DWORD       vnum;
	DWORD       price;
#ifdef ENABLE_CHEQUE_SYSTEM
	DWORD		cheque;
#endif
#ifdef ENABLE_MULTISHOP
	DWORD		wPriceVnum;
	DWORD		wPrice;
	DWORD		gem_price;
#endif
	BYTE        count;
	BYTE		display_pos;
	long	alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
	BYTE		bSold;
} TShopItemData;

typedef struct packet_shop_start
{
	DWORD   owner_vid;
#ifdef OFFLINE_SHOP
	BYTE	byIsMyShop;
#endif
	struct packet_shop_item	items[SHOP_HOST_ITEM_MAX_NUM];
} TPacketGCShopStart;

typedef struct packet_shop_start_ex
{
	typedef struct sub_packet_shop_tab
	{
		char name[SHOP_TAB_NAME_MAX];
		BYTE coin_type;
		packet_shop_item items[SHOP_HOST_ITEM_MAX_NUM];
	} TSubPacketShopTab;
	DWORD owner_vid;
	BYTE shop_tab_count;
} TPacketGCShopStartEx;

typedef struct packet_shop_update_item
{
	BYTE			pos;
	struct packet_shop_item	item;
} TPacketGCShopUpdateItem;

typedef struct packet_shop_update_price
{
	int				iPrice;
} TPacketGCShopUpdatePrice;

typedef struct packet_shop
{
	BYTE        header;
	WORD	size;
	BYTE        subheader;
} TPacketGCShop;

#ifdef OFFLINE_SHOP
// Pazar Arama (ShopSearch) paketleri - istemci/sunucu birebir ayni olmak zorunda.
// CG: oyuncu bir kategori secip arama yapar. searchIndex = category*SHOP_CATEGORY_MAX_SUB + sub
// Item-secmeli arama (ENABLE_SHOP_SEARCH_ITEM_SELECT): secilen (vnum, socket0) ciftleri.
// Wire alanlari HER ZAMAN derlenir (bSold emsali); ozellik kapaliyken selCount=0 gider.
enum { SHOP_SEARCH_SELECT_MAX = 30 };

typedef struct command_shop_search_sel
{
	DWORD	vnum;
	int		socket0;
} TShopSearchSelElement;

typedef struct command_shop_search
{
	BYTE	header;			// HEADER_CG_SHOP_SEARCH
	DWORD	searchIndex;	// kategori indexi (kaynaktaki "itemVnum" alanina karsilik gelir)
	int		socket0;		// UI'dan her zaman 0; protokol uyumu icin saklanir
	BYTE	selCount;		// 0 = tum alt-kategori aranir (eski davranis)
	TShopSearchSelElement	sel[SHOP_SEARCH_SELECT_MAX];	// sadece ilk selCount giris gecerli
} TPacketCGShopSearch;

// GC: bulunan her dukkan icin sahip/tezgah vid + harita konumu
typedef struct packet_shop_search_result_element
{
	DWORD	shopVid;
	long	x;
	long	y;
} TShopSearchResultElement;

// GC baslik paketi; ardindan count adet TShopSearchResultElement gelir
typedef struct packet_gc_shop_search
{
	BYTE	header;			// HEADER_GC_SHOP_SEARCH
	WORD	size;			// toplam paket boyutu
	WORD	count;			// sonuc sayisi
} TPacketGCShopSearch;
#endif

#ifdef ENABLE_IKASHOP_SEARCH
// IKASHOP tarzi global Pazar Arama: kanal/harita bagimsiz filtreli arama + uzaktan satin alma.
// Kalici veri mevcut player_shop/player_shop_items(sold) tablolarindadir; bu paketler yalnizca
// arama/alim/goruntuleme tasir. Client Packet.h ile BIREBIR ayni olmak zorunda (rebuild+repack birlikte).
enum EIkaSearchWire
{
	IKASEARCH_FILTER_NAME_LEN	= 25,	// 24 karakter + NUL
	IKASEARCH_FILTER_ATTR_NUM	= 5,	// ayni anda filtrelenebilir efsun sayisi
	IKASEARCH_SHOPNAME_LEN		= 40,	// player_shop.name (tabela 32+NUL, pay birakildi)
	IKASEARCH_POPUP_KEY_LEN		= 64,	// ASCII locale anahtari; ceviriyi client yapar
};

enum EIkaSearchCGSub
{
	IKASEARCH_CG_FILTER			= 0,	// filtreli arama istegi
	IKASEARCH_CG_BUY			= 1,	// sonuc listesinden uzaktan satin alma
	IKASEARCH_CG_VIEW_SHOP		= 2,	// dukkanin DB anlik goruntusu (salt-okunur, byIsMyShop=2)
};

enum EIkaSearchGCSub
{
	IKASEARCH_GC_RESULT			= 0,	// zarf + wCount x SIkaSearchResult
	IKASEARCH_GC_RESULT_DELETE	= 1,	// zarf + DWORD itemDBID (kart "SATILDI" kirmizisi)
	IKASEARCH_GC_POPUP			= 2,	// zarf + char szLocaleKey[IKASEARCH_POPUP_KEY_LEN]
};

// CG 84: tek sabit struct (ShopSearch 250B emsali); kullanilmayan alanlar 0 gider
typedef struct SPacketCGIkaShopSearch
{
	BYTE	bHeader;						// HEADER_CG_NEW_OFFLINESHOP
	BYTE	bSubheader;						// EIkaSearchCGSub
	// --- FILTER alanlari ---
	char	szName[IKASEARCH_FILTER_NAME_LEN];	// isim aramasi (kucuk-harf substring); bos = filtre yok
	BYTE	bType;							// item tipi; 0xFF = filtre yok
	BYTE	bSubType;						// alt tip; 0xFF = filtre yok
	DWORD	dwPriceMin;						// yang; 0 = alt sinir yok
	DWORD	dwPriceMax;						// yang; 0 = filtre yok (GOLD_MAX 2e9 < 2^32)
	int		iLevelMin;						// item seviye limiti araligi; 0 = sinir yok
	int		iLevelMax;
	TPlayerItemAttribute	aFilterAttrs[IKASEARCH_FILTER_ATTR_NUM];	// bType=0 gecersiz; sValue = minimum deger
	int		iReserved1;						// IKASHOP sash/simya alanlarinin yeri; v1'de 0
	int		iReserved2;
	// --- BUY / VIEW_SHOP alanlari ---
	DWORD	dwOwnerPID;						// player_shop.player_id
	DWORD	dwItemDBID;						// player_shop_items.id (AUTO_INCREMENT; bayat istek zararsiz)
	DWORD	dwSeenPrice;					// alicinin ekranda gordugu fiyat (front-run korumasi)
} TPacketCGIkaShopSearch;

// GC 139 zarfi (dinamik; DYNAMIC_SIZE_PACKET, LARGE degil: 6 + 250x99 = 24756 < 65535)
typedef struct SPacketGCIkaShopSearch
{
	BYTE	bHeader;						// HEADER_GC_NEW_OFFLINESHOP
	WORD	wSize;							// zarf dahil toplam boyut
	BYTE	bSubheader;						// EIkaSearchGCSub
	WORD	wCount;							// RESULT: sonuc sayisi; digerlerinde 0
} TPacketGCIkaShopSearch;

// RESULT: zarfin ardindan wCount adet
typedef struct SIkaSearchResult
{
	DWORD	dwItemDBID;						// satin almanin anahtari
	DWORD	dwOwnerPID;
	char	szShopName[IKASEARCH_SHOPNAME_LEN];
	BYTE	bChannel;						// kartta "Ch2" etiketi
	int		iMapIndex;						// bilgi amacli
	DWORD	dwVnum;
	BYTE	bCount;
	DWORD	dwPrice;
	int		aiSockets[ITEM_SOCKET_MAX_NUM];	// wire'da long KULLANILMAZ (64-bit goc dersi)
	TPlayerItemAttribute	aAttrs[ITEM_ATTRIBUTE_MAX_NUM];
	int		iDurationMin;					// dukkanin kalan suresi (dakika)
} SIkaSearchResult;

// GG 42: uzak satis bildirimi (tum core'lara); dupe korumasi SQL claim'dedir, bu paket yalniz gorsel senkron
typedef struct SPacketGGIkaShopSold
{
	BYTE	bHeader;						// HEADER_GG_IKASHOP_SOLD
	DWORD	dwOwnerPID;
	DWORD	dwItemDBID;
} TPacketGGIkaShopSold;

// Wire boyutlari iki tarafta (gcc -m32 / MSVC) birebir ayni olmak zorunda
static_assert(sizeof(TPacketCGIkaShopSearch) == 80, "ikasearch CG wire boyutu bozuldu");
static_assert(sizeof(TPacketGCIkaShopSearch) == 6, "ikasearch GC zarf boyutu bozuldu");
static_assert(sizeof(SIkaSearchResult) == 99, "ikasearch sonuc karti boyutu bozuldu");
static_assert(sizeof(TPacketGGIkaShopSold) == 9, "ikasearch GG boyutu bozuldu");
#endif

struct packet_exchange
{
	BYTE	header;
	BYTE	sub_header;
	BYTE	is_me;
	DWORD	arg1;	// vnum
	TItemPos	arg2;	// cell
	DWORD	arg3;	// count
	long	alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
#ifdef ENABLE_ITEM_ENCHANT_USE_COUNT
	DWORD	dwEnchantUseCount;
#endif
#ifdef ENABLE_ITEM_UPGRADE_OWNER
	char	szUpgradeOwner[CHARACTER_NAME_MAX_LEN + 1];
#endif
};

enum EPacketTradeSubHeaders
{
	EXCHANGE_SUBHEADER_GC_START,	/* arg1 == vid */
	EXCHANGE_SUBHEADER_GC_ITEM_ADD,	/* arg1 == vnum  arg2 == pos  arg3 == count */
	EXCHANGE_SUBHEADER_GC_ITEM_DEL,
	EXCHANGE_SUBHEADER_GC_GOLD_ADD,	/* arg1 == gold */
	EXCHANGE_SUBHEADER_GC_ACCEPT,	/* arg1 == accept */
	EXCHANGE_SUBHEADER_GC_END,		/* arg1 == not used */
	EXCHANGE_SUBHEADER_GC_ALREADY,	/* arg1 == not used */
	EXCHANGE_SUBHEADER_GC_LESS_GOLD,	/* arg1 == not used */
#ifdef ENABLE_CHEQUE_SYSTEM
	EXCHANGE_SUBHEADER_GC_CHEQUE_ADD,
	EXCHANGE_SUBHEADER_GC_LESS_CHEQUE,
#endif
};

struct packet_position
{
	BYTE	header;
	DWORD	vid;
	BYTE	position;
};

typedef struct packet_ping
{
	BYTE	header;
} TPacketGCPing;

struct packet_script
{
	BYTE	header;
	WORD	size;
	BYTE	skin;
	WORD	src_size;
#ifdef ENABLE_QUEST_CATEGORY
	BYTE	quest_flag;
#endif
};

typedef struct packet_change_speed
{
	BYTE		header;
	DWORD		vid;
	WORD		moving_speed;
} TPacketGCChangeSpeed;

struct packet_mount
{
	BYTE	header;
	DWORD	vid;
	DWORD	mount_vid;
	BYTE	pos;
	DWORD	x, y;
};

typedef struct packet_move
{
	BYTE		bHeader;
	BYTE		bFunc;
	BYTE		bArg;
	BYTE		bRot;
	DWORD		dwVID;
	long		lX;
	long		lY;
	DWORD		dwTime;
	DWORD		dwDuration;
} TPacketGCMove;

typedef struct packet_ownership
{
	BYTE		bHeader;
	DWORD		dwOwnerVID;
	DWORD		dwVictimVID;
} TPacketGCOwnership;

typedef struct packet_sync_position_element
{
	DWORD	dwVID;
	long	lX;
	long	lY;
} TPacketGCSyncPositionElement;

typedef struct packet_sync_position
{
	BYTE	bHeader;
	WORD	wSize;
} TPacketGCSyncPosition;

typedef struct packet_fly
{
	BYTE	bHeader;
	BYTE	bType;
	DWORD	dwStartVID;
	DWORD	dwEndVID;
} TPacketGCCreateFly;

typedef struct command_fly_targeting
{
	BYTE		bHeader;
	DWORD		dwTargetVID;
	long		x, y;
} TPacketCGFlyTargeting;

typedef struct packet_fly_targeting
{
	BYTE		bHeader;
	DWORD		dwShooterVID;
	DWORD		dwTargetVID;
	long		x, y;
} TPacketGCFlyTargeting;

typedef struct packet_shoot
{
	BYTE		bHeader;
	BYTE		bType;
} TPacketCGShoot;

typedef struct packet_duel_start
{
	BYTE	header;
	WORD	wSize;
} TPacketGCDuelStart;

enum EPVPModes
{
	PVP_MODE_NONE,
	PVP_MODE_AGREE,
	PVP_MODE_FIGHT,
	PVP_MODE_REVENGE
};

typedef struct packet_pvp
{
	BYTE        bHeader;
	DWORD       dwVIDSrc;
	DWORD       dwVIDDst;
	BYTE        bMode;
} TPacketGCPVP;

typedef struct command_use_skill
{
	BYTE	bHeader;
	DWORD	dwVnum;
	DWORD	dwVID;
} TPacketCGUseSkill;

typedef struct command_target
{
	BYTE	header;
	DWORD	dwVID;
} TPacketCGTarget;

typedef struct packet_target
{
	BYTE	header;
	DWORD	dwVID;
	BYTE	bHPPercent;
} TPacketGCTarget;

typedef struct packet_warp
{
	BYTE	bHeader;
	long	lX;
	long	lY;
	long	lAddr;
	WORD	wPort;
} TPacketGCWarp;

typedef struct command_warp
{
	BYTE	bHeader;
} TPacketCGWarp;

struct packet_quest_info
{
	BYTE header;
	WORD size;
	WORD index;
#ifdef ENABLE_QUEST_CATEGORY
	WORD c_index;
#endif
	BYTE flag;
};

enum
{
#ifdef ENABLE_MESSENGER_BLOCK
	// dikkat: block girisleri basta -> mevcut GC degerleri +4 kayar; client Packet.h ile BIREBIR ayni sira sart
	MESSENGER_SUBHEADER_GC_BLOCK_LIST,
	MESSENGER_SUBHEADER_GC_BLOCK_LOGIN,
	MESSENGER_SUBHEADER_GC_BLOCK_LOGOUT,
	MESSENGER_SUBHEADER_GC_BLOCK_INVITE,	// kullanilmiyor (donor paritesi icin duruyor)
#endif
	MESSENGER_SUBHEADER_GC_LIST,
	MESSENGER_SUBHEADER_GC_LOGIN,
	MESSENGER_SUBHEADER_GC_LOGOUT,
	MESSENGER_SUBHEADER_GC_INVITE,
	#ifdef ENABLE_MESSENGER_REMOVE_SYNC
	MESSENGER_SUBHEADER_GC_REMOVE_FRIEND,
	#endif
};

typedef struct packet_messenger
{
	BYTE header;
	WORD size;
	BYTE subheader;
} TPacketGCMessenger;

typedef struct packet_messenger_guild_list
{
	BYTE connected;
	BYTE length;
	//char login[LOGIN_MAX_LEN+1];
} TPacketGCMessengerGuildList;

typedef struct packet_messenger_guild_login
{
	BYTE length;
	//char login[LOGIN_MAX_LEN+1];
} TPacketGCMessengerGuildLogin;

typedef struct packet_messenger_guild_logout
{
	BYTE length;

	//char login[LOGIN_MAX_LEN+1];
} TPacketGCMessengerGuildLogout;

typedef struct packet_messenger_list_offline
{
	BYTE connected; // always 0
	BYTE length;
} TPacketGCMessengerListOffline;

typedef struct packet_messenger_list_online
{
	BYTE connected; // always 1
	BYTE length;
} TPacketGCMessengerListOnline;

#ifdef ENABLE_MESSENGER_BLOCK
typedef struct packet_messenger_block_list_offline
{
	BYTE connected; // always 0
	BYTE length;
} TPacketGCMessengerBlockListOffline;

typedef struct packet_messenger_block_list_online
{
	BYTE connected; // always 1
	BYTE length;
} TPacketGCMessengerBlockListOnline;
#endif

enum
{
#ifdef ENABLE_MESSENGER_BLOCK
	// dikkat: block girisleri basta -> mevcut CG degerleri +3 kayar; client Packet.h ile BIREBIR ayni sira sart
	MESSENGER_SUBHEADER_CG_ADD_BLOCK_BY_VID,
	MESSENGER_SUBHEADER_CG_ADD_BLOCK_BY_NAME,
	MESSENGER_SUBHEADER_CG_REMOVE_BLOCK,
#endif
	MESSENGER_SUBHEADER_CG_ADD_BY_VID,
	MESSENGER_SUBHEADER_CG_ADD_BY_NAME,
	MESSENGER_SUBHEADER_CG_REMOVE,
	MESSENGER_SUBHEADER_CG_INVITE_ANSWER,
};

typedef struct command_messenger
{
	BYTE header;
	BYTE subheader;
} TPacketCGMessenger;

typedef struct command_messenger_add_by_vid
{
	DWORD vid;
} TPacketCGMessengerAddByVID;

typedef struct command_messenger_add_by_name
{
	BYTE length;
	//char login[LOGIN_MAX_LEN+1];
} TPacketCGMessengerAddByName;

typedef struct command_messenger_remove
{
	char login[LOGIN_MAX_LEN+1];
	//DWORD account;
} TPacketCGMessengerRemove;

#ifdef ENABLE_MESSENGER_BLOCK
typedef struct command_messenger_add_block_by_vid
{
	DWORD vid;
} TPacketCGMessengerAddBlockByVID;

typedef struct command_messenger_add_block_by_name
{
	BYTE length;
} TPacketCGMessengerAddBlockByName;

typedef struct command_messenger_remove_block
{
	char login[LOGIN_MAX_LEN+1];
} TPacketCGMessengerRemoveBlock;
#endif

typedef struct command_safebox_checkout
{
	BYTE	bHeader;
	BYTE	bSafePos;
	TItemPos	ItemPos;
} TPacketCGSafeboxCheckout;

typedef struct command_safebox_checkin
{
	BYTE	bHeader;
	BYTE	bSafePos;
	TItemPos	ItemPos;
} TPacketCGSafeboxCheckin;

///////////////////////////////////////////////////////////////////////////////////
// Party

typedef struct command_party_parameter
{
	BYTE	bHeader;
	BYTE	bDistributeMode;
} TPacketCGPartyParameter;

typedef struct paryt_parameter
{
	BYTE	bHeader;
	BYTE	bDistributeMode;
} TPacketGCPartyParameter;

typedef struct packet_party_add
{
	BYTE	header;
	DWORD	pid;
	char	name[CHARACTER_NAME_MAX_LEN+1];
} TPacketGCPartyAdd;

typedef struct command_party_invite
{
	BYTE	header;
	DWORD	vid;
} TPacketCGPartyInvite;

typedef struct packet_party_invite
{
	BYTE	header;
	DWORD	leader_vid;
} TPacketGCPartyInvite;

typedef struct command_party_invite_answer
{
	BYTE	header;
	DWORD	leader_vid;
	BYTE	accept;
} TPacketCGPartyInviteAnswer;

typedef struct packet_party_update
{
	BYTE	header;
	DWORD	pid;
	BYTE	role;
	BYTE	percent_hp;
	short	affects[7];
} TPacketGCPartyUpdate;

typedef struct packet_party_remove
{
	BYTE header;
	DWORD pid;
} TPacketGCPartyRemove;

typedef struct packet_party_link
{
	BYTE header;
	DWORD pid;
	DWORD vid;
} TPacketGCPartyLink;

typedef struct packet_party_unlink
{
	BYTE header;
	DWORD pid;
	DWORD vid;
} TPacketGCPartyUnlink;

typedef struct command_party_remove
{
	BYTE header;
	DWORD pid;
} TPacketCGPartyRemove;

typedef struct command_party_set_state
{
	BYTE header;
	DWORD pid;
	BYTE byRole;
	BYTE flag;
} TPacketCGPartySetState;

enum
{
	PARTY_SKILL_HEAL = 1,
	PARTY_SKILL_WARP = 2
};

typedef struct command_party_use_skill
{
	BYTE header;
	BYTE bySkillIndex;
	DWORD vid;
} TPacketCGPartyUseSkill;

typedef struct packet_safebox_size
{
	BYTE bHeader;
	BYTE bSize;
} TPacketCGSafeboxSize;

typedef struct packet_safebox_wrong_password
{
	BYTE	bHeader;
} TPacketCGSafeboxWrongPassword;

typedef struct command_empire
{
	BYTE	bHeader;
	BYTE	bEmpire;
} TPacketCGEmpire;

typedef struct packet_empire
{
	BYTE	bHeader;
	BYTE	bEmpire;
} TPacketGCEmpire;

enum
{
	SAFEBOX_MONEY_STATE_SAVE,
	SAFEBOX_MONEY_STATE_WITHDRAW,
};

typedef struct command_safebox_money
{
	BYTE        bHeader;
	BYTE        bState;
	long	lMoney;
} TPacketCGSafeboxMoney;

typedef struct packet_safebox_money_change
{
	BYTE	bHeader;
	long	lMoney;
} TPacketGCSafeboxMoneyChange;

// Guild

enum
{
	GUILD_SUBHEADER_GC_LOGIN,
	GUILD_SUBHEADER_GC_LOGOUT,
	GUILD_SUBHEADER_GC_LIST,
	GUILD_SUBHEADER_GC_GRADE,
	GUILD_SUBHEADER_GC_ADD,
	GUILD_SUBHEADER_GC_REMOVE,
	GUILD_SUBHEADER_GC_GRADE_NAME,
	GUILD_SUBHEADER_GC_GRADE_AUTH,
	GUILD_SUBHEADER_GC_INFO,
	GUILD_SUBHEADER_GC_COMMENTS,
	GUILD_SUBHEADER_GC_CHANGE_EXP,
	GUILD_SUBHEADER_GC_CHANGE_MEMBER_GRADE,
	GUILD_SUBHEADER_GC_SKILL_INFO,
	GUILD_SUBHEADER_GC_CHANGE_MEMBER_GENERAL,
	GUILD_SUBHEADER_GC_GUILD_INVITE,
	GUILD_SUBHEADER_GC_WAR,
	GUILD_SUBHEADER_GC_GUILD_NAME,
	GUILD_SUBHEADER_GC_GUILD_WAR_LIST,
	GUILD_SUBHEADER_GC_GUILD_WAR_END_LIST,
	GUILD_SUBHEADER_GC_WAR_SCORE,
	GUILD_SUBHEADER_GC_MONEY_CHANGE,
};

enum GUILD_SUBHEADER_CG
{
	GUILD_SUBHEADER_CG_ADD_MEMBER,
	GUILD_SUBHEADER_CG_REMOVE_MEMBER,
	GUILD_SUBHEADER_CG_CHANGE_GRADE_NAME,
	GUILD_SUBHEADER_CG_CHANGE_GRADE_AUTHORITY,
	GUILD_SUBHEADER_CG_OFFER,
	GUILD_SUBHEADER_CG_POST_COMMENT,
	GUILD_SUBHEADER_CG_DELETE_COMMENT,
	GUILD_SUBHEADER_CG_REFRESH_COMMENT,
	GUILD_SUBHEADER_CG_CHANGE_MEMBER_GRADE,
	GUILD_SUBHEADER_CG_USE_SKILL,
	GUILD_SUBHEADER_CG_CHANGE_MEMBER_GENERAL,
	GUILD_SUBHEADER_CG_GUILD_INVITE_ANSWER,
	GUILD_SUBHEADER_CG_CHARGE_GSP,
	GUILD_SUBHEADER_CG_DEPOSIT_MONEY,
	GUILD_SUBHEADER_CG_WITHDRAW_MONEY,
};

typedef struct packet_guild
{
	BYTE header;
	WORD size;
	BYTE subheader;
} TPacketGCGuild;

typedef struct packet_guild_name_t
{
	BYTE header;
	WORD size;
	BYTE subheader;
	DWORD	guildID;
	char	guildName[GUILD_NAME_MAX_LEN];
} TPacketGCGuildName;

typedef struct packet_guild_war
{
	DWORD	dwGuildSelf;
	DWORD	dwGuildOpp;
	BYTE	bType;
	BYTE 	bWarState;
} TPacketGCGuildWar;

typedef struct command_guild
{
	BYTE header;
	BYTE subheader;
} TPacketCGGuild;

typedef struct command_guild_answer_make_guild
{
	BYTE header;
	char guild_name[GUILD_NAME_MAX_LEN+1];
} TPacketCGAnswerMakeGuild;

typedef struct command_guild_use_skill
{
	DWORD	dwVnum;
	DWORD	dwPID;
} TPacketCGGuildUseSkill;

// Guild Mark
typedef struct command_mark_login
{
	BYTE    header;
	DWORD   handle;
	DWORD   random_key;
} TPacketCGMarkLogin;

typedef struct command_mark_upload
{
	BYTE	header;
	DWORD	gid;
#ifdef GUILD_LARGE_ICON
	BYTE	image[GuildMarkDef::MARK_PIXEL_BYTES];
#else
	BYTE	image[16*12*4];
#endif
#ifdef ENABLE_GUILD_TOKEN_AUTH
	uint64_t	token;
#endif
} TPacketCGMarkUpload;

typedef struct command_mark_idxlist
{
	BYTE	header;
} TPacketCGMarkIDXList;

typedef struct command_mark_crclist
{
	BYTE	header;
	BYTE	imgIdx;
#ifdef GUILD_LARGE_ICON
	DWORD	crclist[GuildMarkDef::BLOCK_TOTAL];
#else
	DWORD	crclist[80];
#endif
} TPacketCGMarkCRCList;

typedef struct packet_mark_idxlist
{
	BYTE    header;
	DWORD	bufSize;
	WORD	count;
} TPacketGCMarkIDXList;

typedef struct packet_mark_block
{
	BYTE	header;
	DWORD	bufSize;
	BYTE	imgIdx;
	DWORD	count;
} TPacketGCMarkBlock;

typedef struct command_symbol_upload
{
	BYTE	header;
	WORD	size;
	DWORD	guild_id;
#ifdef ENABLE_GUILD_TOKEN_AUTH
	uint64_t	token;
#endif
} TPacketCGGuildSymbolUpload;

typedef struct command_symbol_crc
{
	BYTE header;
	DWORD guild_id;
	DWORD crc;
	DWORD size;
} TPacketCGSymbolCRC;

typedef struct packet_symbol_data
{
	BYTE header;
	WORD size;
	DWORD guild_id;
} TPacketGCGuildSymbolData;

// Fishing

typedef struct command_fishing
{
	BYTE header;
	BYTE dir;
} TPacketCGFishing;

typedef struct packet_fishing
{
	BYTE header;
	BYTE subheader;
	DWORD info;
	BYTE dir;
} TPacketGCFishing;

enum
{
	FISHING_SUBHEADER_GC_START,
	FISHING_SUBHEADER_GC_STOP,
	FISHING_SUBHEADER_GC_REACT,
	FISHING_SUBHEADER_GC_SUCCESS,
	FISHING_SUBHEADER_GC_FAIL,
	FISHING_SUBHEADER_GC_FISH,
};

typedef struct command_give_item
{
	BYTE byHeader;
	DWORD dwTargetVID;
	TItemPos ItemPos;
	BYTE byItemCount;
} TPacketCGGiveItem;

typedef struct SPacketCGHack
{
	BYTE	bHeader;
	char	szBuf[255 + 1];
} TPacketCGHack;

// SubHeader - Dungeon
enum
{
	DUNGEON_SUBHEADER_GC_TIME_ATTACK_START = 0,
	DUNGEON_SUBHEADER_GC_DESTINATION_POSITION = 1,
};

typedef struct packet_dungeon
{
	BYTE bHeader;
	WORD size;
	BYTE subheader;
} TPacketGCDungeon;

typedef struct packet_dungeon_dest_position
{
	long x;
	long y;
} TPacketGCDungeonDestPosition;

typedef struct SPacketGCShopSign
{
	BYTE	bHeader;
	DWORD	dwVID;
	char	szSign[SHOP_SIGN_MAX_LEN + 1];
} TPacketGCShopSign;

typedef struct SPacketCGMyShop
{
	BYTE	bHeader;
	char	szSign[SHOP_SIGN_MAX_LEN + 1];
	BYTE	bCount;
} TPacketCGMyShop;

#ifdef OFFLINE_SHOP
enum EOfflineShopEditAction
{
	OFFLINE_SHOP_EDIT_ACTION_APPLY	= 0,	// kaydet (aktif et)
	OFFLINE_SHOP_EDIT_ACTION_ENTER	= 1,	// duzenleme moduna gir
	OFFLINE_SHOP_EDIT_ACTION_CANCEL	= 2,	// iptal (son kayitli haline don)
#ifdef ENABLE_OFFLINE_SHOP_REMOTE
	OFFLINE_SHOP_EDIT_ACTION_REMOTE_OPEN = 3,	// pazara gitmeden kendi pazarini uzaktan ac + duzenleme moduna gir
#endif
};

// (TOfflineShopPriceUpdate: common/tables.h icinde tanimli)

// Offline dukkan duzenleme paketi. APPLY'da payload sirasi:
//   BYTE removePos[byRemoveCount]
//   TShopItemTable add[byAddCount]            (eklenen: pos + price + display_pos)
//   TOfflineShopPriceUpdate update[byUpdateCount]
// ENTER/CANCEL'da tum count'lar 0.
typedef struct SPacketCGOfflineShopEdit
{
	BYTE	bHeader;
	WORD	wSize;
	BYTE	byAction;
	BYTE	byRemoveCount;
	BYTE	byAddCount;
	BYTE	byUpdateCount;
} TPacketCGOfflineShopEdit;
#endif

typedef struct SPacketGCTime
{
	BYTE	bHeader;
	time_t	time;
} TPacketGCTime;

enum
{
	WALKMODE_RUN,
	WALKMODE_WALK,
};

typedef struct SPacketGCWalkMode
{
	BYTE	header;
	DWORD	vid;
	BYTE	mode;
} TPacketGCWalkMode;

typedef struct SPacketGCChangeSkillGroup
{
	BYTE        header;
	BYTE        skill_group;
} TPacketGCChangeSkillGroup;

typedef struct SPacketCGRefine
{
	BYTE	header;
	BYTE	pos;
	BYTE	type;
} TPacketCGRefine;

typedef struct SPacketCGRequestRefineInfo
{
	BYTE	header;
	BYTE	pos;
} TPacketCGRequestRefineInfo;

typedef struct SPacketGCRefineInformaion
{
	BYTE	header;
	BYTE	type;
	BYTE	pos;
	DWORD	src_vnum;
	DWORD	result_vnum;
	BYTE	material_count;
	int		cost;
	int		prob;
	TRefineMaterial materials[REFINE_MATERIAL_MAX_NUM];
} TPacketGCRefineInformation;

struct TNPCPosition
{
	BYTE bType;
	char name[CHARACTER_NAME_MAX_LEN+1];
	long x;
	long y;
};

typedef struct SPacketGCNPCPosition
{
	BYTE header;
	WORD size;
	WORD count;

	// array of TNPCPosition
} TPacketGCNPCPosition;

typedef struct SPacketGCSpecialEffect
{
	BYTE header;
	BYTE type;
	DWORD vid;
} TPacketGCSpecialEffect;

typedef struct SPacketCGChangeName
{
	BYTE header;
	BYTE index;
	char name[CHARACTER_NAME_MAX_LEN+1];
} TPacketCGChangeName;

typedef struct SPacketGCChangeName
{
	BYTE header;
	DWORD pid;
	char name[CHARACTER_NAME_MAX_LEN+1];
} TPacketGCChangeName;

typedef struct command_client_version2
{
	BYTE header;
	char filename[32+1];
	char timestamp[32+1];
} TPacketCGClientVersion2;

typedef struct packet_channel
{
	BYTE header;
	BYTE channel;
} TPacketGCChannel;

#ifdef ENABLE_GUILD_TOKEN_AUTH
struct TPacketGCGuildToken {
	uint8_t header;
	uint64_t token;
};
#endif

typedef struct SEquipmentItemSet
{
	DWORD   vnum;
	BYTE    count;
	long    alSockets[ITEM_SOCKET_MAX_NUM];
	TPlayerItemAttribute aAttr[ITEM_ATTRIBUTE_MAX_NUM];
#ifdef ENABLE_ITEM_ENCHANT_USE_COUNT
	DWORD	dwEnchantUseCount;
#endif
} TEquipmentItemSet;

typedef struct pakcet_view_equip
{
	BYTE  header;
	DWORD vid;
	TEquipmentItemSet equips[WEAR_MAX_NUM];
} TPacketViewEquip;

typedef struct SLandPacketElement
{
	DWORD	dwID;
	long	x, y;
	long	width, height;
	DWORD	dwGuildID;
} TLandPacketElement;

typedef struct packet_land_list
{
	BYTE	header;
	WORD	size;
} TPacketGCLandList;

typedef struct SPacketGCTargetCreate
{
	BYTE	bHeader;
	long	lID;
	char	szName[32+1];
	DWORD	dwVID;
	BYTE	bType;
} TPacketGCTargetCreate;

typedef struct SPacketGCTargetUpdate
{
	BYTE	bHeader;
	long	lID;
	long	lX, lY;
} TPacketGCTargetUpdate;

typedef struct SPacketGCTargetDelete
{
	BYTE	bHeader;
	long	lID;
} TPacketGCTargetDelete;

typedef struct SPacketGCAffectAdd
{
	BYTE		bHeader;
	TPacketAffectElement elem;
} TPacketGCAffectAdd;

typedef struct SPacketGCAffectRemove
{
	BYTE	bHeader;
	DWORD	dwType;
	BYTE	bApplyOn;
} TPacketGCAffectRemove;

typedef struct packet_lover_info
{
	BYTE header;
	char name[CHARACTER_NAME_MAX_LEN + 1];
	BYTE love_point;
} TPacketGCLoverInfo;

typedef struct packet_love_point_update
{
	BYTE header;
	BYTE love_point;
} TPacketGCLovePointUpdate;

// MINING
typedef struct packet_dig_motion
{
	BYTE header;
	DWORD vid;
	DWORD target_vid;
	BYTE count;
} TPacketGCDigMotion;
// END_OF_MINING

// SCRIPT_SELECT_ITEM
typedef struct command_script_select_item
{
	BYTE header;
	DWORD selection;
} TPacketCGScriptSelectItem;
// END_OF_SCRIPT_SELECT_ITEM

typedef struct packet_damage_info
{
	BYTE header;
	DWORD dwVID;
	BYTE flag;
	int damage;
} TPacketGCDamageInfo;

typedef struct SPacketGGMonarchTransfer
{
	BYTE	bHeader;
	DWORD	dwTargetPID;
	long	x;
	long	y;
} TPacketMonarchGGTransfer;

typedef struct SPacketGGCheckAwakeness
{
	BYTE bHeader;
} TPacketGGCheckAwakeness;

typedef struct SPacketGCPanamaPack
{
	BYTE	bHeader;
	char	szPackName[256];
	BYTE	abIV[32];
} TPacketGCPanamaPack;

typedef struct SPacketGCHybridCryptKeys
{
	SPacketGCHybridCryptKeys() : m_pStream(nullptr) {}
	~SPacketGCHybridCryptKeys()
	{
		if( m_pStream )
		{
			delete[] m_pStream;
			m_pStream = nullptr;
		}
	}

	DWORD GetStreamSize() const
	{
		return sizeof(bHeader) + sizeof(WORD) + sizeof(int) + KeyStreamLen;
	}

	BYTE* GetStreamData()
	{
		if( m_pStream )
			delete[] m_pStream;

		uDynamicPacketSize = (WORD)GetStreamSize();

		m_pStream = new BYTE[ uDynamicPacketSize ];

		memcpy( m_pStream, &bHeader, 1 );
		memcpy( m_pStream+1, &uDynamicPacketSize, 2 );
		memcpy( m_pStream+3, &KeyStreamLen, 4 );

		if( KeyStreamLen > 0 )
			memcpy( m_pStream+7, pDataKeyStream, KeyStreamLen );

		return m_pStream;
	}

	BYTE	bHeader;
	WORD    uDynamicPacketSize;
	int		KeyStreamLen;
	BYTE*   pDataKeyStream;

private:
	BYTE* m_pStream;
} TPacketGCHybridCryptKeys;

typedef struct SPacketGCPackageSDB
{
	SPacketGCPackageSDB() : m_pDataSDBStream(nullptr), m_pStream(nullptr) {}
	~SPacketGCPackageSDB()
	{
		if( m_pStream )
		{
			delete[] m_pStream;
			m_pStream = nullptr;
		}
	}

	DWORD GetStreamSize() const
	{
		return sizeof(bHeader) + sizeof(WORD) + sizeof(int) + iStreamLen;
	}

	BYTE* GetStreamData()
	{
		if( m_pStream )
			delete[] m_pStream;

		uDynamicPacketSize =  GetStreamSize();

		m_pStream = new BYTE[ uDynamicPacketSize ];

		memcpy( m_pStream, &bHeader, 1 );
		memcpy( m_pStream+1, &uDynamicPacketSize, 2 );
		memcpy( m_pStream+3, &iStreamLen, 4 );

		if( iStreamLen > 0 )
			memcpy( m_pStream+7, m_pDataSDBStream, iStreamLen );

		return m_pStream;
	}

	BYTE	bHeader;
	WORD    uDynamicPacketSize;
	int		iStreamLen;
	BYTE*   m_pDataSDBStream;

private:
	BYTE* m_pStream;
} TPacketGCPackageSDB;


#ifdef ENABLE_KADIM_EFSUN_SYSTEM
typedef struct command_item_new_attribute
{
	BYTE		header;
	TItemPos	source_pos;
	TItemPos	target_pos;
	BYTE		bValues[5];
} TPacketCGItemNewAttribute;
#endif

#define MAX_EFFECT_FILE_NAME 128
typedef struct SPacketGCSpecificEffect
{
	BYTE header;
	DWORD vid;
	std::array<char, MAX_EFFECT_FILE_NAME> effect_file{};
} TPacketGCSpecificEffect;

enum EDragonSoulRefineWindowRefineType
{
	DragonSoulRefineWindow_UPGRADE,
	DragonSoulRefineWindow_IMPROVEMENT,
	DragonSoulRefineWindow_REFINE,
};

enum EPacketCGDragonSoulSubHeaderType
{
	DS_SUB_HEADER_OPEN,
	DS_SUB_HEADER_CLOSE,
	DS_SUB_HEADER_DO_REFINE_GRADE,
	DS_SUB_HEADER_DO_REFINE_STEP,
	DS_SUB_HEADER_DO_REFINE_STRENGTH,
	DS_SUB_HEADER_REFINE_FAIL,
	DS_SUB_HEADER_REFINE_FAIL_MAX_REFINE,
	DS_SUB_HEADER_REFINE_FAIL_INVALID_MATERIAL,
	DS_SUB_HEADER_REFINE_FAIL_NOT_ENOUGH_MONEY,
	DS_SUB_HEADER_REFINE_FAIL_NOT_ENOUGH_MATERIAL,
	DS_SUB_HEADER_REFINE_FAIL_TOO_MUCH_MATERIAL,
	DS_SUB_HEADER_REFINE_SUCCEED,
};
typedef struct SPacketCGDragonSoulRefine
{
	SPacketCGDragonSoulRefine() : header (HEADER_CG_DRAGON_SOUL_REFINE)
	{}
	BYTE header;
	BYTE bSubType;
	TItemPos ItemGrid[DRAGON_SOUL_REFINE_GRID_SIZE];
} TPacketCGDragonSoulRefine;

typedef struct SPacketGCDragonSoulRefine
{
	SPacketGCDragonSoulRefine() : header(HEADER_GC_DRAGON_SOUL_REFINE)
	{}
	BYTE header;
	BYTE bSubType;
	TItemPos Pos;
} TPacketGCDragonSoulRefine;

typedef struct SPacketCGStateCheck
{
	BYTE header;
	unsigned long key;
	unsigned long index;
} TPacketCGStateCheck;

typedef struct SPacketGCStateCheck
{
	BYTE header;
	unsigned long key;
	unsigned long index;
	unsigned char state;
} TPacketGCStateCheck;

#ifdef ENABLE_ACCE_COSTUME_SYSTEM
enum
{
	HEADER_CG_ACCE = 211,
	HEADER_GC_ACCE = 215,
	ACCE_SUBHEADER_GC_OPEN = 0,
	ACCE_SUBHEADER_GC_CLOSE,
	ACCE_SUBHEADER_GC_ADDED,
	ACCE_SUBHEADER_GC_REMOVED,
	ACCE_SUBHEADER_CG_REFINED,
	ACCE_SUBHEADER_CG_CLOSE = 0,
	ACCE_SUBHEADER_CG_ADD,
	ACCE_SUBHEADER_CG_REMOVE,
	ACCE_SUBHEADER_CG_REFINE,
};

typedef struct SPacketAcce
{
	BYTE	header;
	BYTE	subheader;
	bool	bWindow;
	DWORD	dwPrice;
	BYTE	bPos;
	TItemPos	tPos;
	DWORD	dwItemVnum;
	DWORD	dwMinAbs;
	DWORD	dwMaxAbs;
} TPacketAcce;
#endif

#ifdef DC_P2P_UPDATE
typedef struct SPacketGGDCP2PUpdate
{
	BYTE	byHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketGGDCP2PUpdate;
#endif

#ifdef ENABLE_EXCHANGE_LOG
typedef struct SPacketGCExchangeLog
{
	BYTE	header;
	DWORD	size;
} TPacketGCExchangeLog;
enum
{
	SUB_EXCHANGELOG_LOAD,
	SUB_EXCHANGELOG_LOAD_ITEM,
};
#endif

#ifdef KYGN_CHEST_INFO
typedef struct SPacketCGGetChestInfo
{
	BYTE	bHeader;
	DWORD	dwChestVnum;
} TPacketCGGetChestInfo;

struct TChestRewards
{
	DWORD	dwVnum;
	int		iCount;

	TChestRewards() : dwVnum(0), iCount(0) {}
	TChestRewards(DWORD _dwVnum, int _iCount) : dwVnum(_dwVnum), iCount(_iCount) {}
};

typedef struct SPacketGCSetChestRewards
{
	BYTE	bHeader;
	WORD	wSize;
	DWORD	dwVnum;
} TPacketGCSetChestRewards;
#endif

#ifdef __SEND_TARGET_INFO__
typedef struct packet_target_info_load
{
	BYTE header;
	DWORD dwVID;
} TPacketCGTargetInfoLoad;

typedef struct packet_target_info
{
	BYTE	header;
	DWORD	dwVID;
	DWORD	race;
	DWORD	dwVnum;
	BYTE	count;
} TPacketGCTargetInfo;
#endif

#ifdef ENABLE_ITEM_SHOP_SYSTEM
typedef struct SPacketGGNesne
{
	BYTE	bHeader;
} TPacketGGNesne;

typedef struct SPacketItemShopData
{
	BYTE	header;
	DWORD	id,category,sub_category, vnum, count, coinsold, coins, socketzero, mark;
	DWORD	socket0, socket1, socket2, socket3, socket4, socket5;
	DWORD	type0, type1, type2, type3, type4, type5, type6;
	DWORD	value0, value1, value2, value3, value4, value5, value6;
} TPacketItemShopData;
#endif

#ifdef ENABLE_CUBE_RENEWAL

enum
{
	CUBE_RENEWAL_SUB_HEADER_OPEN_RECEIVE,
	CUBE_RENEWAL_SUB_HEADER_CLEAR_DATES_RECEIVE,
	CUBE_RENEWAL_SUB_HEADER_DATES_RECEIVE,
	CUBE_RENEWAL_SUB_HEADER_DATES_LOADING,

	CUBE_RENEWAL_SUB_HEADER_MAKE_ITEM,
	CUBE_RENEWAL_SUB_HEADER_CLOSE,
};

typedef struct  packet_send_cube_renewal
{
	BYTE header;
	BYTE subheader;
	DWORD index_item;
	DWORD count_item;
	DWORD index_item_improve;
}TPacketCGCubeRenewalSend;

typedef struct dates_cube_renewal
{
	DWORD npc_vnum;
	DWORD index;
	DWORD	vnum_reward;
	int		count_reward;
	bool 	item_reward_stackable;
	DWORD	vnum_material_1;
	int		count_material_1;
	DWORD	vnum_material_2;
	int		count_material_2;
	DWORD	vnum_material_3;
	int		count_material_3;
	DWORD	vnum_material_4;
	int		count_material_4;
	DWORD	vnum_material_5;
	int		count_material_5;
	DWORD	vnum_material_6;
	int		count_material_6;
	DWORD	vnum_material_7;
	int		count_material_7;
	DWORD	vnum_material_8;
	int		count_material_8;
	DWORD	vnum_material_9;
	int		count_material_9;
	DWORD	vnum_material_10;
	int		count_material_10;
	long long 	gold;
	int 	percent;
	char 	category[100];
}TInfoDateCubeRenewal;

typedef struct packet_receive_cube_renewal
{
	packet_receive_cube_renewal() : header(HEADER_GC_CUBE_RENEWAL)
	{}

	BYTE header;
	BYTE subheader;
	TInfoDateCubeRenewal	date_cube_renewal;
}TPacketGCCubeRenewalReceive;
#endif

#ifdef ENABLE_CHARACTER_CHEST
	#include "../../common/character_chest.h"
	#include "../../common/tables.h"

typedef struct SPacketCGCharacterChest
{
	BYTE	bHeader;
	BYTE	bSubOp;
	DWORD	dwTargetPID;
	WORD	wItemCell;
	char	szPassword[CHARACTER_CHEST_PASSWORD_LEN];
} TPacketCGCharacterChest;

typedef struct SPacketGCCharacterChest
{
	BYTE	bHeader;
	WORD	wSize;
	BYTE	bOp;
	BYTE	bResult;
	DWORD	dwTargetPID;
	BYTE	bCount;
	WORD	wItemCell;
	char	szPackedName[CHARACTER_NAME_MAX_LEN + 1];
	union
	{
		TCharacterChestEntry entries[CHARACTER_CHEST_MAX_LIST];
		BYTE	abPayload[CHARACTER_CHEST_GC_MAX_SIZE];
	};
} TPacketGCCharacterChest;
#endif

#ifdef ENABLE_BULK_POTION_PANEL
enum
{
	BULK_POTION_SLOT_COUNT = 24,
	BULK_POTION_MAX_USE_PER_PACKET = 120,
};
typedef struct SPacketCGBulkPotionUse
{
	BYTE	header;
	DWORD	adwSlotVnum[BULK_POTION_SLOT_COUNT];
} TPacketCGBulkPotionUse;
#endif

#ifdef __GEM_SYSTEM__
enum EGemPacket
{
	GEM_SUBHEADER_GC_LOAD,
	GEM_SUBHEADER_GC_SLOT_COUNT,
	GEM_SUBHEADER_GC_BUYED_SLOT,
	GEM_SUBHEADER_GC_CONVERT_LOAD,
};
typedef struct SPacketGCGem
{
	BYTE		header;
	WORD		size;
	BYTE		sub_header;
} TPacketGCGem;
#endif

#ifdef WJ_NEW_DROP_DIALOG
typedef struct command_item_delete
{
	BYTE	header;
	TItemPos	Cell;
} TPacketCGItemDelete;

typedef struct command_item_sell
{
	BYTE		header;
	TItemPos	Cell;
} TPacketCGItemSell;
#endif

#ifdef ENABLE_GM_PLAYER_PANEL
enum
{
	GM_PLAYER_PANEL_CG_REQUEST_LIST = 0,
	GM_PLAYER_PANEL_CG_WARP = 1,
	GM_PLAYER_PANEL_MAX_ENTRIES = 2000,
	GM_PLAYER_PANEL_CHANNEL_COUNT = 4,
};

typedef struct SGmPlayerPanelEntry
{
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	DWORD	dwPID;
	BYTE	bLevel;
	BYTE	bChannel;
	long	lMapIndex;
} TGmPlayerPanelEntry;

typedef struct SPacketCGGmPlayerPanel
{
	BYTE	bHeader;
	BYTE	bSubHeader;
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketCGGmPlayerPanel;

typedef struct SGmPlayerPanelSummary
{
	WORD	wTotal;
	WORD	awChannel[GM_PLAYER_PANEL_CHANNEL_COUNT];
} TGmPlayerPanelSummary;

typedef struct SPacketGCGmPlayerPanel
{
	BYTE	header;
	WORD	wSize;
} TPacketGCGmPlayerPanel;
#endif

#ifdef ENABLE_GM_ATLAS_PLAYERS
// client Packet.h ile BAYT-BIREBIR ayni olmali (CG 236 / GC 248)
enum
{
	GM_ATLAS_PLAYERS_MAX_ENTRIES	= 1500,		// wSize WORD: 5 + 1500 * 36 = 54005 < 65535
	GM_ATLAS_PLAYERS_MIN_INTERVAL	= 500,		// ms; ayni GM'e iki cevap arasindaki en kisa sure (client 1000 ms'de bir ister)
	GM_ATLAS_PLAYER_FLAG_GM			= (1 << 0),	// listedeki oyuncu GM
};

typedef struct SPacketCGGMAtlasPlayers
{
	BYTE	bHeader;
} TPacketCGGMAtlasPlayers;

typedef struct SGMAtlasPlayerInfo
{
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	int		iX;			// global koordinat (client harita tabanini kendisi cikarir)
	int		iY;
	BYTE	bEmpire;
	BYTE	bLevel;
	BYTE	bFlags;		// GM_ATLAS_PLAYER_FLAG_*
} TGMAtlasPlayerInfo;

typedef struct SPacketGCGMAtlasPlayers
{
	BYTE	bHeader;
	WORD	wSize;		// baslik + wCount * sizeof(TGMAtlasPlayerInfo)
	WORD	wCount;
} TPacketGCGMAtlasPlayers;
#endif

#ifdef METIN35_ADMIN_PANEL
typedef struct SPacketGGAdminPanel
{
	BYTE					byHeader;
} TPacketGGAdminPanel;
#endif

#ifdef ENABLE_GM_ONLY_LOGIN
typedef struct SPacketGGGMOnlyLogin
{
	BYTE					byHeader;
} TPacketGGGMOnlyLogin;
#endif

#ifdef ENABLE_BOT_CONTROL_SOFT_MODE
typedef struct SPacketGGBotControlEnforce
{
	BYTE	byHeader;
	BYTE	byEnforce;
} TPacketGGBotControlEnforce;
#endif

#ifdef ENABLE_CLIENTLESS_HANDSHAKE_TRAP
typedef struct SPacketGGClientlessTrap
{
	BYTE	byHeader;
	BYTE	byEnable;
	BYTE	byEnforce;
} TPacketGGClientlessTrap;
#endif

// bilerek ifdef'siz (bkz. HEADER_GG_PHANTOM_TRAP notu): struct kosulsuz, gonderici/isleyici define'lidir
typedef struct SPacketGGPhantomTrap
{
	BYTE	byHeader;
	BYTE	byEnable;
	BYTE	byEnforce;
} TPacketGGPhantomTrap;

#ifdef ENABLE_BOT_CONTROL
typedef struct SPacketBotControl {
	BYTE	bHeader;
	char	botData[50];
}TPacketGCBotControl;
typedef struct Packet_CGBC {
	BYTE	header;
	char	verifyCode[56];
} TPacketCGBotControl;
#endif

#ifdef ENABLE_GIFT_SEND_SYSTEM
// --- Hediye Gonderme Sistemi wire yapilari ---
// DIKKAT: client src_client/UserInterface/GiftPacket.h ile BAYT BAYT ayni olmali.
#define GIFT_NAME_MAX_LEN			32
#define GIFT_DESC_MAX_LEN			128
#define GIFT_MESSAGE_MAX_LEN		120
#define GIFT_LIST_MAX				120				// tek pakette gonderilebilecek max hediye tanimi
#define GIFT_LIST_GC_MAX_SIZE		32768			// GC katalog payload tavani
#define GIFT_SEND_MAX_COUNT			99				// tek gonderimde max adet
#define GIFT_SEND_COOLTIME_SEC		5				// flood korumasi (sn)
// flag bitleri
#define GIFT_FLAG_PACKAGE			1				// ozel paket gorseli
#define GIFT_FLAG_ANONYMOUS			2				// gonderen adi gizli

typedef struct SGiftItemEntry
{
	WORD	wIndex;								// gift_item.id
	DWORD	dwIconVnum;							// ikon item vnum'u
	DWORD	dwPriceEP;							// birim EP fiyati
	BYTE	bPage;
	BYTE	bSlot;
	char	szName[GIFT_NAME_MAX_LEN + 1];
	char	szDesc[GIFT_DESC_MAX_LEN + 1];
} TGiftItemEntry;

// CG
typedef struct SPacketCGGiftList
{
	BYTE	bHeader;							// HEADER_CG_GIFT_LIST
} TPacketCGGiftList;

typedef struct SPacketCGGiftFind
{
	BYTE	bHeader;							// HEADER_CG_GIFT_FIND
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketCGGiftFind;

typedef struct SPacketCGGiftSend
{
	BYTE	bHeader;							// HEADER_CG_GIFT_SEND
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	WORD	wGiftIndex;
	BYTE	bCount;
	BYTE	bFlags;								// bit0 paket, bit1 anonim
	char	szMessage[GIFT_MESSAGE_MAX_LEN + 1];
} TPacketCGGiftSend;

// GC (katalog: dinamik boyut, wSize surer)
typedef struct SPacketGCGiftList
{
	BYTE	bHeader;							// HEADER_GC_GIFT_LIST
	WORD	wSize;
	BYTE	bCount;
	union
	{
		TGiftItemEntry	entries[GIFT_LIST_MAX];
		BYTE			abPayload[GIFT_LIST_GC_MAX_SIZE];
	};
} TPacketGCGiftList;

typedef struct SPacketGCGiftFindResult
{
	BYTE	bHeader;							// HEADER_GC_GIFT_FIND_RESULT
	BYTE	bResult;							// EGiftFindResult
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
} TPacketGCGiftFindResult;

typedef struct SPacketGCGiftSendResult
{
	BYTE	bHeader;							// HEADER_GC_GIFT_SEND_RESULT
	BYTE	bResult;							// EGiftSendResult
	DWORD	dwNewEP;							// gonderim sonrasi guncel EP
	WORD	wGiftIndex;
	BYTE	bCount;
} TPacketGCGiftSendResult;

typedef struct SPacketGCGiftEP
{
	BYTE	bHeader;							// HEADER_GC_GIFT_EP
	DWORD	dwEP;
} TPacketGCGiftEP;

typedef struct SPacketGCGiftPoint
{
	BYTE	bHeader;							// HEADER_GC_GIFT_POINT
	DWORD	dwPoint;
} TPacketGCGiftPoint;

typedef struct SPacketGCGiftNotify
{
	BYTE	bHeader;							// HEADER_GC_GIFT_NOTIFY (sabit boyut)
	BYTE	bAnonymous;
	DWORD	dwPoint;							// bu hediyeden gelen puan
	DWORD	dwTotalPoint;						// yeni toplam puan
	char	szSenderName[CHARACTER_NAME_MAX_LEN + 1];
	char	szGiftName[GIFT_NAME_MAX_LEN + 1];
	char	szMessage[GIFT_MESSAGE_MAX_LEN + 1];
} TPacketGCGiftNotify;

// --- Hediye Siralamasi (rank) ---
#define GIFT_RANK_MAX				10				// listelenen ilk N oyuncu
#define GIFT_RANK_REQ_COOLTIME_SEC	2				// istek flood korumasi (sn)
// bBoardType degerleri
#define GIFT_RANK_BOARD_SENDER		0				// en cok hediye gonderen (gift_sent_point)
#define GIFT_RANK_BOARD_RECEIVER	1				// en cok hediye alan (gift_point)

typedef struct SGiftRankEntry
{
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	DWORD	dwPoint;
} TGiftRankEntry;

typedef struct SPacketCGGiftRank
{
	BYTE	bHeader;							// HEADER_CG_GIFT_RANK
	BYTE	bBoardType;							// GIFT_RANK_BOARD_*
} TPacketCGGiftRank;

typedef struct SPacketGCGiftRank
{
	BYTE	bHeader;							// HEADER_GC_GIFT_RANK (sabit boyut)
	BYTE	bBoardType;
	BYTE	bCount;								// gecerli entry sayisi (<= GIFT_RANK_MAX)
	DWORD	dwMyRank;							// 0 = siralamada yok ("-")
	DWORD	dwMyPoint;
	TGiftRankEntry	entries[GIFT_RANK_MAX];
} TPacketGCGiftRank;

// GG (server->server; online alici baska core'da ise canli teslimat)
typedef struct SPacketGGGiftNotify
{
	BYTE	bHeader;							// HEADER_GG_GIFT_NOTIFY
	DWORD	dwNotifyId;							// gift_notify.id (teslimatta okunmus isaretlemek icin)
	DWORD	dwTargetPID;						// alici (FindByPID)
	BYTE	bAnonymous;
	DWORD	dwPoint;
	DWORD	dwTotalPoint;
	char	szSenderName[CHARACTER_NAME_MAX_LEN + 1];
	char	szGiftName[GIFT_NAME_MAX_LEN + 1];
	char	szMessage[GIFT_MESSAGE_MAX_LEN + 1];
} TPacketGGGiftNotify;
#endif

#ifdef ENABLE_LUCKY_DRAW
typedef struct SPacketGGLuckyDraw
{
	BYTE	bHeader;							// HEADER_GG_LUCKY_DRAW
	DWORD	bArg;								// 1=baslat 2=katilimci yenile 3=config yenile 4=kazanan yenile 5=kazanan+config yenile
	DWORD	bArg_2;								// baslat icin sure (saniye)
	DWORD	bArg_3;
} TPacketGGLuckyDraw;

typedef struct SPacketGCLuckyDrawInfo
{
	BYTE		bHeader;						// HEADER_GC_LUCKYDRAW_INFO
	uint32_t	joinCount;
	uint32_t	maxJoinCount;
	uint32_t	myJoinCount;
	uint32_t	maxTicketCount;
	int32_t		endTime;						// kalan sure (saniye), 0 = etkinlik kapali
	uint32_t	neededItemVnum[LD_MAX_REQ_ITEMS];
	uint32_t	neededItemCount[LD_MAX_REQ_ITEMS];
	uint64_t	neededYang;
	char		winnerNames[LD_MAX_WINNERS][CHARACTER_NAME_MAX_LEN + 1];
	int32_t		iReward1[LD_MAX_WINNERS];
	int32_t		iReward2[LD_MAX_WINNERS];
	int32_t		iReward3[LD_MAX_WINNERS];
	int32_t		iReward4[LD_MAX_WINNERS];
	int32_t		iReward5[LD_MAX_WINNERS];
	uint32_t	winnerTickets[LD_MAX_WINNERS];	// kazananin bilet sayisi
	char		joinerNames[LD_MAX_JOINER_LIST][CHARACTER_NAME_MAX_LEN + 1];
	uint32_t	joinerTickets[LD_MAX_JOINER_LIST];
} TPacketGCLuckyDrawInfo;
#endif

// WS 1v1 Turnuva P2P paketi - bilerek ifdef'siz (bkz. HEADER_GG_RELOAD_ETC_DROP notu)
typedef struct SPacketGGWSTournament
{
	BYTE		bHeader;						// HEADER_GG_WS_TOURNAMENT
	BYTE		bSubHeader;						// EWSGGSubHeader (ws_tournament.h)
	DWORD		dwPID;
	DWORD		dwAID;
	char		szName[CHARACTER_NAME_MAX_LEN + 1];
	char		szIP[16];						// kayit IP filtresi icin origin IP'si
	BYTE		bLevel;
	BYTE		bJob;
	BYTE		bState;
	BYTE		bMinLevel;
	BYTE		bMaxLevel;
	BYTE		bJobFilter;
	BYTE		bSetCount;
	BYTE		bRegMinutes;
	BYTE		bMatchMinutes;
	int			iValue1;						// genel amac (sonuc kodu / sayi / admin op)
	int			iValue2;						// genel amac (kalan sn / tur / kayit dk)
	long long	llGold;							// ucret / odul (yang)
} TPacketGGWSTournament;

// WS bracket snapshot (GG 48) - bilerek ifdef'siz; host uretir, tum core'lar cache'ler
enum
{
	WS_SYNC_MAX_ENTRIES	= 64,
	WS_SYNC_MAX_MATCHES	= 32,
};

typedef struct SPacketGGWSBracket
{
	BYTE	bHeader;							// HEADER_GG_WS_BRACKET
	BYTE	bState;
	BYTE	bRound;
	BYTE	bEntryCount;
	BYTE	bMatchCount;
	BYTE	bMinLevel;
	BYTE	bMaxLevel;
	BYTE	bJobFilter;
	BYTE	bSetCount;
	BYTE	bMatchMinutes;
	int		iSecondsLeft;
	long long	llFee;
	long long	llPool;
	struct
	{
		DWORD	dwPID;
		char	szName[CHARACTER_NAME_MAX_LEN + 1];
		BYTE	bLevel;
		BYTE	bJob;
		BYTE	bAlive;
	} aEntries[WS_SYNC_MAX_ENTRIES];
	struct
	{
		DWORD	dwPIDA;
		DWORD	dwPIDB;
		char	szNameA[CHARACTER_NAME_MAX_LEN + 1];
		char	szNameB[CHARACTER_NAME_MAX_LEN + 1];
		BYTE	bRound;
		BYTE	bState;
		BYTE	bResult;
	} aMatches[WS_SYNC_MAX_MATCHES];
} TPacketGGWSBracket;

// Kure Avi (GG 51) - bilerek ifdef'siz (WS bracket deseni): master core uretir, tum core'lar cache'ler;
// kayit packet_info.cpp'de kosulsuz, gonderici/isleyici ENABLE_ORB_EVENT'lidir
enum { ORB_EVENT_TOP_COUNT = 10, ORB_EVENT_RANK_COUNT = 100, ORB_EVENT_SUB_SNAPSHOT = 1, ORB_EVENT_SUB_RESULT = 2 };
typedef struct SPacketGGOrbEventTop  { DWORD dwPID; int iScore; char szName[CHARACTER_NAME_MAX_LEN + 1]; } TPacketGGOrbEventTop;	// iScore isaretli (beyaz kure eksi puan)
typedef struct SPacketGGOrbEventRank { DWORD dwPID; int iScore; } TPacketGGOrbEventRank;
typedef struct SPacketGGOrbEvent
{
	BYTE	bHeader;		// HEADER_GG_ORB_EVENT
	BYTE	bSub;			// ORB_EVENT_SUB_*
	DWORD	dwEventID;
	DWORD	dwParticipants;
	BYTE	bTopCount;
	BYTE	bRankCount;
	TPacketGGOrbEventTop	top[ORB_EVENT_TOP_COUNT];
	TPacketGGOrbEventRank	rank[ORB_EVENT_RANK_COUNT];
} TPacketGGOrbEvent;	// 12 + 10*33 + 100*8 = 1142 bayt (sabit boyut; define kapali core'da bile Set kaydi tutar)

#ifdef ENABLE_WS_TOURNAMENT
// client turnuva paneli (CG 235 / GC 247) - client Packet.h ile BAYT-BIREBIR ayni olmali
typedef struct SPacketCGWSTournament
{
	BYTE	bHeader;
	BYTE	bSubHeader;						// 0 = bilgi istegi
} TPacketCGWSTournament;

typedef struct SPacketGCWSTournament
{
	BYTE	bHeader;
	WORD	wSize;							// header + N*entry + M*match toplami
	BYTE	bState;							// 0=yok 1=kayit 2=devam
	BYTE	bRound;
	BYTE	bEntryCount;
	BYTE	bMatchCount;
	BYTE	bMinLevel;
	BYTE	bMaxLevel;
	BYTE	bJobFilter;
	BYTE	bSetCount;
	BYTE	bMatchMinutes;
	BYTE	bMyStatus;						// 0=kayitsiz 1=kayitli 2=elendi 3=aktif mac
	int		iSecondsLeft;
	long long	llFee;
	long long	llPool;
} TPacketGCWSTournament;

typedef struct SWSTournamentEntryInfo
{
	char	szName[CHARACTER_NAME_MAX_LEN + 1];
	BYTE	bLevel;
	BYTE	bJob;
	BYTE	bAlive;
} TWSTournamentEntryInfo;

typedef struct SWSTournamentMatchInfo
{
	char	szNameA[CHARACTER_NAME_MAX_LEN + 1];
	char	szNameB[CHARACTER_NAME_MAX_LEN + 1];
	BYTE	bRound;
	BYTE	bState;							// EWSMatchState
	BYTE	bResult;						// EWSMatchResult
} TWSTournamentMatchInfo;

typedef struct SPacketGCSkillCooldown
{
	BYTE	bHeader;						// HEADER_GC_SKILL_COOLDOWN
	DWORD	dwSkillVnum;
	int		iCooldown;						// ms; 0 = sifirla (client Packet.h ile BAYT-BIREBIR)
} TPacketGCSkillCooldown;
#endif

#pragma pack()
#endif
//archive's 6b9a24beef838d9382c750a6b44ccdb4
