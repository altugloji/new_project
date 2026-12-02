WinterBellGrotto = {};

-- Every player-visible text of this dungeon is a client-side locale tag: LC(id, ...) builds
-- "[LC;id;arg1;arg2;...]" and each client replaces it with the line of that id in its own
-- locale/<lang>/locale_quest.txt (ids 229001-229151). Mob and item names are tags too: mob_name() /
-- item_name() return "[MN;vnum]" / "[IN;vnum]". The English text is quoted in the comment after
-- each call. LC normally comes from libraries/questlib_extra.lua; this is only a fallback.
LC = LC or function(id, ...)
	local s = "[LC;" .. id
	for i = 1, arg.n do
		s = s .. ";" .. arg[i]
	end
	return s .. "]"
end

WinterBellGrotto.GetData = function()
	if (WinterBellGrotto.data == nil) then
		WinterBellGrotto.data = {
			["dungeon_name"] = {
				["real"] = LC(229001), -- Winterbells Grotto
				["quest"] = "winterbellgrotto_zone"
			},

			["enter_mode"] = 3, -- [1 = party only, 2 = solo only, 3 = party + solo]
			["affect_clear_mode"] = 0, -- [0 = don't clear, 1 = only on entrance, 2 = only on rejoin, 3 = always]
			["regen_path"] = "data/dungeon/winterbellgrotto",
			["minimum_members"] = 2,

			["level"] = {["min"] = 50, ["max"] = 120},

			["inside_data"] = {
				["index"] = 229,
				["positions"] = {
					["base"] = {["x"] = 14592, ["y"] = 28160}, -- BasePosition from Setting.txt / 100
					["local"] = {["x"] = 193, ["y"] = 83},
				},
				["room_area"] = {["x"] = 1, ["y"] = 1}
			},

			-- Entrance: one shared map for all empires (Mount Sohan, map_n_snowm_01), because the villages run on
			-- different cores and d.new_jump creates the instance on the core the player is on. Map 229 must be
			-- on the same core as map 61. The entrance NPC 9720 stands at 790/630 in map_n_snowm_01/npc.txt.
			["outside_data"] = {
				["indexes"] = {
					[EMPIRES.SHINSOO] = 61,
					[EMPIRES.CHUNJO] = 61,
					[EMPIRES.JINNO] = 61
				},
				["names"] = { -- map name: id that already exists in the client's locale_quest.txt ("Mount Sohan")
					[EMPIRES.SHINSOO] = 2691,
					[EMPIRES.CHUNJO] = 2691,
					[EMPIRES.JINNO] = 2691
				},
				["positions"] = {
					["bases"] = { -- map_n_snowm_01 Setting.txt BasePosition / 100
						[EMPIRES.SHINSOO] = {["x"] = 3584, ["y"] = 1536},
						[EMPIRES.CHUNJO] = {["x"] = 3584, ["y"] = 1536},
						[EMPIRES.JINNO] = {["x"] = 3584, ["y"] = 1536}
					},
					["locals"] = { -- next to the entrance NPC, walkable cell checked in server_attr
						[EMPIRES.SHINSOO] = {["x"] = 790, ["y"] = 645},
						[EMPIRES.CHUNJO] = {["x"] = 790, ["y"] = 645},
						[EMPIRES.JINNO] = {["x"] = 790, ["y"] = 645}
					}
				}
			},

			["item_time_reset"] = 33107,
			["ticket"] = {["vnum"] = 33106, ["count"] = 10, ["all"] = true}, -- 10 Silver Bells from every member

			["mulled_wine"] = {
				["vnum"] = 33109,
				["cooldown"] = time_hour_to_sec(1), -- Time between two free Mulled Wine handouts from the entrance NPC (= one per run)
				["give_count"] = 3, -- Cups given per handout (the NPC tops the player up to this amount)
				["max_held"] = 3 -- A player can't get new ones while holding this many
			},

			["frost"] = {
				["enabled"] = 1, -- [0 = off, 1 = on]
				["max_stacks"] = 5,
				["damage_pcts"] = {5, 10, 20, 30, 40}, -- Player damage reduction (%) for stack 1, 2, 3, 4, 5
				["boss_only"] = 0, -- [0 = all monsters, 1 = only bosses and metin stones]
				["pulse_interval"] = {
					["floor1"] = 60, -- Seconds between +1 stack on the 1st floor
					["floor2"] = 45, -- ... on the main platform
					["frozen_bell"] = 20 -- ... after the Frostbell King froze the bell
				},
				["elixir"] = {["vnum"] = 33110, ["remove_stacks"] = 1}
			},

			["gift_data"] = {
				["normal"] = {["vnum"] = 8891, ["remove_stacks"] = 1}, -- Always good
				["golden"] = {["vnum"] = 8892, ["chance"] = 30, ["good_chance"] = 65, ["remove_stacks"] = 3, ["add_stacks"] = 2}, -- Gamble
				["spawn_interval"] = 45, -- Seconds between two random gift drops
				["spawn_count"] = 2, -- Gifts per drop
				["spawn_radius"] = 10, -- Gifts land randomly within this radius around a random area
				["expire_time"] = 20, -- Gift not destroyed in time -> whole party gets "expire_frost" stacks
				["expire_frost"] = 1,
				["areas"] = { -- Centers of the areas where random gifts can land, per floor (used when there is no current target)
					[1] = {
						{["x"] = 141, ["y"] = 132},
						{["x"] = 144, ["y"] = 76},
						{["x"] = 182, ["y"] = 134},
						{["x"] = 162, ["y"] = 125}
					},
					[2] = {
						{["x"] = 139, ["y"] = 232},
						{["x"] = 171, ["y"] = 233},
						{["x"] = 171, ["y"] = 263},
						{["x"] = 138, ["y"] = 264}
					}
				}
				-- Random gifts land next to the current target, see WinterBellGrotto.GetGiftAreas():
				--   floor 1: stage 1 = whole floor, stage 2 = alive metin stones, stage 3 = boss
				--   floor 2: stage 1 = alive stones, stage 2+ = boss
			},

			["1floor_regen"] = "1floor_regen.txt",

			["1floor_stones_data"] = {
				["vnum"] = 8888,
				["stoneskin_hp_percent"] = 50, -- Each stone gets the stoneskin at this HP
				["stoneskin_damage_mul"] = 0.7, -- Damage the stone takes with the stoneskin (0.7 = -30 %)
				["positions"] = {
					{["x"] = 141, ["y"] = 132, ["dir"] = 1},
					{["x"] = 144, ["y"] = 76, ["dir"] = 1},
					{["x"] = 182, ["y"] = 134, ["dir"] = 1}
				}
			},

			["1floor_boss_data"] = {
				["vnum"] = 5743,
				["position"] = {["x"] = 162, ["y"] = 125, ["dir"] = 1},
				["gifts_hp_percent"] = 70, -- Drops "gifts_count" gifts around itself
				["gifts_count"] = 3,
				["gifts_radius"] = 6,
				["frost_hp_percent"] = 40, -- Whole party gets "frost_add" stacks + a monster wave
				["frost_add"] = 1,
				["wave_regen"] = "1floor_boss_wave.txt",
				["death_gifts_count"] = 3 -- Gifts dropped on death (last chance before the descent)
			},

			["descend_data"] = {
				["time"] = 12, -- Seconds after the boss death before the descent (time to break the last gifts)
				["position"] = {["x"] = 154, ["y"] = 225} -- Arrival on the main platform
			},

			["bell_data"] = {
				["vnum"] = 9722,
				["frozen_vnum"] = 9723, -- Replaces the bell when the Frostbell King freezes it
				["position"] = {["x"] = 154, ["y"] = 272, ["dir"] = 1},
				["cooldown"] = 90, -- Seconds between two rings
				["wave_regen"] = "2floor_bell_wave.txt", -- Only when the ring removes the Frost
				["hint_effect"] = "d:/ymir work/effect/plechito/npc/christmas2026/correct_stone_arrow.mse",
				["motion_index"] = 0, -- SPECIAL motion (chiming.msa) played on every ring
				["shell_hint_effect"] = "d:/ymir work/effect/plechito/npc/christmas2026/correct_stone_arrow.mse" -- Shown on the bell when the King hides in the ice shell ("" = none)
			},

			["2floor_stones_data"] = {
				["vnum"] = 8890,
				["wrong_frost"] = 1, -- Wrong stone: whole party gets this many stacks
				["wrong_regen"] = "2floor_wrong_stone_%d.txt", -- Wrong stone: monster wave, %d = stone number (1-4)
				["positions"] = {
					{["x"] = 139, ["y"] = 232, ["dir"] = 1},
					{["x"] = 171, ["y"] = 233, ["dir"] = 1},
					{["x"] = 171, ["y"] = 263, ["dir"] = 1},
					{["x"] = 138, ["y"] = 264, ["dir"] = 1}
				}
			},

			["2floor_boss_data"] = {
				["vnum"] = 5742,
				["position"] = {["x"] = 154, ["y"] = 248, ["dir"] = 1},
				["gifts_hp_percent"] = 60, -- Drops "gifts_count" gifts around itself
				["gifts_count"] = 4,
				["gifts_radius"] = 8,
				["roots_hp_percent"] = 30, -- Monster wave, the boss is immune until the wave is dead
				["roots_regen"] = "2floor_boss_wave.txt"
			},

			["final_boss_data"] = {
				["vnum"] = 5744,
				["position"] = {["x"] = 154, ["y"] = 248, ["dir"] = 1},
				["spawn_delay"] = 10, -- Seconds after the 2nd boss death
				["wave_hp_percent"] = 75,
				["wave_regen"] = "2floor_final_wave.txt",
				["shell_hp_percent"] = 50, -- Ice shell: immune until somebody rings the bell (works even during the bell cooldown)
				["shell_attack_mul"] = 1.15, -- Attack after the shell breaks (1.15 = +15 %)
				["freeze_bell_hp_percent"] = 25 -- Freezes the bell until the end, Frost pulse gets faster
			},

			["frost_shot"] = {
				["interval_min"] = 30, -- Seconds between two casts (random min..max)
				["interval_max"] = 45,
				["cast_time"] = 5, -- Loading bar length
				["ward_item"] = 33109, -- Mulled Wine blocks the cast
				["slow_duration"] = 7,
				["mov_speed_pct"] = -70, -- % of the current movement speed
				["att_speed_pct"] = -70, -- % of the current attack speed
				["shot_effect"] = "d:/ymir work/effect/plechito/monster/christmas2026/boss_final_frost_shot.mse" -- Played on the boss when the shot is released, after the cast ("" = none)
			},

			["bonus_floor"] = {
				["enabled"] = 1, -- [0 = off, 1 = on]
				["time_limit"] = time_min_to_sec(10), -- Dungeon must be completed within this time to unlock the bonus floor
				["duration"] = time_min_to_sec(3), -- Time to destroy the bonus stones
				["stone_vnum"] = 8889, -- Spawned on the positions of "2floor_stones_data"
				["exit_time"] = 10 -- Seconds after the last bonus stone before everyone is teleported out
			},

			["reward_chest_data"] = {
				["vnum"] = 9721,
				["position"] = {["x"] = 154, ["y"] = 248, ["dir"] = 1}, -- Where the Frostbell King stood
				["content"] = {["vnum"] = 33108, ["quantity"] = 1}
			},

			["starting_time"] = 10,
			["phase_check_interval"] = 2,
			["show_remaining_monsters"] = 15, -- Stage 1: "Remaining monsters" notice when this many or less are left (0 = never)
			["next_floor_time"] = 5,

			["time_out"] = time_min_to_sec(20), -- Time limit
			["time_out_step"] = time_min_to_sec(2), -- "Time remaining" notices interval.

			["out_room"] = time_min_to_sec(1), -- Time before the players get warped out of the dungeon after completing it
			["entrance_timer"] = time_hour_to_sec(1), -- Time the players will need to wait after entering the dungeon to do it again
		};
	end -- if

	return WinterBellGrotto.data;
end -- function

-- Localised duration as ONE client-side tag ("5 min 10 sec" / "5 dakika 10 saniye").
-- Used as an argument of other tags, so the texts of these ids must not contain ; [ ].
WinterBellGrotto.TimeText = function(sec)
	sec = math.max(0, math.floor(sec));
	local hours = math.floor(sec / 3600);
	local minutes = math.floor(math.mod(sec, 3600) / 60);
	local seconds = math.mod(sec, 60);

	if (hours > 0) then
		if (minutes > 0) then
			return LC(229008, hours, minutes); -- %d h %d min
		end -- if

		return LC(229007, hours); -- %d h

	elseif (minutes > 0) then
		if (seconds > 0) then
			return LC(229006, minutes, seconds); -- %d min %d sec
		end -- if

		return LC(229005, minutes); -- %d min
	end -- if/elseif

	return LC(229004, seconds); -- %d sec
end -- function

WinterBellGrotto.IsDungeonBlockedByGM = function()
	return game.get_event_flag(string.format("%s_block", WinterBellGrotto.GetData()["dungeon_name"]["quest"])) == 1;
end -- function

WinterBellGrotto.CheckEntrance = function()
	local data = WinterBellGrotto.GetData();
	if (WinterBellGrotto.IsDungeonBlockedByGM() and not pc.is_gm()) then
		say_reward(LC(229009)) -- The dungeon is currently in maintenance. Wait for a GM to announce its re-opening.
		return false;

	elseif (not WinterBellGrotto.IsInCorrectMapToWarp()) then
		say_reward(LC(229010)) -- To request access to the dungeon you must be inside the correct map.
		say_reward(LC(229011, LC(data["outside_data"]["names"][pc.get_empire()]))) -- Correct map: %s.
		return false;
	end -- if/elseif

	if (party.is_party()) then
		-- In party
		if (data["enter_mode"] == 2) then
			say_reward(LC(229012)) -- To request access to the dungeon you must leave the group.
			return false;

		elseif (not party.is_leader()) then
			say_reward(LC(229013)) -- To request access to the dungeon you must be the leader of the group.
			return false;

		elseif (party.get_near_count() ~= party_get_member_count()) then
			say_reward(LC(229014)) -- To request access to the dungeon every member has to be online and close to me.
			return false;
		end -- if/elseif

		local is_party_size_too_small = is_valid_num_field(data["minimum_members"]) and party_get_member_count() < data["minimum_members"];
		if (is_party_size_too_small) then
			say_reward(LC(229015, data["minimum_members"])) -- To request access to the dungeon the group needs at least %d members.
			return false;
		end -- if
	else
		-- In solo
		if (data["enter_mode"] == 1) then
			say_reward(LC(229016)) -- To request access to the dungeon you must be part of a group.
			return false;
		end -- if
	end -- if/elseif/else

	return true;
end -- function

WinterBellGrotto.ShowDungeonState = function()
	color_say("orange", LC(229017)) -- Dungeon state:
	if (WinterBellGrotto.IsDungeonBlockedByGM()) then
		color_say("red", LC(229018)) -- - The entrances are closed.
	else
		color_say("lightgreen", LC(229019)) -- - The entrances are open.
	end -- if/else
end  -- function

WinterBellGrotto.LockDungeon = function()
	say_title(string.format("%s:[ENTER]", mob_name(npc.get_race())))

	game.set_event_flag(string.format("%s_block", WinterBellGrotto.GetData()["dungeon_name"]["quest"]), 1);
	say(LC(229020)) -- The dungeon has been closed.
end -- function

WinterBellGrotto.UnlockDungeon = function()
	say_title(string.format("%s:[ENTER]", mob_name(npc.get_race())))

	game.set_event_flag(string.format("%s_block", WinterBellGrotto.GetData()["dungeon_name"]["quest"]), 0);
	say(LC(229021)) -- The dungeon has been opened.
end -- function

WinterBellGrotto.ResetPartyTimers = function()
	say_title(string.format("%s:[ENTER]", mob_name(npc.get_race())))

	for _, pid in ipairs(party_get_member_pids()) do
		q.begin_other_pc_block(pid);
		--
		pc.setf(WinterBellGrotto.GetData()["dungeon_name"]["quest"], "entrance_timer", 0);
		--
		q.end_other_pc_block();
	end -- for

	say(LC(229022)) -- Your party's entrance timers have been reset.
end -- function

WinterBellGrotto.ResetTimer = function()
	say_title(string.format("%s:[ENTER]", mob_name(npc.get_race())))

	pc.setf(WinterBellGrotto.GetData()["dungeon_name"]["quest"], "entrance_timer", 0);
	say(LC(229023)) -- The entrance timer has been reset.
end -- function

WinterBellGrotto.GetRequisites = function()
	local data = WinterBellGrotto.GetData();
	local requisites = {
		[1] = {
			["str"] = LC(229024, data["level"]["min"], data["level"]["max"]), -- Minimum level: %d, Maximum level: %d
			["check"] = pc.get_level() < data["level"]["min"] or pc.get_level() > data["level"]["max"]
		},
		[2] = {
			["str"] = LC(229025), -- If you just traded, you gotta wait 10 seconds
			["check"] = not pc.can_warp()
		},
	};

	local ticket_data = data["ticket"];
	if (is_valid_table_field(ticket_data) and is_valid_num_field(ticket_data["vnum"])) then
		table.insert(requisites,
			{
				["str"] = LC((ticket_data["all"] and party.is_party()) and 229026 or 229027, ticket_data["count"], item_name(ticket_data["vnum"])), -- Every member needs %dx %s / You need %dx %s
				["check"] = (ticket_data["all"] or party.is_leader() or not party.is_party()) and pc.count_item(ticket_data["vnum"]) < ticket_data["count"] or false
			}
		);
	end -- if

	return requisites;
end -- function

WinterBellGrotto.ShowRequisites = function()
	local requisites = WinterBellGrotto.GetRequisites();

	color_say("orange", LC(229028)) -- Requisites:
	if (table_get_count(requisites) == 0) then
		say_reward(LC(229029)); -- 1. No restrictions.
		return;
	end -- if

	for index, requisite in ipairs(requisites) do
		say_reward(string.format("%d. %s;", index, requisite["str"]))
	end -- for
end  -- function

WinterBellGrotto.CheckRequisites = function()
	local missing_list = {};
	local requisites = WinterBellGrotto.GetRequisites();

	if (party.is_party()) then
		if (table_get_count(requisites) == 0) then
			return true;
		end -- if

		for _, pid in ipairs(party_get_member_pids()) do
			q.begin_other_pc_block(pid);
			--
			requisites = WinterBellGrotto.GetRequisites(); -- need to redefine cause of different pc instance.
			for index, requisite in ipairs(requisites) do
				if (requisite["check"]) then
					if (missing_list[pid] == nil) then
						missing_list[pid] = {["name"] = pc.get_name(), ["mis_req"] = {}};
					end -- if

					table.insert(missing_list[pid]["mis_req"], index);
				end -- if
			end -- for
			--
			q.end_other_pc_block();
		end -- for

		if (table_get_count(missing_list) == 0) then
			color_say("lightgreen", LC(229030)) -- The group meets all the requirements.
			return true;
		end -- if

		say_title(LC(229031)) -- The following members don't meet the requirements:
		for _, data in pairs(missing_list) do
			say(string.format("- %s: %s;", data["name"], table.concat(data["mis_req"], ", ")))
		end -- for
		say("")
	else
		if (table_get_count(requisites) == 0) then
			return true;
		end -- if

		local missing_requisites = {};
		for index, requisite in ipairs(requisites) do
			if (requisite["check"]) then
				table.insert(missing_requisites, index);
			end -- if
		end -- for

		if (table_get_count(missing_requisites) == 0) then
			color_say("lightgreen", LC(229032)) -- You meet all the requirements.
			return true;
		end -- if

		say_title(LC(229033)) -- You don't meet the following requirements:
		say(string.format("- %s: %s;[ENTER]", pc.get_name(), table.concat(missing_requisites, ", ")))
	end -- if/else

	return false;
end -- function

WinterBellGrotto.CheckPlayerRequisites = function(include_messages)
	local requisites = WinterBellGrotto.GetRequisites();
	if (table_get_count(requisites) == 0) then
		return true;
	end -- if

	local missing_requisites = {};
	for index, requisite in ipairs(requisites) do
		if (requisite["check"]) then
			table.insert(missing_requisites, index);
		end -- if
	end -- for

	if (table_get_count(missing_requisites) == 0) then
		if (include_messages) then
			color_say("lightgreen", LC(229032)) -- You meet all the requirements.
		end -- if
		return true;
	end -- if

	if (include_messages) then
		say_title(LC(229033)) -- You don't meet the following requirements:
		say(string.format("- %s: %s;[ENTER]", pc.get_name(), table.concat(missing_requisites, ", ")))
	end -- if

	return false;
end -- function

WinterBellGrotto.InMap = function()
	return pc.get_map_index() == WinterBellGrotto.GetData()["inside_data"]["index"];
end -- function

WinterBellGrotto.IsInCorrectMapToWarp = function()
	return pc.get_map_index() == WinterBellGrotto.GetData()["outside_data"]["indexes"][pc.get_empire()];
end -- function

WinterBellGrotto.InDungeon = function()
	return InDungeon(WinterBellGrotto.GetData()["inside_data"]["index"]);
end -- function

WinterBellGrotto.MakeDungeon = function()
	local data = WinterBellGrotto.GetData();
	if (data["affect_clear_mode"] == 1 or data["affect_clear_mode"] == 3) then
		affect.remove_good();
	end -- if

	local inside_data = data["inside_data"];
	local inside_index, inside_base, inside_pos = inside_data["index"], inside_data["positions"]["base"],
		inside_data["positions"]["local"];
	if (party.is_party()) then
		notice_all(LC(229034, pc.get_name(), data["dungeon_name"]["real"])) -- [Dungeon Notice]: %s and their party entered the `%s`.
		d.new_jump_party(
			inside_index,
			inside_base["x"] + inside_pos["x"],
			inside_base["y"] + inside_pos["y"]
		);
	else
		if (data["enter_mode"] == 2) then
			notice_all(LC(229035, pc.get_name(), data["dungeon_name"]["real"])) -- [Dungeon Notice] %s entered the `%s`.
		else
			notice_all(LC(229036, pc.get_name(), data["dungeon_name"]["real"])) -- [Dungeon Notice] %s entered the `%s` alone.
		end -- if/else

		d.new_jump(
			inside_index,
			(inside_base["x"] + inside_pos["x"]) * 100,
			(inside_base["y"] + inside_pos["y"]) * 100
		);
	end -- if/elseif/else
end  -- function

WinterBellGrotto.CheckTimers = function()
	local data = WinterBellGrotto.GetData();
	local current_time, re_enter_time = get_time(), 0;

	if (party.is_party()) then
		local unable_table = {};
		for _, pid in ipairs(party_get_member_pids()) do
			q.begin_other_pc_block(pid);
			--
			re_enter_time = pc.getf(data["dungeon_name"]["quest"], "entrance_timer");
			if (current_time < re_enter_time) then
				table.insert(unable_table, {["name"] = pc.get_name(), ["time"] = re_enter_time});
			end -- if
			--
			q.end_other_pc_block();
		end -- for

		if (table_get_count(unable_table) == 0) then
			return true;
		end -- if

		say_reward(LC(229037)) -- The following members recently completed the dungeon; they'll need to wait longer:
		for _, player_data in ipairs(unable_table) do
			say(string.format("- %s: %s;", player_data["name"], WinterBellGrotto.TimeText(player_data["time"] - current_time)))
		end -- for
		say("")
	else
		re_enter_time = pc.getf(data["dungeon_name"]["quest"], "entrance_timer");
		if (current_time >= re_enter_time) then
			return true;
		end -- if

		say_reward(LC(229038)) -- You've recently completed the dungeon. You'll need to wait longer.
		say_reward(LC(229039, WinterBellGrotto.TimeText(re_enter_time - current_time))) -- Time remaining: %s.
	end -- if/else

	return false;
end -- function

--[[
	Functions below used for dynamic window length.
]]

WinterBellGrotto.GetNoRequisiteNum = function()
	local missing_num = 0;
	local requisites = nil;

	if (party.is_party()) then
		for _, pid in ipairs(party_get_member_pids()) do
			q.begin_other_pc_block(pid);
			--
			requisites = WinterBellGrotto.GetRequisites();
			for _, requisite in ipairs(requisites) do
				if (requisite["check"]) then
					missing_num = missing_num + 1;
					break;
				end -- if
			end -- for
			--
			q.end_other_pc_block();
		end -- for
	else
		requisites = WinterBellGrotto.GetRequisites();
		for _, requisite in ipairs(requisites) do
			if (requisite["check"]) then
				return 1;
			end -- if
		end -- for
	end -- if/else

	return 0;
end -- function

WinterBellGrotto.GetAdditionalWindowLength = function()
	local requisites_num = table_get_count(WinterBellGrotto.GetRequisites());
	local no_meet_num = WinterBellGrotto.GetNoRequisiteNum();
	local allowed_num = 9;
	local additional_length = 16;

	if (requisites_num + no_meet_num > allowed_num) then
		return additional_length * (requisites_num + no_meet_num - allowed_num);
	end -- if

	return 0;
end -- function

--[[
	Frost.
]]

-- Name of the final boss as players see it (mob_names).
WinterBellGrotto.KingName = function()
	return mob_name(WinterBellGrotto.GetData()["final_boss_data"]["vnum"]);
end -- function

WinterBellGrotto.IsFrostEnabled = function()
	return WinterBellGrotto.GetData()["frost"]["enabled"] == 1;
end -- function

WinterBellGrotto.BindFrost = function(restore_stacks)
	if (not WinterBellGrotto.IsFrostEnabled()) then
		return;
	end -- if

	local frost = WinterBellGrotto.GetData()["frost"];
	pc.frost_init(frost["max_stacks"], frost["damage_pcts"], frost["boss_only"]);

	if (restore_stacks) then
		local stacks = d.getf(string.format("frost_stacks_%d", pc.get_player_id()));
		if (is_valid_num_field(stacks) and stacks > 0) then
			pc.frost_set_stacks(stacks);
		end -- if
	end -- if
end -- function

WinterBellGrotto.SaveFrost = function()
	if (not WinterBellGrotto.IsFrostEnabled()) then
		return;
	end -- if

	d.setf(string.format("frost_stacks_%d", pc.get_player_id()), pc.frost_get_stacks());
	pc.frost_reset();
end -- function

WinterBellGrotto.UseFrostElixir = function()
	if (not WinterBellGrotto.InDungeon()) then
		syschat(LC(229040)) -- I can't use this outside the dungeon.
		return;
	end -- if

	if (not WinterBellGrotto.IsFrostEnabled() or d.getf("dungeon_complete") == 1) then
		syschat(LC(229041)) -- The frost has no power here.
		return;
	end -- if

	if (pc.frost_get_stacks() <= 0) then
		syschat(LC(229042)) -- You are not frozen.
		return;
	end -- if

	local elixir = WinterBellGrotto.GetData()["frost"]["elixir"];
	item.set_count(item.get_count() - 1);

	local stacks = pc.frost_remove_stacks(elixir["remove_stacks"]);
	d.setf(string.format("frost_stacks_%d", pc.get_player_id()), stacks);

	if (stacks <= 0) then
		syschat(LC(229043)) -- The warmth spreads through you. The frost is gone.
	else
		syschat(LC(229044, stacks)) -- You feel warmer. Frost: %d.
	end -- if/else
end -- function

--[[
	Gifts.
]]

WinterBellGrotto.SpawnGift = function(golden, x, y, radius)
	local gift_data = WinterBellGrotto.GetData()["gift_data"];
	local vnum = golden and gift_data["golden"]["vnum"] or gift_data["normal"]["vnum"];

	local vid = d.spawn_mob(vnum, x, y, radius);
	if (not is_valid_num_field(vid) or vid == 0) then
		return;
	end -- if

	local gift_id = d.getf("gift_count") + 1;
	d.setf("gift_count", gift_id);
	if (d.getf("gift_first") == 0) then
		d.setf("gift_first", gift_id);
	end -- if

	d.set_unique(string.format("gift_%d", gift_id), vid);
	d.setf(string.format("gift_vid_%d", gift_id), vid);
	d.setf(string.format("gift_time_%d", gift_id), get_time());
	d.setf("gifts_alive", d.getf("gifts_alive") + 1);
end -- function

-- allow_golden = false -> only normal (always good) gifts.
WinterBellGrotto.SpawnGifts = function(x, y, count, radius, allow_golden)
	local golden_chance = WinterBellGrotto.GetData()["gift_data"]["golden"]["chance"];
	for _ = 1, count do
		WinterBellGrotto.SpawnGift(allow_golden and number(1, 100) <= golden_chance, x, y, radius);
	end -- for
end -- function

-- Where random gifts land: next to what the party is fighting right now.
WinterBellGrotto.GetGiftAreas = function()
	local data = WinterBellGrotto.GetData();
	local floor, stage = d.getf("dungeon_floor"), d.getf("dungeon_stage");
	local areas = {};

	if (floor == 1 and stage == 2) then
		for index, pos in ipairs(data["1floor_stones_data"]["positions"]) do
			if (d.getf(string.format("stone_dead_%d", index)) == 0) then
				table.insert(areas, pos);
			end -- if
		end -- for

	elseif (floor == 1 and stage == 3) then
		table.insert(areas, data["1floor_boss_data"]["position"]);

	elseif (floor == 2 and stage == 1) then
		for index, pos in ipairs(data["2floor_stones_data"]["positions"]) do
			if (d.getf(string.format("stone2_dead_%d", index)) == 0) then
				table.insert(areas, pos);
			end -- if
		end -- for

	elseif (floor == 2) then
		table.insert(areas, data["2floor_boss_data"]["position"]);
	end -- if/elseif

	if (table.getn(areas) == 0) then
		areas = data["gift_data"]["areas"][floor];
	end -- if

	return areas;
end -- function

WinterBellGrotto.SpawnRandomGifts = function()
	local gift_data = WinterBellGrotto.GetData()["gift_data"];
	local areas = WinterBellGrotto.GetGiftAreas();
	if (not is_valid_table_field(areas)) then
		return;
	end -- if

	for _ = 1, gift_data["spawn_count"] do
		local area = areas[number(1, table.getn(areas))];
		WinterBellGrotto.SpawnGifts(area["x"], area["y"], 1, gift_data["spawn_radius"], true);
	end -- for
end -- function

-- Marks the gift as finished and keeps the alive counter right. Returns false if it was already finished.
WinterBellGrotto.FinishGift = function(gift_id)
	local done_qf = string.format("gift_done_%d", gift_id);
	if (d.getf(done_qf) == 1) then
		return false;
	end -- if

	d.setf(done_qf, 1);
	d.setf("gifts_alive", math.max(0, d.getf("gifts_alive") - 1));
	return true;
end -- function

WinterBellGrotto.FindGiftId = function(vid)
	for gift_id = math.max(1, d.getf("gift_first")), d.getf("gift_count") do
		if (d.getf(string.format("gift_done_%d", gift_id)) == 0 and d.getf(string.format("gift_vid_%d", gift_id)) == vid) then
			return gift_id;
		end -- if
	end -- for

	return 0;
end -- function

-- Kill event: the player who destroyed the gift gets its effect.
WinterBellGrotto.OpenGift = function(golden)
	local gift_id = WinterBellGrotto.FindGiftId(npc.get_vid());
	if (gift_id > 0) then
		WinterBellGrotto.FinishGift(gift_id);
	end -- if

	if (not WinterBellGrotto.IsFrostEnabled() or d.getf("dungeon_complete") == 1) then
		return;
	end -- if

	local gift_data = WinterBellGrotto.GetData()["gift_data"];
	local stacks = 0;

	if (not golden) then
		stacks = pc.frost_remove_stacks(gift_data["normal"]["remove_stacks"]);
		big_notice(LC(229045, gift_data["normal"]["remove_stacks"], stacks)) -- A warm gift! Frost -%d (%d).

	elseif (number(1, 100) <= gift_data["golden"]["good_chance"]) then
		stacks = pc.frost_remove_stacks(gift_data["golden"]["remove_stacks"]);
		big_notice(LC(229046, gift_data["golden"]["remove_stacks"], stacks)) -- Golden gift: pure warmth! Frost -%d (%d).
		d.notice(LC(229047, pc.get_name())) -- <Dungeon> %s opened a golden gift full of warmth!

	else
		stacks = pc.frost_add_stacks(gift_data["golden"]["add_stacks"]);
		big_notice(LC(229048, gift_data["golden"]["add_stacks"], stacks)) -- Golden gift: a lump of coal... Frost +%d (%d).
		d.notice(LC(229049, pc.get_name())) -- <Dungeon> %s opened a golden gift... it was coal!
	end -- if/elseif/else

	d.setf(string.format("frost_stacks_%d", pc.get_player_id()), stacks);
end -- function

-- Server timer: removes gifts that were not destroyed in time and punishes the party.
WinterBellGrotto.CheckGifts = function()
	local gift_data = WinterBellGrotto.GetData()["gift_data"];
	local first, last = math.max(1, d.getf("gift_first")), d.getf("gift_count");
	local expired, cur_time = 0, get_time();

	for gift_id = first, last do
		if (d.getf(string.format("gift_done_%d", gift_id)) == 0) then
			local unique_key = string.format("gift_%d", gift_id);
			if (d.is_unique_dead(unique_key)) then
				WinterBellGrotto.FinishGift(gift_id); -- destroyed without a player (should not happen)

			elseif (cur_time - d.getf(string.format("gift_time_%d", gift_id)) >= gift_data["expire_time"]) then
				d.purge_unique(unique_key);
				WinterBellGrotto.FinishGift(gift_id);
				expired = expired + 1;
			end -- if/elseif
		end -- if
	end -- for

	-- Skip the finished gifts next time.
	while (first <= last and d.getf(string.format("gift_done_%d", first)) == 1) do
		first = first + 1;
	end -- while
	d.setf("gift_first", first);

	if (expired > 0 and WinterBellGrotto.IsFrostEnabled() and d.getf("dungeon_complete") == 0) then
		d.frost_add_all(expired * gift_data["expire_frost"]);
		d.big_notice(LC(229050, expired, expired * gift_data["expire_frost"])) -- <Dungeon> %d gift(s) froze over! Everyone gets +%d Frost.
	end -- if
end -- function

-- Removes every gift still on the ground (no punishment).
WinterBellGrotto.PurgeGifts = function()
	for gift_id = math.max(1, d.getf("gift_first")), d.getf("gift_count") do
		if (d.getf(string.format("gift_done_%d", gift_id)) == 0) then
			local unique_key = string.format("gift_%d", gift_id);
			if (not d.is_unique_dead(unique_key)) then
				d.purge_unique(unique_key);
			end -- if
			WinterBellGrotto.FinishGift(gift_id);
		end -- if
	end -- for

	d.setf("gifts_alive", 0);
end -- function

--[[
	Mulled Wine (entrance NPC).
]]

WinterBellGrotto.GiveMulledWine = function()
	local data = WinterBellGrotto.GetData();
	local wine = data["mulled_wine"];

	say_title(string.format("%s:[ENTER]", mob_name(npc.get_race())))

	local held = pc.count_item(wine["vnum"]);
	if (held >= wine["max_held"]) then
		say(LC(229051)) -- You already have enough Mulled Wine. Drink it in the grotto first.
		return;
	end -- if

	local next_time = pc.getf(data["dungeon_name"]["quest"], "mulled_wine_time");
	if (get_time() < next_time) then
		say(LC(229052)) -- The wine is still warming up.
		say_reward(LC(229053, WinterBellGrotto.TimeText(next_time - get_time()))) -- Come back in %s.
		return;
	end -- if

	pc.setf(data["dungeon_name"]["quest"], "mulled_wine_time", get_time() + wine["cooldown"]);
	local amount = math.min(wine["give_count"], wine["max_held"] - held);
	pc.give_item2(wine["vnum"], amount);
	say(LC(229054, amount)) -- Here, take %d cup(s) of hot Mulled Wine.
	say(LC(229055, WinterBellGrotto.KingName())) -- Each cup protects your party from one Frost Shot of the %s.
end -- function

-- Stops every running dungeon timer of this instance (time out / dungeon end).
WinterBellGrotto.ClearTimers = function(instance_index)
	clear_server_timer("winterbellgrotto_frost_pulse", instance_index);
	clear_server_timer("winterbellgrotto_gift_spawn", instance_index);
	clear_server_timer("winterbellgrotto_gift_check", instance_index);
	clear_server_timer("winterbellgrotto_1floor_monster_check", instance_index);
	clear_server_timer("winterbellgrotto_1floor_hp_check", instance_index);
	clear_server_timer("winterbellgrotto_1floor_descend", instance_index);
	clear_server_timer("winterbellgrotto_2floor_hp_check", instance_index);
	clear_server_timer("winterbellgrotto_final_spawn", instance_index);
	clear_server_timer("winterbellgrotto_frost_shot", instance_index);
	clear_server_timer("winterbellgrotto_frost_shot_release", instance_index);
	clear_server_timer("winterbellgrotto_bell_ready", instance_index);
	clear_server_timer("winterbellgrotto_bonus_window", instance_index);
end -- function

-- Restarts the Frost pulse with a new interval (floor change / frozen bell).
WinterBellGrotto.SetFrostPulse = function(interval, instance_index)
	if (not WinterBellGrotto.IsFrostEnabled()) then
		return;
	end -- if

	clear_server_timer("winterbellgrotto_frost_pulse", instance_index);
	server_loop_timer("winterbellgrotto_frost_pulse", interval, instance_index);
end -- function

--[[
	Floor 2: bell, stones, Frost Shot.
]]

WinterBellGrotto.IsBellReady = function()
	return d.getf("bell_frozen") == 0 and get_time() >= d.getf("bell_ready_time");
end -- function

-- Plays the chime and starts the cooldown.
WinterBellGrotto.RingBell = function()
	local bell_data = WinterBellGrotto.GetData()["bell_data"];
	d.setf("bell_ready_time", get_time() + bell_data["cooldown"]);
	d.unique_motion("bell", bell_data["motion_index"]);

	-- Tell the party when it can ring again
	clear_server_timer("winterbellgrotto_bell_ready", d.get_map_index());
	server_timer("winterbellgrotto_bell_ready", bell_data["cooldown"], d.get_map_index());
end -- function

-- (Re)spawns the bell NPC. d.kill_all() kills NPCs too, so this runs after every clear on the platform.
WinterBellGrotto.SpawnBell = function()
	if (d.getf("bell_frozen") == 1) then
		return;
	end -- if

	if (d.getf("bell_spawned") == 1 and not d.is_unique_dead("bell")) then
		return;
	end -- if

	d.setf("bell_spawned", 1);

	local bell_data = WinterBellGrotto.GetData()["bell_data"];
	local pos = bell_data["position"];
	local vid = d.spawn_mob_dir(bell_data["vnum"], pos["x"], pos["y"], pos["dir"]);
	d.set_unique("bell", vid);
end -- function

-- Removes gifts and every monster on the floor, keeps the bell.
WinterBellGrotto.ClearPlatform = function()
	WinterBellGrotto.PurgeGifts();
	d.clear_regen();
	d.kill_all();
	WinterBellGrotto.SpawnBell();
end -- function

WinterBellGrotto.FreezeBell = function()
	local bell_data = WinterBellGrotto.GetData()["bell_data"];
	d.setf("bell_frozen", 1);

	if (d.getf("bell_spawned") == 1 and not d.is_unique_dead("bell")) then
		d.purge_unique("bell");
	end -- if

	local pos = bell_data["position"];
	local vid = d.spawn_mob_dir(bell_data["frozen_vnum"], pos["x"], pos["y"], pos["dir"]);
	d.set_unique("bell_frozen", vid);
end -- function

-- Ends the current Frost Shot cast (boss died / dungeon end) and hides the loading bar.
WinterBellGrotto.StopFrostShot = function(instance_index)
	clear_server_timer("winterbellgrotto_frost_shot", instance_index);
	clear_server_timer("winterbellgrotto_frost_shot_release", instance_index);
	d.setf("frost_shot_casting", 0);
	cmdchat_in_map0(d.get_map_index(), "cast_bar 0");
end -- function

WinterBellGrotto.ScheduleFrostShot = function(instance_index)
	local fs = WinterBellGrotto.GetData()["frost_shot"];
	server_timer("winterbellgrotto_frost_shot", number(fs["interval_min"], fs["interval_max"]), instance_index);
end -- function

WinterBellGrotto.UseMulledWine = function()
	if (not WinterBellGrotto.InDungeon()) then
		syschat(LC(229056, WinterBellGrotto.KingName())) -- Save it for the Frost Shot of the %s.
		return;
	end -- if

	if (d.getf("frost_shot_casting") ~= 1) then
		syschat(LC(229057)) -- There is nothing to protect against right now.
		return;
	end -- if

	if (d.getf("frost_shot_warded") == 1) then
		syschat(LC(229058)) -- The party is already protected.
		return;
	end -- if

	d.setf("frost_shot_warded", 1);
	item.set_count(item.get_count() - 1);
	d.notice(LC(229059, pc.get_name())) -- <Dungeon> %s drank the Mulled Wine and protected the party against the Frost Shot!
end -- function

--[[
	Bonus floor (after a fast completion).
]]

WinterBellGrotto.CanStartBonusFloor = function()
	local bonus = WinterBellGrotto.GetData()["bonus_floor"];
	if (bonus["enabled"] ~= 1 or d.getf("dungeon_complete") ~= 1 or d.getf("bonus_started") == 1) then
		return false;
	end -- if

	return d.getf("completion_time") - d.getf("start_time") <= bonus["time_limit"];
end -- function

WinterBellGrotto.StartBonusFloor = function()
	local data = WinterBellGrotto.GetData();
	local bonus = data["bonus_floor"];
	local instance_index = d.get_map_index();

	d.setf("bonus_started", 1);

	-- The dungeon doesn't close after 1 minute anymore, the bonus timer takes over.
	clear_server_timer("winterbellgrotto_out_room", instance_index);
	server_timer("winterbellgrotto_bonus_time_out", bonus["duration"], instance_index);

	for index, stone_pos in ipairs(data["2floor_stones_data"]["positions"]) do
		local stone_vid = d.spawn_mob_dir(bonus["stone_vnum"], stone_pos["x"], stone_pos["y"], stone_pos["dir"]);
		d.set_unique(string.format("bonus_stone_%d", index), stone_vid);
	end -- for
end -- function
