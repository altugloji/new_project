#include "stdafx.h"
#include "../../common/CommonDefines.h"

#ifdef ENABLE_QUICKSELL_DRIP_DETECT

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "../../common/tables.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "event.h"
#include "locale_service.h"
#include "questmanager.h"
#include "quicksell_drip.h"

#include <algorithm>
#include <cerrno>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <unordered_map>

namespace
{
	// --- CORE BEGIN (oyun tiplerine bagimli degil; ayri derlenip sinanabilir) ---

	// Ayni onaydan cikan paketler ayni anda gelir: bundan kisa aralik = ayni islem.
	const DWORD c_dwBurstGapMs  = 250;
	// Art arda tekli islemler arasi bu sureyi asarsa seri biter.
	const DWORD c_dwRunGapMs    = 5000;
	// "Hizli aralik" siniri (RUN satirindaki fast_gaps sayimi).
	const DWORD c_dwFastGapMs   = 3000;
	// Ortanca icin saklanan aralik sayisi (fazlasi min/max/fast sayimina girer, ortancaya girmez).
	const int   c_iMaxGaps      = 64;

	struct SState
	{
		// kimlik: son paketteki degerler (seri kapanirken karakter cikmis olabilir)
		DWORD	dwAID;
		char	szLogin[32];
		char	szName[32];
		char	szIP[64];
		int		iLevel;
		int		iJob;
		bool	bGM;
		long	lMapIndex;
		long	lX, lY;

		// acik islem (ayni anda gelen paket grubu)
		bool	bOpOpen;
		DWORD	dwOpFirstMs;
		DWORD	dwOpLastMs;
		int		iOpPackets;
		int		iOpSell, iOpDelete, iOpOk;
		bool	bOpCombat, bOpRiding;

		// seri (art arda tekli islemler)
		int		iRunOps;
		DWORD	dwRunFirstMs;
		DWORD	dwRunLastMs;
		int		iRunSell, iRunDelete, iRunOk, iRunCombat, iRunRiding;
		int		iRunGapTotal;		// serideki aralik sayisi (iRunOps - 1)
		int		iRunFastGaps;
		DWORD	dwRunGapMin, dwRunGapMax;
		DWORD	adwRunGaps[c_iMaxGaps];
		int		iRunGapStored;

		// oturum toplami
		DWORD	dwSingles;
		DWORD	dwBursts;
		DWORD	dwBurstItems;
		DWORD	dwRunsLogged;
		int		iMaxRunOps;
		DWORD	dwFirstSeenMs;
		DWORD	dwLastSeenMs;

		SState() { memset(this, 0, sizeof(*this)); }
	};

	int s_iMinRunOps = 8;	// quicksell_drip_min (IsEnabled gunceller)

	// Seri loglanacak kadar uzunsa cagrilir (asagida tanimli).
	void EmitRun(DWORD dwPID, const SState& r, DWORD dwGapMed);

	DWORD MedianGap(const SState& r)
	{
		if (r.iRunGapStored <= 0)
			return 0;

		DWORD adw[c_iMaxGaps];
		memcpy(adw, r.adwRunGaps, sizeof(DWORD) * r.iRunGapStored);
		std::sort(adw, adw + r.iRunGapStored);
		return adw[r.iRunGapStored / 2];
	}

	// Acik seriyi bitirir; yeterince uzunsa loglar.
	void EndRun(DWORD dwPID, SState& r)
	{
		if (r.iRunOps >= s_iMinRunOps)
		{
			EmitRun(dwPID, r, MedianGap(r));
			++r.dwRunsLogged;
		}

		r.iRunOps = 0;
		r.dwRunFirstMs = r.dwRunLastMs = 0;
		r.iRunSell = r.iRunDelete = r.iRunOk = r.iRunCombat = r.iRunRiding = 0;
		r.iRunGapTotal = r.iRunFastGaps = r.iRunGapStored = 0;
		r.dwRunGapMin = r.dwRunGapMax = 0;
	}

