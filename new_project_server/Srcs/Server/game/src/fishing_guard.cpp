#include "stdafx.h"
#include "../../common/CommonDefines.h"

#ifdef ENABLE_FISHING_GUARD

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "../../common/tables.h"
#include "char.h"
#include "desc.h"
#include "locale_service.h"
#include "questmanager.h"
#include "fishing_guard.h"

#include <cerrno>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <string>
#include <unordered_map>

namespace
{
	// ---- ayni noktaya donus ----
	// "Birebir donus": onceki olta noktasina en fazla bu kadar birim (1 birim = 1 cm).
	const int c_iExactDist          = 1;
	// "Uzaklasti": gorev sirasinda noktadan en az bu kadar uzakta kesim yapildi (15 m).
	const int c_iAwayDist           = 1500;
	// Art arda bu kadar birebir donus -> golge (event flag fish_return_streak ile degisir).
	const int c_iDefReturnStreak    = 4;

	// ---- sahte vurus ----
	// Son c_iFakeHistory sahte vurusun en az c_iFakePulledLimit tanesinde cekis -> golge.
	const int c_iFakeHistory        = 6;
	const int c_iFakePulledLimit    = 5;
	// Sahte vuruslu atis yuzdesi (event flag fish_fake_pct ile degisir).
	const int c_iDefFakePct         = 20;

	// ---- golge ceza ----
	const int c_iDefShadowDays      = 7;
	const int c_iMaxShadowDays      = 365;
	// Golgedeki karakter icin her bu kadar vurusta bir SHADOW-ACTIVE satiri.
	const DWORD c_dwShadowLogEvery  = 50;

	// Bellek tavani: haritalar bu kadar kayda ulasirsa bosaltilir (sayaclar sifirdan baslar).
	const size_t c_uMaxEntries      = 20000;

	// Quest flag adlari ("fishguard" quest'i altinda saklanir; oyuncuya gorunmez).
	const std::string c_stFlagShadow("fishguard.shadow");	// 0 yok, 1 kalici, >1 bitis (unix)
	const std::string c_stFlagPend("fishguard.pend");		// 1 = olta noktasi kayitli, donus bekleniyor
	const std::string c_stFlagPX("fishguard.px");
	const std::string c_stFlagPY("fishguard.py");
	const std::string c_stFlagPMap("fishguard.pmap");
	const std::string c_stFlagStreak("fishguard.streak");	// art arda birebir donus sayisi

	struct SFakeStat
	{
		BYTE	bCount;		// kayitli sahte vurus sayisi (en fazla c_iFakeHistory)
		BYTE	bHistory;	// bit gecmisi: 1 = cekti (en yeni = bit 0)

		SFakeStat() : bCount(0), bHistory(0) {}
	};

	std::unordered_map<DWORD, SFakeStat>	s_mapFake;			// PID -> sahte vurus gecmisi
	std::unordered_map<DWORD, DWORD>		s_mapAwayVID;		// PID -> noktadan uzakta kesim yapan instance (VID)
	std::unordered_map<DWORD, DWORD>		s_mapShadowBites;	// PID -> golgede gecen vurus sayisi

	int GetFlag(const char* c_pszName)
	{
		return quest::CQuestManager::instance().GetEventFlag(c_pszName);
	}

