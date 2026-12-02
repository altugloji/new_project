#include "stdafx.h"
#include "../../common/CommonDefines.h"

#ifdef ENABLE_PHANTOM_METIN_TRAP

#include "constants.h"
#include "config.h"
#include "utils.h"
#include "../../common/tables.h"
#include "packet.h"
#include "char.h"
#include "char_manager.h"
#include "desc.h"
#include "desc_manager.h"
#include "sectree_manager.h"
#include "event.h"
#include "db.h"
#include "phantom_metin_trap.h"

#include <cmath>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <map>

namespace
{
	// GERCEK tas vnum'u (client pack'te VAR): bot hem vnum hem "tas mi" (bType) kontrolu
	// yaptigi icin phantom onun whitelist'ine denk gelmeli -> gercek vnum + bType=STONE sart.
	// Gizleme: c_bPhantomInvisible (bkz. dwAffectFlag notu). false iken phantom pakette
	// gercek bir tastan ayirt edilemez ama insan oyuncu da onu gorur; true iken insan
	// goremez/vuramaz ama bit wire'da gorunur. SADECE katile unicast edilir; client src'ye
	// DOKUNULMAZ. Birden fazla gercek metin vnum'u eklenebilir (dizi genisletilir).
	// 8007 (metinstone_07, mob_proto seviye 35) 2026-09-29'da eklendi. Tuzak YALNIZ bu
	// listedeki bir tas kesilince tetiklenir ve phantom kesilen tasla AYNI vnum'u tasir.
	//
	// iMaxKillerLevel: phantom SADECE bu seviye ve altindaki katilde uretilir (0 = sinir yok).
	// 8003/8007: 35 (2026-09-29 karari; FP yuzeyi ve gorsel artik dar kalsin).
	// 8009/8013/8014/8025/8026/8027/8028 (mob_proto seviye 45..90) 2026-11-24'te eklendi,
	// kullanici karari: SINIR YOK - bu taslari kesen her seviyeden oyuncu test edilir.
	// NOT: 8028 eklendigi tarihte pack mob_proto.txt'de yoktu; server mob_proto'sunda da
	// yoksa hic kesilemeyecegi icin etkisizdir (zarari yok).
	// 8002/8006 (mob_proto seviye 10/30) 2026-11-24'te eklendi: ayni seviye bandindaki
	// 8003/8007 ile ayni sinir (35).
	struct SPhantomStoneDef
	{
		DWORD	dwVnum;
		int		iMaxKillerLevel;	// 0 = sinir yok
	};

	const SPhantomStoneDef c_aPhantomStones[] =
	{
		{ 8002, 35 },
		{ 8003, 35 },
		{ 8006, 35 },
		{ 8007, 35 },
		{ 8009, 0 },
		{ 8013, 0 },
		{ 8014, 0 },
		{ 8025, 0 },
		{ 8026, 0 },
		{ 8027, 0 },
		{ 8028, 0 },
	};
	const int c_iPhantomStoneCount = (int) (sizeof(c_aPhantomStones) / sizeof(c_aPhantomStones[0]));

	const SPhantomStoneDef* FindPhantomStoneDef(DWORD dwVnum)
	{
		for (int i = 0; i < c_iPhantomStoneCount; ++i)
			if (c_aPhantomStones[i].dwVnum == dwVnum)
				return &c_aPhantomStones[i];
		return NULL;
	}

	// Katilin seviyesi bu tas icin test kapsaminda mi? (listede olmayan vnum = kapsam disi)
	bool IsPhantomLevelAllowed(DWORD dwVnum, int iLevel)
	{
		const SPhantomStoneDef* pDef = FindPhantomStoneDef(dwVnum);
		if (!pDef)
			return false;
		return pDef->iMaxKillerLevel == 0 || iLevel <= pDef->iMaxKillerLevel;
	}

	// Tar-pit omru: tas OLMEZ. Vuruldukca yasar; vurus kesilince kisa sure sonra silinir.
	const int c_iFirstExpireSec    = 30;   // HIC saldirilmazsa tam bu surede kaybolur (mesru
	                                       // oyuncu tasi en fazla 30sn gorur, sonra silinir)
	                                       // 2026-11-24: 10 -> 30 (kullanici karari)
	const int c_iPollSec           = 5;    // yasarken expire-eventi yeniden kurma araligi
	const int c_iIdleRemoveSec     = 10;   // son etkilesimden beri bu kadar gecerse "birakildi" -> sil
	const int c_iHardMaxSec        = 600;  // mutlak tavan: surekli vurulsa bile 10 dk sonra biter (sonsuz-omur sigortasi)
	const int c_iGraceSec          = 30;   // silindikten sonra kayit bu kadar kalir (gec gelen vuruslari da yakala)

	// Tespit olcutu: AYNI phantom tasa kesintisiz SALDIRI suresi.
	// KRITIK: bu deger c_iHpDrainSec'ten KUCUK olmali; yoksa esigi gecmeden once sahte can
	// tabana oturur, bot "can azalmiyor" deyip birakir ve tespit hic tetiklenmez.
	const int c_iSustainLogSec     = 75;

	// Phantom'u insan oyuncudan gizle (AFF_INVISIBILITY biti). 2026-11-25: true (kullanici karari).
	const bool c_bPhantomInvisible = true;

	// Hedef kitle seviye siniri artik TAS BAZLI: bkz. c_aPhantomStones[].iMaxKillerLevel
	// (2026-11-24; onceki global c_iMaxTargetLevel = 35 sabiti kaldirildi).

	// Emniyet: vnum yanlislikla client-pack'e girerse kitlesel ban'i onleyen saatlik tavan.
	const int c_iMaxBansPerHour    = 20;
	// Sweep'i her tas kesiminde degil en fazla bu araliklarla calistir (throughput).
	const int c_iSweepIntervalSec  = 30;

