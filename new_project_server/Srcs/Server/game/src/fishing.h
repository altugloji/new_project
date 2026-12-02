#ifndef __INC_FISHING_H
#define __INC_FISHING_H

#include "item.h"

namespace fishing
{
	enum
	{
		CAMPFIRE_MOB = 12000,
		FISHER_MOB = 9009,
		FISH_MIND_PILL_VNUM = 27610,
	};

	EVENTINFO(fishing_event_info)
	{
		DWORD	pid;
		int		step;
		DWORD	hang_time;
		int		fish_id;
		// fishing_guard (sahte vurus tuzagi):
		long	fake_wait;	// > 0: siradaki event sahte vurustur; deger = ondan sonraki gercek bekleme (pulse)
		DWORD	fake_time;	// sahte vurusun gonderildigi an (ms); 0 = bekleyen sahte vurus yok

		fishing_event_info()
		: pid(0)
		, step(0)
		, hang_time(0)
		, fish_id(0)
		, fake_wait(0)
		, fake_time(0)
		{
		}
	};

	extern void Initialize();
	extern LPEVENT CreateFishingEvent(LPCHARACTER ch);
	extern void Take(fishing_event_info* info, LPCHARACTER ch);
	extern void Simulation(int level, int count, int map_grade, LPCHARACTER ch);
	extern void UseFish(LPCHARACTER ch, LPITEM item);
	extern void Grill(LPCHARACTER ch, LPITEM item);

	extern bool RefinableRod(LPITEM rod);
	extern int RealRefineRod(LPCHARACTER ch, LPITEM rod);
}
#endif
//archive's 6b9a24beef838d9382c750a6b44ccdb4