	// Acik islemi kapatir: tekli ise seriye ekler, toplu ise seriyi keser.
	void CloseOp(DWORD dwPID, SState& r)
	{
		if (!r.bOpOpen)
			return;

		r.bOpOpen = false;

		if (r.iOpPackets >= 2)
		{
			// toplu islem = gercek pencerenin davranisi
			EndRun(dwPID, r);
			++r.dwBursts;
			r.dwBurstItems += static_cast<DWORD>(r.iOpPackets);
			return;
		}

		++r.dwSingles;

		if (r.iRunOps > 0 && r.dwOpFirstMs - r.dwRunLastMs > c_dwRunGapMs)
			EndRun(dwPID, r);

		if (r.iRunOps == 0)
		{
			r.dwRunFirstMs = r.dwOpFirstMs;
		}
		else
		{
			const DWORD dwGap = r.dwOpFirstMs - r.dwRunLastMs;

			if (r.iRunGapTotal == 0 || dwGap < r.dwRunGapMin)
				r.dwRunGapMin = dwGap;
			if (dwGap > r.dwRunGapMax)
				r.dwRunGapMax = dwGap;
			if (dwGap <= c_dwFastGapMs)
				++r.iRunFastGaps;
			if (r.iRunGapStored < c_iMaxGaps)
				r.adwRunGaps[r.iRunGapStored++] = dwGap;

			++r.iRunGapTotal;
		}

		++r.iRunOps;
		r.dwRunLastMs = r.dwOpFirstMs;
		r.iRunSell += r.iOpSell;
		r.iRunDelete += r.iOpDelete;
		r.iRunOk += r.iOpOk;
		if (r.bOpCombat)
			++r.iRunCombat;
		if (r.bOpRiding)
			++r.iRunRiding;

		if (r.iRunOps > r.iMaxRunOps)
			r.iMaxRunOps = r.iRunOps;
	}

	// Yeni bir sat/sil paketi. bCombat / bRiding: paket anindaki karakter durumu.
	void FeedPacket(DWORD dwPID, SState& r, DWORD dwNowMs, bool bSell, bool bOk, bool bCombat, bool bRiding)
	{
		if (r.dwFirstSeenMs == 0)
			r.dwFirstSeenMs = dwNowMs ? dwNowMs : 1;

		if (r.bOpOpen && dwNowMs - r.dwOpLastMs > c_dwBurstGapMs)
			CloseOp(dwPID, r);

		if (!r.bOpOpen)
		{
			r.bOpOpen = true;
			r.dwOpFirstMs = dwNowMs;
			r.iOpPackets = 0;
			r.iOpSell = r.iOpDelete = r.iOpOk = 0;
			r.bOpCombat = bCombat;
			r.bOpRiding = bRiding;
		}

		++r.iOpPackets;
		if (bSell)
			++r.iOpSell;
		else
			++r.iOpDelete;
		if (bOk)
			++r.iOpOk;

		r.dwOpLastMs = dwNowMs;
		r.dwLastSeenMs = dwNowMs;
	}

	// Zamanlayici: bekleyen islemi/seriyi kapatir. Geri donus: kayit silinebilir mi (TTL doldu).
	bool FlushIdle(DWORD dwPID, SState& r, DWORD dwNowMs, DWORD dwTtlMs)
	{
		if (r.bOpOpen && dwNowMs - r.dwOpLastMs > c_dwBurstGapMs)
			CloseOp(dwPID, r);

		if (!r.bOpOpen && r.iRunOps > 0 && dwNowMs - r.dwRunLastMs > c_dwRunGapMs)
			EndRun(dwPID, r);

		return !r.bOpOpen && r.iRunOps == 0 && dwNowMs - r.dwLastSeenMs > dwTtlMs;
	}

	// --- CORE END ---

	const int   c_iDefMinRunOps = 8;
	// Islem aninda son bu kadar ms icinde saldiri hareketi varsa "dovusuyor" sayilir.
	const DWORD c_dwCombatMs    = 1500;
	const int   c_iFlushSec     = 5;
	// Bu kadar sessiz kalan oyuncu kaydi SESSION satiri yazilip silinir.
	const DWORD c_dwStateTtlMs  = 600000;

	std::unordered_map<DWORD, SState> s_mapState;	// PID -> durum
	bool s_bFlushEventCreated = false;

