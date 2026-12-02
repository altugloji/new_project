#include "stdafx.h"
#include "../../common/CommonDefines.h"

#ifdef ENABLE_COMBO_MULTIHIT_DETECT

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "../../common/tables.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "item.h"
#include "db.h"
#include "locale_service.h"
#include "questmanager.h"
#include "combo_multihit.h"

#include <cerrno>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <unordered_map>

namespace
{
	// Degerlendirme: ayni hedefe bu kadar kombo boyunca vurulmussa oran hesaplanir.
	const DWORD c_dwEvalCombos       = 20;
	// Ihlal esigi: vurus / kombo >= 1.5 (gercek client 1.0, bot 2.0). Tamsayi: vurus*2 >= kombo*3.
	const DWORD c_dwRatioNum         = 3;
	const DWORD c_dwRatioDen         = 2;
	// Hedefe bu kadar kombo boyunca hic vurulmadiysa takip sifirlanir (hedef degisti / ara verdi).
	const DWORD c_dwGapCombos        = 3;
	// Oyuncu basina ayni anda takip edilen hedef sayisi (metin + cevredeki yaratiklar).
	const int   c_iMaxTracks         = 8;

	// Ban: c_iBanWindowSec icinde c_iBanStrikes ihlal.
	const int   c_iBanStrikes        = 3;
	const int   c_iBanWindowSec      = 600;
	// Emniyet valfi: kural beklenmedik bir silah/komboda yanlis tetiklenirse kitlesel bani keser.
	const int   c_iMaxBansPerHour    = 20;

	// NOTE satiri (esik alti ama ayni komboda cift vurus gorulen degerlendirme): oyuncu basina seyrek.
	const DWORD c_dwNoteMinDupCombos = 3;
	const DWORD c_dwNoteIntervalMs   = 60000;

	// Bellek temizligi: bu kadar sessiz kalan oyuncu kaydi silinir.
	const DWORD c_dwStateTtlMs       = 600000;
	const DWORD c_dwSweepIntervalMs  = 60000;

	struct STrack
	{
		DWORD	dwVID;				// 0 = bos
		DWORD	dwRace;
		BYTE	bCharType;
		DWORD	dwFirstCombo;		// takibin basladigi kombo no
		DWORD	dwLastCombo;		// hedefe son vurulan kombo no
		DWORD	dwHits;				// takip boyunca toplam normal vurus
		DWORD	dwHitsThisCombo;	// icinde bulunulan kombo penceresindeki vurus
		DWORD	dwMaxHitsInCombo;
		DWORD	dwDupCombos;		// ayni hedefe 2+ vurus gelen pencere sayisi
		DWORD	dwLastHitMs;
		DWORD	dwMinGapMs;			// ayni hedefe iki vurus arasi en kisa sure
		bool	bRiding;			// takip boyunca HER vurusta binekte miydi
	};

	struct SPlayerState
	{
		DWORD	dwComboNo;
		DWORD	dwLastSeenMs;
		DWORD	dwLastNoteMs;
		STrack	aTracks[c_iMaxTracks];

		DWORD	adwStrikeSec[c_iBanStrikes];	// son ihlallerin zamani (halka)
		bool	abStrikeRiding[c_iBanStrikes];
		int		iStrikePos;
		DWORD	dwTotalStrikes;
		bool	bBlocked;						// ban uygulandi (tekrar deneme yok)

		SPlayerState()
			: dwComboNo(0), dwLastSeenMs(0), dwLastNoteMs(0), iStrikePos(0), dwTotalStrikes(0), bBlocked(false)
		{
			memset(aTracks, 0, sizeof(aTracks));
			memset(adwStrikeSec, 0, sizeof(adwStrikeSec));
			memset(abStrikeRiding, 0, sizeof(abStrikeRiding));
		}
	};

	std::unordered_map<DWORD, SPlayerState> s_mapState;	// PID -> durum
	DWORD s_dwLastSweepMs       = 0;
	DWORD s_dwBanWindowStartSec = 0;
	int   s_iBansInWindow       = 0;