	bool IsShadowOff()
	{
		return GetFlag("fish_shadow_off") != 0;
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

		// combo_multihit / pickup_auth_failures ile ayni klasor (locale/germany)
		char szPath[256]{};
		snprintf(szPath, sizeof(szPath), "%s/fishing_guard_%s.log", LocaleService_GetBasePath().c_str(), szDate);

		FILE* fp = fopen(szPath, "a");
		if (!fp)
		{
			sys_err("FISHING_GUARD cannot append %s: %s", szPath, strerror(errno));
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

	void FormatWho(char* szBuf, size_t uSize, LPCHARACTER ch)
	{
		const LPDESC desc = ch->GetDesc();

		snprintf(szBuf, uSize,
			"aid=%u pid=%u login=%s player=%s ip=%s gm=%d level=%d map=%ld pos=(%ld,%ld)",
			desc ? static_cast<unsigned int>(desc->GetAccountTable().id) : 0u,
			static_cast<unsigned int>(ch->GetPlayerID()),
			desc ? desc->GetAccountTable().login : "-",
			ch->GetName(),
			desc ? desc->GetHostName() : "-",
			ch->GetGMLevel() > GM_PLAYER ? 1 : 0, ch->GetLevel(),
			static_cast<long>(ch->GetMapIndex()), static_cast<long>(ch->GetX()), static_cast<long>(ch->GetY()));
	}

	template <typename TMap>
	void LimitMap(TMap& rMap)
	{
		if (rMap.size() > c_uMaxEntries)
			rMap.clear();
	}

	int CountBits(BYTE bValue)
	{
		int iCount = 0;
		for (; bValue; bValue >>= 1)
			iCount += (bValue & 1);
		return iCount;
	}

	// Golge cezayi verir / uzatir. Oyuncuya HICBIR sey gonderilmez.
	void ApplyShadow(LPCHARACTER ch, const char* c_pszReason)
	{
		char szWho[512];
		FormatWho(szWho, sizeof(szWho), ch);

		if (IsShadowOff())
		{
			WriteLog("SHADOW-SKIP   %s reason=%s (fish_shadow_off acik: yalniz log)", szWho, c_pszReason);
			return;
		}

		const time_t tNow = get_global_time();
		const int iCur = ch->GetQuestFlag(c_stFlagShadow);

		if (iCur == 1)
		{
			WriteLog("SHADOW-RENEW  %s reason=%s until=kalici", szWho, c_pszReason);
			return;
		}

		int iDays = GetFlag("fish_shadow_days");
		if (iDays <= 0)
			iDays = c_iDefShadowDays;
		if (iDays > c_iMaxShadowDays)
			iDays = c_iMaxShadowDays;

		const time_t tUntil = tNow + static_cast<time_t>(iDays) * 86400;
		ch->SetQuestFlag(c_stFlagShadow, static_cast<int>(tUntil));

		char szUntil[32] = "?";
		struct tm tmUntil{};
#if defined(_WIN32)
		if (localtime_s(&tmUntil, &tUntil) == 0)
#else
		if (localtime_r(&tUntil, &tmUntil))
#endif
			strftime(szUntil, sizeof(szUntil), "%Y-%m-%d %H:%M", &tmUntil);

		WriteLog("%s %s reason=%s days=%d until=%s",
			static_cast<time_t>(iCur) > tNow ? "SHADOW-RENEW " : "SHADOW-SET   ",
			szWho, c_pszReason, iDays, szUntil);
	}
}

// ---------------------------------------------------------------------------------------------
// Golge ceza
// ---------------------------------------------------------------------------------------------

bool FishGuard_IsShadowed(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return false;

	const int iShadow = ch->GetQuestFlag(c_stFlagShadow);
	if (iShadow == 0)
		return false;

	if (IsShadowOff())
		return false;

	return iShadow == 1 || static_cast<time_t>(iShadow) > get_global_time();
}

void FishGuard_OnShadowBite(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	LimitMap(s_mapShadowBites);

	const DWORD dwBites = ++s_mapShadowBites[ch->GetPlayerID()];
	if (dwBites % c_dwShadowLogEvery != 0)
		return;

	char szWho[512];
	FormatWho(szWho, sizeof(szWho), ch);
	WriteLog("SHADOW-ACTIVE %s shadow_bites=%u (golgede balik tutmaya devam ediyor)", szWho, dwBites);
}

// ---------------------------------------------------------------------------------------------
// Sahte vurus
// ---------------------------------------------------------------------------------------------

bool FishGuard_RollFakeBite()
{
	int iPct = GetFlag("fish_fake_pct");
	if (iPct < 0)
		return false;
	if (iPct == 0)
		iPct = c_iDefFakePct;
	if (iPct > 100)
		iPct = 100;

	return number(1, 100) <= iPct;
}

void FishGuard_OnFakeResolved(LPCHARACTER ch, bool bPulled, DWORD dwSinceMs)
{
	if (!ch || !ch->IsPC())
		return;

	LimitMap(s_mapFake);

	SFakeStat& rStat = s_mapFake[ch->GetPlayerID()];

	const BYTE bMask = static_cast<BYTE>((1 << c_iFakeHistory) - 1);
	rStat.bHistory = static_cast<BYTE>(((rStat.bHistory << 1) | (bPulled ? 1 : 0)) & bMask);
	if (rStat.bCount < c_iFakeHistory)
		++rStat.bCount;

	if (!bPulled)
		return;

	const int iPulled = CountBits(rStat.bHistory);

	char szWho[512];
	FormatWho(szWho, sizeof(szWho), ch);
	WriteLog("FAKE-PULL     %s since_ms=%u pulled=%d/%d (golge esigi %d/%d)",
		szWho, dwSinceMs, iPulled, static_cast<int>(rStat.bCount), c_iFakePulledLimit, c_iFakeHistory);

	if (rStat.bCount >= c_iFakeHistory && iPulled >= c_iFakePulledLimit)
	{
		char szReason[64];
		snprintf(szReason, sizeof(szReason), "sahte-vurus(%d/%d)", iPulled, static_cast<int>(rStat.bCount));

		// Gecmis sifirlanir: bot devam ederse yeni 6 sahte vurustan sonra golge uzatilir.
		rStat = SFakeStat();

		ApplyShadow(ch, szReason);
	}
}

// ---------------------------------------------------------------------------------------------
// Ayni noktaya donus
// ---------------------------------------------------------------------------------------------

void FishGuard_OnKillQuestAssigned(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	ch->SetQuestFlag(c_stFlagPX, static_cast<int>(ch->GetX()));
	ch->SetQuestFlag(c_stFlagPY, static_cast<int>(ch->GetY()));
	ch->SetQuestFlag(c_stFlagPMap, static_cast<int>(ch->GetMapIndex()));
	ch->SetQuestFlag(c_stFlagPend, 1);

	s_mapAwayVID.erase(ch->GetPlayerID());
}

void FishGuard_OnKill(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	// Kesim yolu sicaktir: bekleyen donus kaydi olmayan oyuncu tek flag okumasiyla cikar.
	if (ch->GetQuestFlag(c_stFlagPend) != 1)
		return;

	const DWORD dwPID = ch->GetPlayerID();
	const DWORD dwVID = ch->GetVID();

	const auto it = s_mapAwayVID.find(dwPID);
	if (it != s_mapAwayVID.end() && it->second == dwVID)
		return;		// bu instance icin zaten kayitli

	const int iPX = ch->GetQuestFlag(c_stFlagPX);
	const int iPY = ch->GetQuestFlag(c_stFlagPY);
	const int iPMap = ch->GetQuestFlag(c_stFlagPMap);

	if (static_cast<int>(ch->GetMapIndex()) != iPMap)
		return;		// baska harita: donus zaten isinlanmayla olur, kanit sayilmaz

	if (DISTANCE_APPROX(static_cast<int>(ch->GetX()) - iPX, static_cast<int>(ch->GetY()) - iPY) < c_iAwayDist)
		return;

	LimitMap(s_mapAwayVID);
	s_mapAwayVID[dwPID] = dwVID;
}

void FishGuard_OnCast(LPCHARACTER ch)
{
	if (!ch || !ch->IsPC())
		return;

	if (ch->GetQuestFlag(c_stFlagPend) != 1)
		return;

	// Buraya yalniz mob gorevi BITTIKTEN sonraki ilk basarili olta atisinda gelinir
	// (gorev surerken char.cpp fishing() daha once doner).
	const int iPX = ch->GetQuestFlag(c_stFlagPX);
	const int iPY = ch->GetQuestFlag(c_stFlagPY);
	const int iPMap = ch->GetQuestFlag(c_stFlagPMap);

	ch->SetQuestFlag(c_stFlagPend, 0);
	ch->SetQuestFlag(c_stFlagPX, 0);
	ch->SetQuestFlag(c_stFlagPY, 0);
	ch->SetQuestFlag(c_stFlagPMap, 0);

	const DWORD dwPID = ch->GetPlayerID();

	bool bWalkedBack = false;
	{
		const auto it = s_mapAwayVID.find(dwPID);
		if (it != s_mapAwayVID.end())
		{
			// Ayni instance: uzaktaki kesimden beri isinlanma / relog yok, yani geri YURUDU.
			bWalkedBack = (it->second == static_cast<DWORD>(ch->GetVID()));
			s_mapAwayVID.erase(it);
		}
	}

	const bool bSameMap = (static_cast<int>(ch->GetMapIndex()) == iPMap);
	const int iDist = bSameMap
		? DISTANCE_APPROX(static_cast<int>(ch->GetX()) - iPX, static_cast<int>(ch->GetY()) - iPY)
		: -1;

	int iNeed = GetFlag("fish_return_streak");
	if (iNeed <= 0)
		iNeed = c_iDefReturnStreak;

	char szWho[512];
	FormatWho(szWho, sizeof(szWho), ch);

	if (!bSameMap || !bWalkedBack)
	{
		// Kanit yok: noktadan uzaklasmadi ya da isinlanarak / relog ile dondu. Seri bozulmaz.
		WriteLog("RETURN        %s result=SKIP(%s) prev=(%d,%d) dist=%d streak=%d/%d",
			szWho, !bSameMap ? "baska-harita" : "uzaklasmadi-veya-isinlandi",
			iPX, iPY, iDist, ch->GetQuestFlag(c_stFlagStreak), iNeed);
		return;
	}

	const bool bExact = (iDist <= c_iExactDist);
	const int iStreak = bExact ? ch->GetQuestFlag(c_stFlagStreak) + 1 : 0;

	WriteLog("RETURN        %s result=%s prev=(%d,%d) dist=%d streak=%d/%d",
		szWho, bExact ? "EXACT" : "DIFF", iPX, iPY, iDist, iStreak, iNeed);

	if (bExact && iStreak >= iNeed)
	{
		char szReason[64];
		snprintf(szReason, sizeof(szReason), "ayni-nokta(%d-ust-uste)", iStreak);

		// Seri sifirlanir: bot devam ederse yeni seriden sonra golge uzatilir.
		ch->SetQuestFlag(c_stFlagStreak, 0);
		ApplyShadow(ch, szReason);
		return;
	}

	ch->SetQuestFlag(c_stFlagStreak, iStreak);
}

#endif // ENABLE_FISHING_GUARD