	// Sahte can: tas ASLA olmez; HP ZAMANA bagli iner ve %1 tabanina oturur.
	// Vurus sayisina degil zamana bagli: saldiri hizi (sinif/buf/beceri) egriyi bozmasin.
	// c_iHpDrainSec gercek 8003 kesim suresine (~70-90sn) esitlenir ki bot farki anlamasin.
	const int c_iHpStartPct        = 100;
	const int c_iHpFloorPct        = 1;
	const int c_iHpDrainSec        = 90;	// 100% -> 1% tam bu surede iner

	// Dovus tiki: saldiri surerken saniyede bir HP% guncellemesi.
	const int c_iCombatTickSec     = 1;
	// NOT: "tas oyuncuya hasar versin" fikri KALDIRILDI - bu server'da gercek metin taslari
	// saldirana ASLA hasar vermez (char_battle.cpp'de boyle bir yol yok), dolayisiyla
	// tastan gelen hasar paketi binary'de baska hicbir yerde olmayan bir sinyal = botu
	// dogrudan uyaran mukemmel bir ayrac olurdu. Gercek HP dususu de regen'in altinda
	// kaldigi icin degersizdi ve PointChange yayini ucuncu sahislara tuzagi sizdiriyordu.

	// Bot birakirsa yeni phantom ile dongude tut; kacak bir zincir olmasin diye tavan.
	// Inceleme: 20 cok yuksekti (mesru oyuncuda artik suresini 20x uzatiyordu) -> 3.
	const int c_iMaxChainSpawns    = 3;
	// Ayni oyuncuya ayni anda birden fazla phantom verilmez (paket amplifikasyonu onlemi).
	const int c_iMaxLivePerPlayer  = 1;
	// Tik sadece GERCEKTEN saldiri surerken calissin (bos tik = parmak izi).
	const int c_iTickActiveMs      = 2500;
	// Aktif saldiri sayacina eklenecek maksimum tek adim (ara verirse sure sayilmasin).
	const DWORD c_dwActiveStepCapMs = 3000;
	// Saldirgan istatistigi bu kadar sessizlikten sonra dusurulur (sayac sifirlanir).
	const DWORD c_dwAttackerStatTtlMs = 1800000;	// 30 dk

	// Yerlesim: melee suprumesi 300, splash 1000 birim (client analizi) -> disinda kaliyoruz.
	// Ust sinir 2026-11-25'te 3500 -> 4000: sabit dar bant botun "dist" olcutune yariyordu;
	// artik gorus alaninin (VIEW_RANGE 5000) icinde genis bir halkada rastgele nokta.
	const int c_iSpawnDistMin      = 1500;
	const int c_iSpawnDistMax      = 4000;

	// Dogum gecikmesi (2026-11-25): phantom tas OLUR OLMEZ degil, bu aralikta rastgele bir
	// sure sonra dogar. Gerekce: clientless bot (kysbot) paneli phantom'u
	// "FAKE METIN IGNORED ... dt=0.00s dist=1984u" diye eliyordu; dt = kendi kestigi tasin
	// olumunden beri gecen sure. Gercek regen dogumlari oyuncunun kesimiyle eszamanli olmaz.
	// Zincir halkalari da ayni gecikmeyle dogar (eskiden DEL ile ayni anda ADD gidiyordu).
	const int c_iSpawnDelayMinSec  = 5;
	const int c_iSpawnDelayMaxSec  = 40;

	struct SPhantomStone
	{
		DWORD	dwVID;
		DWORD	dwVnum;
		long	lMapIndex;
		long	x, y;
		DWORD	dwSpawnTime;	// get_dword_time (ms)
		DWORD	dwKillerPID;
		DWORD	dwAttackerPID;	// phantom'a ILK saldiran PID; sustain/ban YALNIZ buna atfedilir
		int		iHpPct;			// sahte can yuzdesi (100 -> 1 tabani)
		DWORD	dwFirstHitMs;	// ilk SALDIRI zamani (0 = hic saldirilmadi)
		DWORD	dwLastHitMs;	// son etkilesim zamani (tar-pit keepalive)
		DWORD	dwHitCount;		// saldiri sayisi (log zenginligi)
		DWORD	dwActiveMs;		// bu phantom'a harcanan AKTIF saldiri suresi (can egrisi)
		DWORD	dwLastAttackMs;	// son SALDIRI paketi (aktif sure adimi icin)
		int		iLastSentHpPct;	// client'a EN SON gonderilen HP% (gereksiz paket gonderme)
		int		iChainCount;	// bu phantom kacinci zincir halkasi (dongu tavani)
		bool	bFlagged;		// surekli-saldiri esigi asildi, log dusuldu (tekrar log/ban yok)
		bool	bExpired;		// silindi, grace penceresinde
		bool	bSlotReleased;	// sahibinin canli-phantom sayaci birakildi (cift birakma olmasin)
		BYTE	bMovSpeed;		// kesilen GERCEK tasin paket hizlari (zincir halkasi da ayni degeri tasir)
		BYTE	bAttSpeed;

		SPhantomStone()
			: dwVID(0), dwVnum(0), lMapIndex(0), x(0), y(0),
			  dwSpawnTime(0), dwKillerPID(0), dwAttackerPID(0), iHpPct(c_iHpStartPct),
			  dwFirstHitMs(0), dwLastHitMs(0), dwHitCount(0), dwActiveMs(0), dwLastAttackMs(0),
			  iLastSentHpPct(c_iHpStartPct), iChainCount(0),
			  bFlagged(false), bExpired(false), bSlotReleased(false),
			  bMovSpeed(100), bAttSpeed(100)
		{
		}
	};