	// Event flag'ler saniyede bir okunur (saldiri paketi sicak yolunda map aramasi yapilmasin).
	int s_iModeFlag = 0;	// combo_multihit
	int s_iBanFlag  = 0;	// combo_multihit_ban
	int s_iAllJobs  = 0;	// combo_multihit_all_jobs

	bool IsEnabled()
	{
		static DWORD s_dwNextReadMs = 0;

		const DWORD dwNow = get_dword_time();
		if (dwNow >= s_dwNextReadMs || s_dwNextReadMs - dwNow > 5000)	// ikinci kosul: dword-time sarmasi
		{
			s_dwNextReadMs = dwNow + 1000;
			s_iModeFlag = quest::CQuestManager::instance().GetEventFlag("combo_multihit");
			s_iBanFlag  = quest::CQuestManager::instance().GetEventFlag("combo_multihit_ban");
			s_iAllJobs  = quest::CQuestManager::instance().GetEventFlag("combo_multihit_all_jobs");
		}

		return s_iModeFlag != 0;
	}

	// Sinif filtresi (2026-11-25, kullanici karari): bilinen clientless bot YALNIZ savasci
	// karakter oynatiyor -> varsayilan olarak yalniz JOB_WARRIOR izlenir. Boylece tek harekette
	// cift vurabilen silahlar (hancer/pence vb.) ve olculmemis siniflar kapsam disi kalir.
	// Bot baska sinif eklerse: /eventflag combo_multihit_all_jobs 1 (rebuild gerekmez).
	bool IsTrackedJob(LPCHARACTER ch)
	{
		return s_iAllJobs != 0 || ch->GetJob() == JOB_WARRIOR;
	}

	void WriteLog(const char* c_pszFormat, ...)
	{
		const time_t now = time(nullptr);
		struct tm localTime{};
#if defined(_WIN32)
		if (localtime_s(&localTime, &now) != 0)
			return;
#else
		if (!localtime_r(&now, &localTime))
			return;
#endif

		char szTime[32]{};
		char szDate[16]{};
		strftime(szTime, sizeof(szTime), "%Y-%m-%d %H:%M:%S", &localTime);
		strftime(szDate, sizeof(szDate), "%Y%m%d", &localTime);

		// pickup_auth_failures_YYYYMMDD.log ile ayni klasor (sunucunun gordugu locale yolu)
		char szPath[256]{};
		snprintf(szPath, sizeof(szPath), "%s/combo_multihit_%s.log", LocaleService_GetBasePath().c_str(), szDate);

		FILE* fp = fopen(szPath, "a");
		if (!fp)
		{
			sys_err("COMBO_MULTIHIT cannot append %s: %s", szPath, strerror(errno));
			return;
		}

		fprintf(fp, "[%s] ", szTime);

		va_list args;
		va_start(args, c_pszFormat);
		vfprintf(fp, c_pszFormat, args);
		va_end(args);

		fprintf(fp, "\n");
		fclose(fp);
	}

	// phantom_metin_trap.cpp / item_pickup_auth.cpp ile ayni sertlestirilmis account BLOCK.
	bool BlockAccount(LPCHARACTER ch)
	{
		if (!ch || !ch->GetDesc())
			return false;

		const LPDESC desc = ch->GetDesc();
		const char* login = desc->GetAccountTable().login;
		const size_t loginLength = strnlen(login, LOGIN_MAX_LEN);
		if (loginLength == 0)
		{
			sys_err("COMBO_MULTIHIT_ACCOUNT_BLOCK missing login aid=%u player=%s ip=%s",
				desc->GetAccountTable().id, ch->GetName(), desc->GetHostName());
			return false;
		}

		char escapedLogin[LOGIN_MAX_LEN * 2 + 1]{};
		DBManager::instance().EscapeString(escapedLogin, sizeof(escapedLogin), login, loginLength);

		const auto result = DBManager::instance().DirectQuery(
			"UPDATE account.account SET status = 'BLOCK' WHERE login = '%s'",
			escapedLogin);

		if (!result || result->uiSQLErrno != 0 || !result->Get() ||
			result->Get()->uiAffectedRows == static_cast<std::uint32_t>(-1))
		{
			sys_err("COMBO_MULTIHIT_ACCOUNT_BLOCK failed login=%s aid=%u player=%s ip=%s sql_errno=%u",
				login, desc->GetAccountTable().id, ch->GetName(), desc->GetHostName(),
				result ? result->uiSQLErrno : 0U);
			return false;
		}

		sys_err("COMBO_MULTIHIT_ACCOUNT_BLOCK applied login=%s aid=%u player=%s ip=%s affected_rows=%u",
			login, desc->GetAccountTable().id, ch->GetName(), desc->GetHostName(),
			static_cast<unsigned int>(result->Get()->uiAffectedRows));
		return true;
	}