	// Event flag'ler saniyede bir okunur.
	bool IsEnabled()
	{
		static DWORD s_dwNextReadMs = 0;
		static bool s_bEnabled = true;

		const DWORD dwNow = get_dword_time();
		if (dwNow >= s_dwNextReadMs || s_dwNextReadMs - dwNow > 5000)	// ikinci kosul: dword-time sarmasi
		{
			s_dwNextReadMs = dwNow + 1000;
			s_bEnabled = (quest::CQuestManager::instance().GetEventFlag("quicksell_drip_off") == 0);

			const int iMin = quest::CQuestManager::instance().GetEventFlag("quicksell_drip_min");
			s_iMinRunOps = (iMin >= 3 && iMin <= 200) ? iMin : c_iDefMinRunOps;
		}

		return s_bEnabled;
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

		// combo_multihit / pickup_auth_failures ile ayni klasor (sunucunun gordugu locale yolu)
		char szPath[256]{};
		snprintf(szPath, sizeof(szPath), "%s/quicksell_drip_%s.log", LocaleService_GetBasePath().c_str(), szDate);

		FILE* fp = fopen(szPath, "a");
		if (!fp)
		{
			sys_err("QUICKSELL_DRIP cannot append %s: %s", szPath, strerror(errno));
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

	int FormatWho(char* szBuf, size_t uSize, DWORD dwPID, const SState& r)
	{
		return snprintf(szBuf, uSize,
			"core=%s channel=%u aid=%u pid=%u login=%s player=%s ip=%s gm=%d level=%d job=%d map=%ld pos=(%ld,%ld)",
			g_stHostname.c_str(), static_cast<unsigned int>(g_bChannel),
			r.dwAID, dwPID, r.szLogin, r.szName, r.szIP,
			r.bGM ? 1 : 0, r.iLevel, r.iJob, r.lMapIndex, r.lX, r.lY);
	}

	void EmitRun(DWORD dwPID, const SState& r, DWORD dwGapMed)
	{
		char szWho[512];
		FormatWho(szWho, sizeof(szWho), dwPID, r);

		WriteLog("RUN     %s ops=%d sells=%d deletes=%d ok=%d dur_ms=%u gap_min=%u gap_med=%u gap_max=%u "
			"fast_gaps=%d/%d combat_ops=%d riding_ops=%d session_singles=%u session_bursts=%u session_burst_items=%u",
			szWho, r.iRunOps, r.iRunSell, r.iRunDelete, r.iRunOk,
			r.dwRunLastMs - r.dwRunFirstMs, r.dwRunGapMin, dwGapMed, r.dwRunGapMax,
			r.iRunFastGaps, r.iRunGapTotal, r.iRunCombat, r.iRunRiding,
			r.dwSingles, r.dwBursts, r.dwBurstItems);
	}

	void EmitSession(DWORD dwPID, const SState& r)
	{
		if (r.dwSingles == 0 && r.dwBursts == 0)
			return;

		char szWho[512];
		FormatWho(szWho, sizeof(szWho), dwPID, r);

		WriteLog("SESSION %s singles=%u bursts=%u burst_items=%u max_run=%d runs_logged=%u span_sec=%u",
			szWho, r.dwSingles, r.dwBursts, r.dwBurstItems, r.iMaxRunOps, r.dwRunsLogged,
			(r.dwLastSeenMs - r.dwFirstSeenMs) / 1000);
	}

	EVENTINFO(quicksell_flush_info)
	{
		int iDummy;

		quicksell_flush_info() : iDummy(0) {}
	};

	// Bekleyen islemleri/serileri kapatir (oyuncu bir daha paket yollamasa da RUN satiri duser)
	// ve uzun suredir sessiz kayitlari SESSION satiriyla siler. Karakter isaretcisi kullanmaz.
	EVENTFUNC(quicksell_flush_event)
	{
		const DWORD dwNowMs = get_dword_time();

		std::unordered_map<DWORD, SState>::iterator it = s_mapState.begin();
		while (it != s_mapState.end())
		{
			if (FlushIdle(it->first, it->second, dwNowMs, c_dwStateTtlMs))
			{
				EmitSession(it->first, it->second);
				it = s_mapState.erase(it);
			}
			else
				++it;
		}

		return PASSES_PER_SEC(c_iFlushSec);
	}
}

void QuickSellDrip_OnPacket(LPCHARACTER ch, bool bSell, bool bOk)
{
	if (!IsEnabled())
		return;

	if (!ch || !ch->IsPC() || !ch->GetDesc())
		return;

	if (!s_bFlushEventCreated)
	{
		s_bFlushEventCreated = true;
		event_create(quicksell_flush_event, AllocEventInfo<quicksell_flush_info>(), PASSES_PER_SEC(c_iFlushSec));
	}

	const DWORD dwNowMs = get_dword_time();
	const DWORD dwPID = ch->GetPlayerID();
	const LPDESC desc = ch->GetDesc();

	SState& r = s_mapState[dwPID];

	r.dwAID = desc->GetAccountTable().id;
	strlcpy(r.szLogin, desc->GetAccountTable().login, sizeof(r.szLogin));
	strlcpy(r.szName, ch->GetName(), sizeof(r.szName));
	strlcpy(r.szIP, desc->GetHostName(), sizeof(r.szIP));
	r.iLevel = ch->GetLevel();
	r.iJob = static_cast<int>(ch->GetJob());
	r.bGM = (ch->GetGMLevel() > GM_PLAYER);
	r.lMapIndex = ch->GetMapIndex();
	r.lX = ch->GetX();
	r.lY = ch->GetY();

	const bool bCombat = (dwNowMs - ch->GetLastAttackTime()) < c_dwCombatMs;

	FeedPacket(dwPID, r, dwNowMs, bSell, bOk, bCombat, ch->IsRiding());
}

#endif // ENABLE_QUICKSELL_DRIP_DETECT