	// PID bazli saldirgan durumu: tespit sayaci ZINCIR BOYUNCA TASINIR (yoksa bot her
	// halkada sifirdan baslar ve 75sn esigine hic ulasmadan sonsuza dek oyalanir) ve ayni
	// oyuncuya ayni anda birden fazla phantom verilmez (paket amplifikasyonu onlemi).
	struct SAttackerStat
	{
		DWORD	dwActiveMs;		// kumulatif AKTIF saldiri suresi (tum phantom'lar)
		DWORD	dwLastSeenMs;	// son etkilesim (temizlik icin)
		int		iLive;			// su an canli phantom sayisi
		int		iChain;			// zincir halkasi sayaci
		bool	bFlagged;		// esik asildi + loglandi (tekrar log/ban yok)
		bool	bPending;		// gecikmeli dogum zamanlandi, henuz dogmadi (ikincisi zamanlanmaz)

		SAttackerStat() : dwActiveMs(0), dwLastSeenMs(0), iLive(0), iChain(0), bFlagged(false), bPending(false) {}
	};

	std::map<DWORD, SAttackerStat> s_mapAttackers;		// PID -> saldirgan durumu
	std::map<DWORD, SPhantomStone> s_mapPhantoms;		// phantom VID -> kayit

	// Phantom silinirken sahibinin canli-phantom sayacini birak.
	void ReleasePhantomSlot(SPhantomStone& rPh)
	{
		if (rPh.dwKillerPID == 0 || rPh.bSlotReleased)
			return;
		rPh.bSlotReleased = true;
		std::map<DWORD, SAttackerStat>::iterator itA = s_mapAttackers.find(rPh.dwKillerPID);
		if (itA != s_mapAttackers.end() && itA->second.iLive > 0)
			--itA->second.iLive;
	}
	DWORD s_dwLastSweepSec      = 0;	// son sweep zamani (saniye) - throughput icin seyreklestirme
	DWORD s_dwBanWindowStartSec = 0;	// saatlik ban penceresi baslangici
	int   s_iBansInWindow       = 0;	// bu pencerede uygulanan ban sayisi

	void PhantomTrapLog(const char* c_pszFormat, ...)
	{
		FILE* fp = fopen("phantom_trap.log", "a");
		if (!fp)
			return;

		const time_t ct = time(0);
		struct tm tmNow = *localtime(&ct);
		char szTime[32];
		strftime(szTime, sizeof(szTime), "%Y-%m-%d %H:%M:%S", &tmNow);
		fprintf(fp, "[%s] ", szTime);

		va_list args;
		va_start(args, c_pszFormat);
		vfprintf(fp, c_pszFormat, args);
		va_end(args);

		fprintf(fp, "\n");
		fclose(fp);
	}