	void SweepStates(DWORD dwNowMs)
	{
		std::unordered_map<DWORD, SPlayerState>::iterator it = s_mapState.begin();
		while (it != s_mapState.end())
		{
			if (dwNowMs - it->second.dwLastSeenMs > c_dwStateTtlMs)
				it = s_mapState.erase(it);
			else
				++it;
		}
	}

	// Oyuncunun kimlik + durum alanlari (her log satirinin ortak govdesi).
	int FormatWho(char* szBuf, size_t uSize, LPCHARACTER ch)
	{
		const LPDESC desc = ch->GetDesc();
		const LPITEM pkWeapon = ch->GetWear(WEAR_WEAPON);

		return snprintf(szBuf, uSize,
			"core=%s channel=%u aid=%u pid=%u login=%s player=%s ip=%s gm=%d level=%d job=%d weapon=%d weapon_vnum=%u riding=%d mount=%u att_speed=%d map=%ld pos=(%ld,%ld)",
			g_stHostname.c_str(), static_cast<unsigned int>(g_bChannel),
			desc->GetAccountTable().id, ch->GetPlayerID(), desc->GetAccountTable().login, ch->GetName(), desc->GetHostName(),
			ch->GetGMLevel() > GM_PLAYER ? 1 : 0, ch->GetLevel(), static_cast<int>(ch->GetJob()),
			pkWeapon ? static_cast<int>(pkWeapon->GetSubType()) : -1, pkWeapon ? pkWeapon->GetVnum() : 0,
			ch->IsRiding() ? 1 : 0, ch->GetMountVnum(), ch->GetLimitPoint(POINT_ATT_SPEED),
			ch->GetMapIndex(), ch->GetX(), ch->GetY());
	}

	// Ihlal kaydedildikten sonra ban kararini verir. Geri donus: log satirinin "action" alani.
	const char* DecideBan(LPCHARACTER ch, SPlayerState& rState, bool bStrikeRiding)
	{
		const DWORD dwNowSec = static_cast<DWORD>(get_global_time());

		rState.adwStrikeSec[rState.iStrikePos] = dwNowSec;
		rState.abStrikeRiding[rState.iStrikePos] = bStrikeRiding;
		rState.iStrikePos = (rState.iStrikePos + 1) % c_iBanStrikes;
		++rState.dwTotalStrikes;

		if (s_iBanFlag == 0)
			return "LOG";

		if (rState.bBlocked)
			return "LOG(zaten-banli)";

		// Pencere icindeki, ban moduna uyan ihlalleri say (mod 1: yalniz binekteyken olanlar)
		int iCounted = 0;
		for (int i = 0; i < c_iBanStrikes; ++i)
		{
			if (rState.adwStrikeSec[i] == 0 || dwNowSec - rState.adwStrikeSec[i] > static_cast<DWORD>(c_iBanWindowSec))
				continue;
			if (s_iBanFlag == 1 && !rState.abStrikeRiding[i])
				continue;
			++iCounted;
		}

		if (iCounted < c_iBanStrikes)
			return (s_iBanFlag == 1 && !bStrikeRiding) ? "LOG(yaya-ban-kapsami-disi)" : "LOG(esik-bekleniyor)";

		if (ch->GetGMLevel() > GM_PLAYER)
			return "BLOCK-SKIP(GM)";

		if (dwNowSec - s_dwBanWindowStartSec >= 3600)
		{
			s_dwBanWindowStartSec = dwNowSec;
			s_iBansInWindow = 0;
		}

		if (s_iBansInWindow >= c_iMaxBansPerHour)
		{
			sys_err("COMBO_MULTIHIT: ban tavani (%d/saat) doldu, ban ATLANDI pid=%u player=%s",
				c_iMaxBansPerHour, ch->GetPlayerID(), ch->GetName());
			return "BLOCK-SKIP(saatlik-tavan)";
		}

		++s_iBansInWindow;
		rState.bBlocked = true;

		const bool bBlocked = BlockAccount(ch);

		// Paket isleyicisinin ortasindayiz: baglanti hemen degil, kisa gecikmeyle kapatilir.
		if (ch->GetDesc())
			ch->GetDesc()->DelayedDisconnect(number(1, 3));

		return bBlocked ? "BLOCK" : "BLOCK-SKIP(SQL-hata)";
	}

	// Bir hedef takibini degerlendirir (kombo penceresi sinirinda cagrilir).
	void EvaluateTrack(LPCHARACTER ch, SPlayerState& rState, STrack& rTrack, DWORD dwNowMs)
	{
		const DWORD dwSpan = rState.dwComboNo - rTrack.dwFirstCombo + 1;

		// Oran tek basina yetmez: canli logda (2026-11-25) 19 kombo x 1 vurus + TEK komboda 16-106 vurus
		// goruldu (kombo paketi gelmeden vurus akmis: lag / reddedilen MOVE). Bot ise kombolarin
		// neredeyse hepsinde cift vurur (dup_combos 16-20/20). Bu yuzden kombolarin en az yarisi
		// cift vuruslu olmali; tek patlama NOTE olarak loglanir, ihlal sayilmaz.
		const bool bRatio = (rTrack.dwHits * c_dwRatioDen >= dwSpan * c_dwRatioNum);
		const bool bStrike = bRatio && (rTrack.dwDupCombos * 2 >= dwSpan);
		const bool bNote = !bStrike && (bRatio || rTrack.dwDupCombos >= c_dwNoteMinDupCombos) &&
			(dwNowMs - rState.dwLastNoteMs >= c_dwNoteIntervalMs || rState.dwLastNoteMs == 0);

		if (!bStrike && !bNote)
			return;

		if (!ch->GetDesc())
			return;

		char szWho[640];
		FormatWho(szWho, sizeof(szWho), ch);

		const unsigned int uRatioX100 = static_cast<unsigned int>((rTrack.dwHits * 100) / dwSpan);

		if (bStrike)
		{
			const char* c_pszAction = DecideBan(ch, rState, rTrack.bRiding);

			WriteLog("STRIKE action=%s ban_mode=%d strikes_total=%u %s victim_vid=%u victim_race=%u victim_type=%d "
				"combos=%u hits=%u ratio=%u.%02u dup_combos=%u max_hits_in_combo=%u min_gap_ms=%u riding_all=%d",
				c_pszAction, s_iBanFlag, rState.dwTotalStrikes, szWho,
				rTrack.dwVID, rTrack.dwRace, static_cast<int>(rTrack.bCharType),
				dwSpan, rTrack.dwHits, uRatioX100 / 100, uRatioX100 % 100,
				rTrack.dwDupCombos, rTrack.dwMaxHitsInCombo, rTrack.dwMinGapMs, rTrack.bRiding ? 1 : 0);

			if (!strncmp(c_pszAction, "BLOCK", 5))
				WriteLog("%s %s strikes_total=%u", c_pszAction, szWho, rState.dwTotalStrikes);
		}
		else
		{
			rState.dwLastNoteMs = dwNowMs;

			WriteLog("NOTE   %s victim_vid=%u victim_race=%u victim_type=%d "
				"combos=%u hits=%u ratio=%u.%02u dup_combos=%u max_hits_in_combo=%u min_gap_ms=%u riding_all=%d",
				szWho, rTrack.dwVID, rTrack.dwRace, static_cast<int>(rTrack.bCharType),
				dwSpan, rTrack.dwHits, uRatioX100 / 100, uRatioX100 % 100,
				rTrack.dwDupCombos, rTrack.dwMaxHitsInCombo, rTrack.dwMinGapMs, rTrack.bRiding ? 1 : 0);
		}
	}
}