	// item_pickup_auth.cpp BlockItemPickupAccount'un sertlestirilmis kopyasi
	// (SQL errno + affected-rows dogrulamali account BLOCK).
	bool BlockPhantomTrapAccount(LPCHARACTER ch)
	{
		if (!ch || !ch->GetDesc())
			return false;

		const LPDESC desc = ch->GetDesc();
		const char* login = desc->GetAccountTable().login;
		const size_t loginLength = strnlen(login, LOGIN_MAX_LEN);
		if (loginLength == 0)
		{
			sys_err("PHANTOM_TRAP_ACCOUNT_BLOCK missing login aid=%u player=%s ip=%s",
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
			sys_err("PHANTOM_TRAP_ACCOUNT_BLOCK failed login=%s aid=%u player=%s ip=%s sql_errno=%u",
				login, desc->GetAccountTable().id, ch->GetName(), desc->GetHostName(),
				result ? result->uiSQLErrno : 0U);
			return false;
		}

		sys_err("PHANTOM_TRAP_ACCOUNT_BLOCK applied login=%s aid=%u player=%s ip=%s affected_rows=%u",
			login, desc->GetAccountTable().id, ch->GetName(), desc->GetHostName(),
			static_cast<unsigned int>(result->Get()->uiAffectedRows));
		return true;
	}

	// Phantom DEL paketini SADECE katile gonder (ADD da yalniz ona unicast edilmisti;
	// baska kimse bu VID'i bilmiyor). Katil cevrimdisi/warp ise onun client'i zaten yok.
	void SendPhantomDeleteToKiller(const SPhantomStone& rPh)
	{
		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(rPh.dwKillerPID);
		if (!ch || !ch->GetDesc())
			return;

		TPacketGCCharacterDelete pack;
		pack.header = HEADER_GC_CHARACTER_DEL;
		pack.id = rPh.dwVID;
		ch->GetDesc()->Packet(&pack, sizeof(pack));
	}

	// AKTIF saldiri suresine bagli sahte can: c_iHpDrainSec boyunca 100% -> 1%.
	// Gecen takvim suresi DEGIL aktif dovus suresi kullanilir; yoksa bot vurmayi kesti
	// halde can inmeye devam eder ve bu, degistirdigimiz hatadan daha bariz bir ipucu olur.
	int ComputePhantomHpPct(const SPhantomStone& rPh)
	{
		const DWORD dwDrainMs = (DWORD)c_iHpDrainSec * 1000;
		if (rPh.dwActiveMs >= dwDrainMs)
			return c_iHpFloorPct;

		const DWORD dwSpan = (DWORD)(c_iHpStartPct - c_iHpFloorPct);
		return c_iHpStartPct - (int)((dwSpan * rPh.dwActiveMs) / dwDrainMs);
	}

	// Hedef HP% (GC_TARGET). Gercek server bunu HP her degistiginde yollar; biz de yalniz
	// deger DEGISTIYSE yolluyoruz (gereksiz paket = parmak izi).
	void SendPhantomHp(LPCHARACTER ch, SPhantomStone& rPh, bool bForce)
	{
		LPDESC d = ch->GetDesc();
		if (!d)
			return;

		if (!bForce && rPh.iHpPct == rPh.iLastSentHpPct)
			return;

		TPacketGCTarget tp;
		tp.header = HEADER_GC_TARGET;
		tp.dwVID = rPh.dwVID;
		tp.bHPPercent = (BYTE) rPh.iHpPct;
		d->Packet(&tp, sizeof(tp));
		rPh.iLastSentHpPct = rPh.iHpPct;
	}

	// Oyuncunun TASA vurdugu hasar sayisi (dwVID = tasin VID'i).
	// Sayi SALDIRGANIN gucunden turetilir: sabit 800-4000 bandi dusuk seviye bir karakterin
	// gercekte vurabilecegi degerin 10-100 katiydi ve tek basina en ucuz ele-veren ipucuydu.
	void SendPhantomHitNumber(LPCHARACTER ch, const SPhantomStone& rPh)
	{
		LPDESC d = ch->GetDesc();
		if (!d)
			return;

		int iBase = ch->GetPoint(POINT_ATT_GRADE);
		if (iBase < 10)
			iBase = 10 + ch->GetLevel() * 2;	// emniyet: proto/stat yoksa seviyeye gore

		const int iLow  = (iBase * 60) / 100;
		const int iHigh = (iBase * 140) / 100;

		TPacketGCDamageInfo dp;
		dp.header = HEADER_GC_DAMAGE_INFO;
		dp.dwVID = rPh.dwVID;
		dp.flag = 1;	// DAMAGE_NORMAL
		dp.damage = number(iLow, (iHigh > iLow) ? iHigh : iLow + 1);
		d->Packet(&dp, sizeof(dp));
	}

	// Ileri bildirim: zincir (dongu) spawn'i expire event'inden cagriliyor.
	void SpawnPhantomNear(LPCHARACTER pkKiller, int iChainCount, DWORD dwPreferVnum, BYTE bMovSpeed, BYTE bAttSpeed);
	void SchedulePhantomSpawn(LPCHARACTER pkKiller, int iChainCount, DWORD dwVnum, BYTE bMovSpeed, BYTE bAttSpeed);
	bool IsPhantomStoneVnum(DWORD dwVnum);

	// Saldiri GERCEKTEN surerken saniyede bir HP% guncellemesi yollar (gercek server da
	// HP degistikce yolluyor). Saldirgan uzaklastiysa/haritayi degistirdiyse/olduyse sus:
	// olmayan bir tasla dovus paketi akmasi baslibasina ipucudur.
	void PhantomCombatTick(SPhantomStone& rPh, DWORD dwNowMs)
	{
		if (rPh.dwAttackerPID == 0)
			return;

		// yalniz son saldiridan hemen sonraki pencerede tik at
		if (rPh.dwLastHitMs == 0 || (dwNowMs - rPh.dwLastHitMs) > (DWORD)c_iTickActiveMs)
			return;

		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(rPh.dwAttackerPID);
		if (!ch || !ch->GetDesc() || ch->IsDead() || ch->IsStun())
			return;

		if (ch->GetMapIndex() != rPh.lMapIndex || ch->GetDungeon())
			return;

		if (DISTANCE_APPROX((int)(ch->GetX() - rPh.x), (int)(ch->GetY() - rPh.y)) > 5000)
			return;

		rPh.iHpPct = ComputePhantomHpPct(rPh);
		SendPhantomHp(ch, rPh, false);
	}

	// TTL/grace suresi coktan gecmis kayitlari sup (event kaybi ihtimaline karsi emniyet).
	void SweepStalePhantoms()
	{
		const DWORD dwNow = get_dword_time();
		std::map<DWORD, SPhantomStone>::iterator it = s_mapPhantoms.begin();
		while (it != s_mapPhantoms.end())
		{
			// hardMax + 2*grace'ten eski her kayit copluk sayilir
			// (cikarma idiomu: 49.7 gunluk dword-time sarmasina dayanikli)
			if (dwNow - it->second.dwSpawnTime > (DWORD)(c_iHardMaxSec + 2 * c_iGraceSec) * 1000)
			{
				ReleasePhantomSlot(it->second);
				s_mapPhantoms.erase(it++);
			}
			else
				++it;
		}

		// Saldirgan istatistikleri de sonsuza dek birikmesin: canli phantom'u olmayan ve
		// uzun suredir sessiz kayitlar dusurulur (tespit sayaci da boylece sifirlanir).
		std::map<DWORD, SAttackerStat>::iterator itA = s_mapAttackers.begin();
		while (itA != s_mapAttackers.end())
		{
			if (itA->second.iLive <= 0 &&
				(dwNow - itA->second.dwLastSeenMs) > (DWORD)c_dwAttackerStatTtlMs)
				s_mapAttackers.erase(itA++);
			else
				++itA;
		}
	}

	EVENTINFO(phantom_expire_info)
	{
		DWORD dwVID;
		bool bGraceDone;

		phantom_expire_info() : dwVID(0), bGraceDone(false) {}
	};

	EVENTFUNC(phantom_expire_event)
	{
		phantom_expire_info* info = dynamic_cast<phantom_expire_info*>(event->info);
		if (info == NULL)
			return 0;

		std::map<DWORD, SPhantomStone>::iterator it = s_mapPhantoms.find(info->dwVID);
		if (it == s_mapPhantoms.end())
			return 0;

		SPhantomStone& rPh = it->second;
		const DWORD dwNow = get_dword_time();

		if (!info->bGraceDone)
		{
			// Hic etkilesim yoksa ilk kontrolde (c_iFirstExpireSec) KESIN sil: boylece mesru
			// oyuncunun gordugu isim/efekt artigi tam 30sn ile sinirli kalir (zamanlama
			// jitter'ina bagli degil). Vurulduysa tar-pit: son vurustan c_iIdleRemoveSec gecene dek yasar.
			const bool bRecentlyHit = (rPh.dwLastHitMs != 0) &&
				((dwNow - rPh.dwLastHitMs) < (DWORD)(c_iIdleRemoveSec * 1000));
			const bool bUnderHardCap = (dwNow - rPh.dwSpawnTime) < (DWORD)(c_iHardMaxSec * 1000);

			// Tar-pit: vurulmaya devam ediyorsa yasat (olmez, kaybolmaz) ve saldiri
			// suruyorsa saniyelik dovus tiki ile can egrisini ilerlet + hasar hissi ver.
			if (bRecentlyHit && bUnderHardCap)
			{
				if (rPh.dwAttackerPID != 0)
				{
					PhantomCombatTick(rPh, dwNow);
					return PASSES_PER_SEC(c_iCombatTickSec);
				}
				return PASSES_PER_SEC(c_iPollSec);
			}

			// Artik vurulmuyor (ya da tavan asildi): katile DEL gonder, grace'e gec
			rPh.bExpired = true;
			SendPhantomDeleteToKiller(rPh);
			// Yuva DEL aninda birakilir (eskiden grace sonunda birakiliyordu: silinmis phantom
			// 30 sn daha "canli" sayiliyor, o surede ne zincir ne de yeni kesim phantom uretebiliyordu).
			ReleasePhantomSlot(rPh);

			// DONGU (kullanici karari): saldirmis olan biri birakirsa hemen yeni bir
			// phantom ver ki bot bos kalmasin. Kacak zinciri onlemek icin tavanli.
			// Hard-cap dalinda (10dk dolmus) ZINCIRLEME YOK: o zaten patolojik bir durum.
			const DWORD dwChainPID = bUnderHardCap ? rPh.dwAttackerPID : 0;
			const int   iNextChain = rPh.iChainCount + 1;
			const DWORD dwChainVnum = rPh.dwVnum;	// zincir halkasi ayni vnum'la devam eder
			const BYTE  bChainMov = rPh.bMovSpeed;
			const BYTE  bChainAtt = rPh.bAttSpeed;

			info->bGraceDone = true;

			// NOT: bundan sonra rPh'ye DOKUNMA - SpawnPhantomNear haritaya ekleme yapar.
			if (g_bPhantomTrap && dwChainPID != 0 && iNextChain <= c_iMaxChainSpawns)
			{
				LPCHARACTER chAtk = CHARACTER_MANAGER::instance().FindByPID(dwChainPID);
				if (chAtk && chAtk->GetDesc() && !chAtk->IsDead() &&
					chAtk->GetGMLevel() <= GM_PLAYER &&
					IsPhantomLevelAllowed(dwChainVnum, chAtk->GetLevel()) &&
					!chAtk->GetDungeon() &&
					chAtk->GetMapIndex() < 10000)
				{
					SchedulePhantomSpawn(chAtk, iNextChain, dwChainVnum, bChainMov, bChainAtt);
				}
			}

			return PASSES_PER_SEC(c_iGraceSec);
		}

		ReleasePhantomSlot(rPh);
		s_mapPhantoms.erase(it);
		return 0;
	}

	bool IsPhantomStoneVnum(DWORD dwVnum)
	{
		return FindPhantomStoneDef(dwVnum) != NULL;
	}

	void SpawnPhantomNear(LPCHARACTER pkKiller, int iChainCount, DWORD dwPreferVnum, BYTE bMovSpeed, BYTE bAttSpeed)
	{
		if (!pkKiller->GetDesc())
			return;	// unicast icin desc sart (cagiran zaten kontrol ediyor; savunma amacli)

		// Yurunebilir kare ara (12 deneme); bulunamazsa bu testi sessizce iptal et
		long x = 0, y = 0;
		bool bFound = false;
		for (int i = 0; i < 12; ++i)
		{
			const float fAngle = (float) number(0, 359) * 3.14159265f / 180.0f;
			const int iDist = number(c_iSpawnDistMin, c_iSpawnDistMax);
			x = pkKiller->GetX() + (long) (cosf(fAngle) * (float) iDist);
			y = pkKiller->GetY() + (long) (sinf(fAngle) * (float) iDist);

			if (SECTREE_MANAGER::instance().IsMovablePosition(pkKiller->GetMapIndex(), x, y))
			{
				bFound = true;
				break;
			}
		}

		if (!bFound)
			return;

		// Sweep'i seyreklestir: per-phantom expire event'leri zaten temizliyor, bu yalnizca
		// kayip-event backstop'u. Her tas kesiminde O(n) taramayi onle.
		// SIRA ONEMLI: sweep s_mapAttackers'tan kayit silebilir, bu yuzden asagidaki
		// SAttackerStat referansi sweep'ten SONRA alinir (aksi halde dangling referans).
		const DWORD dwNowSec = (DWORD) get_global_time();
		if (dwNowSec - s_dwLastSweepSec >= (DWORD) c_iSweepIntervalSec)
		{
			s_dwLastSweepSec = dwNowSec;
			SweepStalePhantoms();
		}

		// Ayni oyuncuya ayni anda birden fazla phantom verme (paket amplifikasyonu +
		// mesru oyuncuda gorsel artik). Zincir halkasi da burada sayilir.
		SAttackerStat& rStat = s_mapAttackers[pkKiller->GetPlayerID()];
		rStat.dwLastSeenMs = get_dword_time();	// yeni kayitsa hemen taze isaretle
		if (rStat.iLive >= c_iMaxLivePerPlayer)
			return;

		// Phantom VID'i GERCEK AllocVID'den: wire'da gercek bir varlik VID'inden AYIRT
		// EDILEMEZ (monoton, asla tekrar kullanilmaz -> carpisma yok, out-of-band imza yok).
		// Kayit edilmez; hook zaten Find'dan once yakalar, Find null doner.
		const DWORD dwVID = CHARACTER_MANAGER::instance().AllocVID();
		// Phantom = kesilen tasla AYNI vnum (cagiran listede oldugunu garanti eder);
		// savunma amacli: listede degilse rastgele bir liste uyesi.
		DWORD dwVnum = IsPhantomStoneVnum(dwPreferVnum)
			? dwPreferVnum
			: c_aPhantomStones[number(0, c_iPhantomStoneCount - 1)].dwVnum;

		TPacketGCCharacterAdd pack;
		memset(&pack, 0, sizeof(pack));
		pack.header = HEADER_GC_CHARACTER_ADD;
		pack.dwVID = dwVID;
		// Gercek tas: SpawnMob / SpawnMobRandomPosition yonu number(0, 360) ile kurar.
		// (Eskiden hep 0.0 gidiyordu = sabit, ayirt edilebilir alan.)
		pack.angle = (float) number(0, 360);
		pack.x = x;
		pack.y = y;
		pack.z = 0;
		pack.bType = CHAR_TYPE_STONE;	// bot "tas mi" (bType) diye de baktigi icin STONE kalir
		pack.wRaceNum = dwVnum;
		// Hizlar: kesilen GERCEK tasin EncodeInsertPacket'te gonderdigi degerler
		// (GetLimitPoint; 8003 icin 121/115). Eskiden sabit 100/100 gidiyordu.
		pack.bMovingSpeed = bMovSpeed;
		pack.bAttackSpeed = bAttSpeed;
		// Gercek regen dogumu Show(..., bShowSpawnMotion=false) ile yapilir -> durum bayragi 0.
		pack.bStateFlag = 0;
		// AFFECT BAYRAKLARI BOS = TAM NORMAL TAS (kullanici karari 2026-09-12).
		// Onceki surumde AFF_INVISIBILITY (0x02) set ediliyordu; iki nedenle kaldirildi:
		//  1) Wire'da goruluyordu: gercek bir tas %100 canda hicbir affect biti tasimaz,
		//     dolayisiyla 0x02 botun bakabilecegi en temiz ipucuydu.
		//  2) Taslarda bit 1 ayni zamanda STONE_SMOKE2 (InstanceBase.h:220-228) -> gorunmezlik
		//     bitiyle birlikte istemeden duman-kademe-2 aciliyordu; gercek tasta olmayan
		//     bir duman = ikinci bir parmak izi. Ayni bit oldugu icin ayrilmasi imkansizdi.
		// Sonuc: phantom artik pakette gercek bir 8003 tasindan AYIRT EDILEMEZ.
		// BEDELI: insan oyuncu da onu normal tas gibi GORUR -> enforce'u ancak gozlem
		// log'u temiz cikarsa ac (bkz. phantom_trap.log).
		//
		// 2026-11-25 (kullanici karari): GORUNMEZLIK GERI ACILDI (c_bPhantomInvisible).
		// Gerekce: seviye siniri 8009..8028 icin kaldirildi ve ilk-expire 10->30sn oldu;
		// gorunur phantom'a mesru oyuncunun yuruyup vurma ihtimali (= enforce'ta yanlis ban)
		// kabul edilemez hale geldi. Bit acikken stok client tasi cizmez/tiklatmaz
		// (InstanceBase.cpp IsInvisibility / pick / render kontrolleri), yani esigi asan
		// kesin stok-disi clienttir. Yukaridaki iki bedel (wire'da ayirt edilebilirlik +
		// STONE_SMOKE2 dumani) bilerek kabul edildi; geri almak icin sabiti false yap.
		TAffectFlag afPhantom;
		if (c_bPhantomInvisible)
			afPhantom.Set(AFF_INVISIBILITY);
		pack.dwAffectFlag[0] = afPhantom.bits[0];
		pack.dwAffectFlag[1] = afPhantom.bits[1];
#ifdef OFFLINE_SHOP
		pack.byIsMyShop = 0;
#endif

		// SADECE KATILE unicast (PacketAround DEGIL): gercek(8003)+gorunmez tas client'ta
		// INSTANCE edilir; alana yayilsa cevredeki HERKESTE gorunmez-duvar (carpisma) +
		// oto-tarama FP'si olurdu. Unicast ile (a) yan etki test edilen tek oturumla sinirli,
		// (b) VID yalniz katilde bulunur -> atif kusursuz (bu VID'i baska kimse bilmez/vuramaz).
		// Bedeli: iki-hesap paket-diff karsilastirmasi bota ipucu verebilir (kabul edildi).
		pkKiller->GetDesc()->Packet(&pack, sizeof(pack));

		SPhantomStone ph;
		ph.dwVID = dwVID;
		ph.dwVnum = dwVnum;
		ph.lMapIndex = pkKiller->GetMapIndex();
		ph.x = x;
		ph.y = y;
		ph.dwSpawnTime = get_dword_time();
		ph.dwKillerPID = pkKiller->GetPlayerID();
		ph.iChainCount = iChainCount;
		ph.bMovSpeed = bMovSpeed;
		ph.bAttSpeed = bAttSpeed;
		s_mapPhantoms[dwVID] = ph;

		++rStat.iLive;
		rStat.iChain = iChainCount;
		rStat.dwLastSeenMs = get_dword_time();

		// Ilk expire: hic saldirilmazsa 30sn sonra kaybolur. Saldirilirsa tar-pit
		// yeniden-kurma ile (c_iPollSec) yasamaya devam eder (bkz. phantom_expire_event).
		phantom_expire_info* einfo = AllocEventInfo<phantom_expire_info>();
		einfo->dwVID = dwVID;
		event_create(phantom_expire_event, einfo, PASSES_PER_SEC(c_iFirstExpireSec));

		// SPAWN her tas kesiminde olur -> canli log'u kirletmesin; sadece test_server'da yaz.
		if (test_server)
			PhantomTrapLog("SPAWN vid=%u vnum=%u map=%ld x=%ld y=%ld pid=%u player=%s",
				dwVID, dwVnum, ph.lMapIndex, x, y, ph.dwKillerPID, pkKiller->GetName());
	}

	EVENTINFO(phantom_spawn_info)
	{
		DWORD	dwPID;
		DWORD	dwVnum;
		long	lMapIndex;
		int		iChainCount;
		BYTE	bMovSpeed;
		BYTE	bAttSpeed;

		phantom_spawn_info() : dwPID(0), dwVnum(0), lMapIndex(0), iChainCount(0), bMovSpeed(100), bAttSpeed(100) {}
	};

	// Gecikmeli dogum. Karakter isaretcisi TUTULMAZ (PID ile aranir): bekleme sirasinda
	// cikis/warp olursa sarkan isaretci olmaz. Kosullar dogum aninda YENIDEN dogrulanir.
	EVENTFUNC(phantom_spawn_event)
	{
		phantom_spawn_info* info = dynamic_cast<phantom_spawn_info*>(event->info);
		if (info == NULL)
			return 0;

		std::map<DWORD, SAttackerStat>::iterator itA = s_mapAttackers.find(info->dwPID);
		if (itA != s_mapAttackers.end())
			itA->second.bPending = false;

		if (!g_bPhantomTrap)
			return 0;

		LPCHARACTER ch = CHARACTER_MANAGER::instance().FindByPID(info->dwPID);
		if (!ch || !ch->GetDesc() || !ch->GetDesc()->IsPhase(PHASE_GAME) || ch->IsDead())
			return 0;

		if (ch->GetGMLevel() > GM_PLAYER || ch->GetDungeon() || ch->GetMapIndex() >= 10000)
			return 0;

		// bekleme sirasinda harita degistiyse (yeni haritada o tas turu olmayabilir) vazgec
		if (ch->GetMapIndex() != info->lMapIndex)
			return 0;

		if (!IsPhantomLevelAllowed(info->dwVnum, ch->GetLevel()))
			return 0;

		SpawnPhantomNear(ch, info->iChainCount, info->dwVnum, info->bMovSpeed, info->bAttSpeed);
		return 0;
	}

	// Oyuncu icin rastgele gecikmeli bir phantom dogumu zamanlar. Zaten bekleyen bir dogumu
	// ya da canli phantom'u varsa zamanlamaz (oyuncu basina ayni anda en fazla bir tane).
	void SchedulePhantomSpawn(LPCHARACTER pkKiller, int iChainCount, DWORD dwVnum, BYTE bMovSpeed, BYTE bAttSpeed)
	{
		SAttackerStat& rStat = s_mapAttackers[pkKiller->GetPlayerID()];
		rStat.dwLastSeenMs = get_dword_time();

		if (rStat.bPending || rStat.iLive >= c_iMaxLivePerPlayer)
			return;

		rStat.bPending = true;

		phantom_spawn_info* info = AllocEventInfo<phantom_spawn_info>();
		info->dwPID = pkKiller->GetPlayerID();
		info->dwVnum = dwVnum;
		info->lMapIndex = pkKiller->GetMapIndex();
		info->iChainCount = iChainCount;
		info->bMovSpeed = bMovSpeed;
		info->bAttSpeed = bAttSpeed;
		event_create(phantom_spawn_event, info, PASSES_PER_SEC(number(c_iSpawnDelayMinSec, c_iSpawnDelayMaxSec)));
	}

}

void PhantomTrap_OnStoneKilled(LPCHARACTER pkStone, LPCHARACTER pkKiller)
{
	if (!g_bPhantomTrap)
		return;

	if (!pkStone || !pkKiller || !pkKiller->IsPC() || !pkKiller->GetDesc())
		return;

	if (pkKiller->GetGMLevel() > GM_PLAYER)
		return;		// GM'ler test edilmez

	if (pkKiller->GetDungeon())
		return;		// zindan icinde habersiz tas belirmesi inandirici degil

	if (pkKiller->GetMapIndex() >= 10000)
		return;		// ozel/instance harita kopyalari

	// Kullanici karari (2026-09-29): YALNIZ listedeki taslar (c_aPhantomStones) kesilince
	// tetiklenir; diger taslarda phantom uretilmez. Phantom kesilen tasla ayni vnum'dur.
	// Seviye siniri tas bazlidir (8003/8007: 35 ve alti; 8009..8028: sinir yok).
	if (!IsPhantomLevelAllowed(pkStone->GetRaceNum(), pkKiller->GetLevel()))
		return;

	// Listedeki her tas kesimi bir phantom ZAMANLAR (olasilik/cooldown yok), ama dogum
	// aninda degil c_iSpawnDelayMinSec..MaxSec sonra olur (bkz. sabitlerdeki gerekce).
	// Paket hizlari, az once olen gercek tasin gonderdigi degerlerden kopyalanir.
	// Phantom yalniz katile unicast edilir (bkz. SpawnPhantomNear).
	SchedulePhantomSpawn(pkKiller, 0, pkStone->GetRaceNum(),
		(BYTE) pkStone->GetLimitPoint(POINT_MOV_SPEED), (BYTE) pkStone->GetLimitPoint(POINT_ATT_SPEED));
}

bool PhantomTrap_CheckHit(LPCHARACTER ch, DWORD dwVID, const char* c_pszPacket)
{
	// Sicak yol (her attack/target paketi buradan gecer): once ucuz cikislar
	if (s_mapPhantoms.empty())
		return false;

	if (!g_bPhantomTrap)
		return false;

	if (!ch || !ch->GetDesc())
		return false;

	std::map<DWORD, SPhantomStone>::iterator it = s_mapPhantoms.find(dwVID);
	if (it == s_mapPhantoms.end())
		return false;

	SPhantomStone& rPh = it->second;
	const bool bExpired = rPh.bExpired;	// grace penceresinde: tespit devam ama sahte dovus yok
	const DWORD dwNowMs = get_dword_time();
	const DWORD dwPID = ch->GetPlayerID();

	// Saldiri-tipi paket mi (gercek vurus) yoksa sadece hedefleme mi?
	const bool bAttack =
		(!strcmp(c_pszPacket, "ATTACK") ||
		 !strcmp(c_pszPacket, "USESKILL") ||
		 !strcmp(c_pszPacket, "FLYTARGET"));
	const bool bTargetPkt = (!strcmp(c_pszPacket, "TARGET"));

	// Tar-pit keepalive: phantom'a yonelik her paket omru tazeler (kaybolmaz)
	rPh.dwLastHitMs = dwNowMs;

	// Atif: sustain/ban YALNIZ ilk saldiran PID'e. Boylece ayni phantom'a paket atan
	// baska bir oturum yanlislikla banlanmaz (phantom alan-yayinli, birden fazla bot gorebilir).
	bool bTrackedAttacker = false;
	if (bAttack)
	{
		if (rPh.dwAttackerPID == 0)
		{
			rPh.dwAttackerPID = dwPID;
			rPh.dwFirstHitMs = dwNowMs;
		}
		bTrackedAttacker = (rPh.dwAttackerPID == dwPID);

		if (bTrackedAttacker)
		{
			++rPh.dwHitCount;

			// AKTIF saldiri suresi: iki vurus arasi gecen sure (ara verirse tavanla kirp).
			// Hem can egrisini hem tespit sayacini besler; sayac ZINCIR BOYUNCA tasinir.
			DWORD dwStep = (rPh.dwLastAttackMs != 0) ? (dwNowMs - rPh.dwLastAttackMs) : 0;
			if (dwStep > c_dwActiveStepCapMs)
				dwStep = c_dwActiveStepCapMs;
			rPh.dwLastAttackMs = dwNowMs;
			rPh.dwActiveMs += dwStep;

			SAttackerStat& rStatHit = s_mapAttackers[dwPID];
			rStatHit.dwActiveMs += dwStep;
			rStatHit.dwLastSeenMs = dwNowMs;
		}
	}

	// Sahte can AKTIF saldiri suresine bagli ilerler; saniyelik dovus tiki ayni egriyi kullanir.
	rPh.iHpPct = ComputePhantomHpPct(rPh);

	if (!bExpired)
	{
		// Hedefleme paketinde HP% her zaman gider (SetTarget semantigi); saldirida ise
		// yalniz deger degistiyse. Hasar sayisi her saldirida gider.
		SendPhantomHp(ch, rPh, /*bForce=*/bTargetPkt);
		if (bAttack)
			SendPhantomHitNumber(ch, rPh);
	}

	// Esik: saldirganin phantom'lara harcadigi TOPLAM AKTIF saldiri suresi.
	// Zincir boyunca tasindigi icin "75sn dolmadan birak, yeni tasa gec" taktigi ise yaramaz.
	SAttackerStat& rStat = s_mapAttackers[dwPID];
	const bool bSustained =
		bAttack && bTrackedAttacker &&
		(rStat.dwActiveMs >= (DWORD)(c_iSustainLogSec * 1000));

	if (!bSustained || rStat.bFlagged)
		return true;	// esik yok / zaten loglandi: sessizce yut

	// --- surekli saldiri esigi asildi: ILK ve TEK kez ---
	rStat.bFlagged = true;
	rPh.bFlagged = true;

	const LPDESC desc = ch->GetDesc();
	const DWORD dwSustainSec = rStat.dwActiveMs / 1000;

	sys_err("PHANTOM_TRAP: surekli saldiri esigi asildi vid=%u vnum=%u pid=%u player=%s login=%s ip=%s hits=%u sure=%usn enforce=%d",
		dwVID, rPh.dwVnum, dwPID, ch->GetName(),
		desc->GetAccountTable().login, desc->GetHostName(),
		rPh.dwHitCount, dwSustainSec, g_bPhantomTrapEnforce ? 1 : 0);
	PhantomTrapLog("FLAG vid=%u vnum=%u map=%ld pid=%u player=%s login=%s ip=%s hits=%u sure=%usn enforce=%d",
		dwVID, rPh.dwVnum, rPh.lMapIndex, dwPID, ch->GetName(),
		desc->GetAccountTable().login, desc->GetHostName(),
		rPh.dwHitCount, dwSustainSec, g_bPhantomTrapEnforce ? 1 : 0);

	// GM asla cezalandirilmaz (log yeterli; stok client zaten buraya dusemez)
	if (ch->GetGMLevel() > GM_PLAYER)
		return true;

	if (g_bPhantomTrapEnforce)
	{
		// Emniyet valfi: saatlik ban tavani. vnum yanlislikla client-pack'e girerse
		// bu, kitlesel ban/DC'yi keser (log yine dusulur, ban/DC yapilmaz).
		const DWORD dwNowSec = (DWORD) get_global_time();
		if (dwNowSec - s_dwBanWindowStartSec >= 3600)
		{
			s_dwBanWindowStartSec = dwNowSec;
			s_iBansInWindow = 0;
		}

		if (s_iBansInWindow >= c_iMaxBansPerHour)
		{
			sys_err("PHANTOM_TRAP: ban tavani (%d/saat) doldu, ban ATLANDI pid=%u player=%s",
				c_iMaxBansPerHour, dwPID, ch->GetName());
			PhantomTrapLog("BAN-CAP (%d/saat) doldu - ban/DC atlandi pid=%u player=%s login=%s ip=%s",
				c_iMaxBansPerHour, dwPID, ch->GetName(),
				desc->GetAccountTable().login, desc->GetHostName());
			return true;	// log var, ban/DC YOK (guvenlik valfi)
		}

		++s_iBansInWindow;
		const bool bBlocked = BlockPhantomTrapAccount(ch);
		PhantomTrapLog("BLOCK%s pid=%u player=%s login=%s ip=%s hits=%u sure=%usn",
			bBlocked ? "" : "(SQL-FAIL)", dwPID, ch->GetName(),
			desc->GetAccountTable().login, desc->GetHostName(), rPh.dwHitCount, dwSustainSec);
		desc->SetPhase(PHASE_CLOSE);	// ban sonrasi aninda DC
	}

	return true;	// paket yutulur (Find zaten null donecekti, sessiz kal)
}

#endif