void ComboMultiHit_OnCombo(LPCHARACTER ch)
{
	if (!IsEnabled())
		return;

	if (!ch || !ch->IsPC() || !ch->GetDesc())
		return;

	if (!IsTrackedJob(ch))
		return;

	const DWORD dwNowMs = get_dword_time();

	if (dwNowMs - s_dwLastSweepMs >= c_dwSweepIntervalMs)
	{
		s_dwLastSweepMs = dwNowMs;
		SweepStates(dwNowMs);
	}

	SPlayerState& rState = s_mapState[ch->GetPlayerID()];
	rState.dwLastSeenMs = dwNowMs;

	// Biten kombo penceresini kapat: pencere sayaclarini isle, dolan takipleri degerlendir.
	for (int i = 0; i < c_iMaxTracks; ++i)
	{
		STrack& rTrack = rState.aTracks[i];
		if (rTrack.dwVID == 0)
			continue;

		if (rTrack.dwHitsThisCombo >= 2)
			++rTrack.dwDupCombos;
		if (rTrack.dwHitsThisCombo > rTrack.dwMaxHitsInCombo)
			rTrack.dwMaxHitsInCombo = rTrack.dwHitsThisCombo;
		rTrack.dwHitsThisCombo = 0;

		// hedefe bir suredir vurulmuyor: takip biter (eksik veriyle degerlendirme yapilmaz)
		if (rState.dwComboNo - rTrack.dwLastCombo > c_dwGapCombos)
		{
			rTrack.dwVID = 0;
			continue;
		}

		if (rState.dwComboNo - rTrack.dwFirstCombo + 1 >= c_dwEvalCombos)
		{
			EvaluateTrack(ch, rState, rTrack, dwNowMs);
			rTrack.dwVID = 0;	// yeni takip, hedefe bir sonraki vurusta sifirdan baslar
		}
	}

	++rState.dwComboNo;
}

void ComboMultiHit_OnAttack(LPCHARACTER ch, LPCHARACTER victim)
{
	if (!IsEnabled())
		return;

	if (!ch || !victim || !ch->IsPC() || !ch->GetDesc())
		return;

	if (!IsTrackedJob(ch))
		return;

	const DWORD dwNowMs = get_dword_time();

	SPlayerState& rState = s_mapState[ch->GetPlayerID()];
	rState.dwLastSeenMs = dwNowMs;

	// Henuz hic kombo paketi gelmediyse pencere yok: sayma.
	if (rState.dwComboNo == 0)
		return;

	const DWORD dwVID = victim->GetVID();
	const bool bRiding = ch->IsRiding();

	STrack* pTrack = NULL;
	STrack* pFree = NULL;
	STrack* pOldest = &rState.aTracks[0];

	for (int i = 0; i < c_iMaxTracks; ++i)
	{
		STrack& rTrack = rState.aTracks[i];

		if (rTrack.dwVID == dwVID)
		{
			pTrack = &rTrack;
			break;
		}

		if (rTrack.dwVID == 0)
		{
			if (!pFree)
				pFree = &rTrack;
		}
		else if (rTrack.dwLastCombo < pOldest->dwLastCombo || pOldest->dwVID == 0)
			pOldest = &rTrack;
	}

	if (!pTrack)
	{
		// bos yuva yoksa en uzun suredir vurulmayan hedefin takibi dusurulur
		pTrack = pFree ? pFree : pOldest;

		memset(pTrack, 0, sizeof(*pTrack));
		pTrack->dwVID = dwVID;
		pTrack->dwRace = victim->GetRaceNum();
		pTrack->bCharType = victim->GetCharType();
		pTrack->dwFirstCombo = rState.dwComboNo;
		pTrack->bRiding = true;
	}

	if (pTrack->dwLastHitMs != 0)
	{
		const DWORD dwGap = dwNowMs - pTrack->dwLastHitMs;
		if (pTrack->dwMinGapMs == 0 || dwGap < pTrack->dwMinGapMs)
			pTrack->dwMinGapMs = dwGap;
	}

	pTrack->dwLastHitMs = dwNowMs;
	pTrack->dwLastCombo = rState.dwComboNo;
	++pTrack->dwHits;
	++pTrack->dwHitsThisCombo;

	if (!bRiding)
		pTrack->bRiding = false;
}

#endif // ENABLE_COMBO_MULTIHIT_DETECT
