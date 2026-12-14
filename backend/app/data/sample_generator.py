"""
Sample data generator for ORACLE demo.
Creates realistic VALORANT match data when GRID data is unavailable.
"""
import json
import random
import uuid
from pathlib import Path
from datetime import datetime, timedelta

AGENTS = ["Jett", "Reyna", "Neon", "Phoenix", "Yoru",
          "Sage", "Skye", "Sova", "Breach", "KAY/O",
          "Omen", "Astra", "Viper", "Brimstone", "Harbor",
          "Killjoy", "Cypher", "Chamber", "Deadlock",
          "Fade", "Gekko", "Iso", "Clove"]

WEAPONS = ["Vandal", "Phantom", "Operator", "Sheriff", "Ghost",
           "Spectre", "Bulldog", "Guardian", "Marshal", "Odin"]

MAPS = ["Ascent", "Bind", "Haven", "Split", "Icebox",
        "Breeze", "Fracture", "Pearl", "Lotus", "Sunset", "Abyss"]

WIN_CONDITIONS = ["elimination", "spike_detonated", "spike_defused", "time_expired"]
ECONOMY_TYPES = ["full_buy", "half_buy", "eco", "force_buy", "pistol"]

TEAMS = [
    {"id": "t_c9", "name": "Cloud9", "shortName": "C9", "region": "NA"},
    {"id": "t_sen", "name": "Sentinels", "shortName": "SEN", "region": "NA"},
    {"id": "t_nrg", "name": "NRG Esports", "shortName": "NRG", "region": "NA"},
    {"id": "t_100t", "name": "100 Thieves", "shortName": "100T", "region": "NA"},
    {"id": "t_fnc", "name": "Fnatic", "shortName": "FNC", "region": "EMEA"},
    {"id": "t_navi", "name": "Natus Vincere", "shortName": "NAVI", "region": "EMEA"},
    {"id": "t_prx", "name": "Paper Rex", "shortName": "PRX", "region": "APAC"},
    {"id": "t_drx", "name": "DRX", "shortName": "DRX", "region": "APAC"},
]

ROSTERS: dict[str, list[dict]] = {
    "t_c9": [
        {"id": "p_c9_1", "ign": "xeta", "role": "duelist"},
        {"id": "p_c9_2", "ign": "Zellsis", "role": "initiator"},
        {"id": "p_c9_3", "ign": "Vanity", "role": "controller"},
        {"id": "p_c9_4", "ign": "leaf", "role": "sentinel"},
        {"id": "p_c9_5", "ign": "mitch", "role": "flex"},
    ],
    "t_sen": [
        {"id": "p_sen_1", "ign": "TenZ", "role": "duelist"},
        {"id": "p_sen_2", "ign": "Zekken", "role": "initiator"},
        {"id": "p_sen_3", "ign": "johnqt", "role": "controller"},
        {"id": "p_sen_4", "ign": "pANcada", "role": "sentinel"},
        {"id": "p_sen_5", "ign": "sacy", "role": "flex"},
    ],
    "t_nrg": [
        {"id": "p_nrg_1", "ign": "crashies", "role": "initiator"},
        {"id": "p_nrg_2", "ign": "Victor", "role": "duelist"},
        {"id": "p_nrg_3", "ign": "ardiis", "role": "flex"},
        {"id": "p_nrg_4", "ign": "s0m", "role": "controller"},
        {"id": "p_nrg_5", "ign": "FNS", "role": "sentinel"},
    ],
    "t_100t": [
        {"id": "p_100t_1", "ign": "Asuna", "role": "duelist"},
        {"id": "p_100t_2", "ign": "bang", "role": "initiator"},
        {"id": "p_100t_3", "ign": "Derrek", "role": "controller"},
        {"id": "p_100t_4", "ign": "Cryo", "role": "sentinel"},
        {"id": "p_100t_5", "ign": "Ethan", "role": "flex"},
    ],
    "t_fnc": [
        {"id": "p_fnc_1", "ign": "Alfajer", "role": "duelist"},
        {"id": "p_fnc_2", "ign": "Leo", "role": "initiator"},
        {"id": "p_fnc_3", "ign": "Derke", "role": "flex"},
        {"id": "p_fnc_4", "ign": "Boaster", "role": "controller"},
        {"id": "p_fnc_5", "ign": "Chronicle", "role": "sentinel"},
    ],
    "t_navi": [
        {"id": "p_navi_1", "ign": "ANGE1", "role": "controller"},
        {"id": "p_navi_2", "ign": "cNed", "role": "duelist"},
        {"id": "p_navi_3", "ign": "SUYGETSU", "role": "initiator"},
        {"id": "p_navi_4", "ign": "Zyppan", "role": "sentinel"},
        {"id": "p_navi_5", "ign": "nAts", "role": "flex"},
    ],
    "t_prx": [
        {"id": "p_prx_1", "ign": "f0rsakeN", "role": "duelist"},
        {"id": "p_prx_2", "ign": "d4v41", "role": "initiator"},
        {"id": "p_prx_3", "ign": "Jinggg", "role": "flex"},
        {"id": "p_prx_4", "ign": "mindfreak", "role": "controller"},
        {"id": "p_prx_5", "ign": "something", "role": "sentinel"},
    ],
    "t_drx": [
        {"id": "p_drx_1", "ign": "Rb", "role": "duelist"},
        {"id": "p_drx_2", "ign": "stax", "role": "initiator"},
        {"id": "p_drx_3", "ign": "Zest", "role": "flex"},
        {"id": "p_drx_4", "ign": "MaKo", "role": "controller"},
        {"id": "p_drx_5", "ign": "BuZz", "role": "sentinel"},
    ],
}

# Agent preferences per role — makes profiles realistic
ROLE_AGENTS = {
    "duelist": ["Jett", "Reyna", "Neon", "Phoenix", "Iso"],
    "initiator": ["Sova", "Skye", "Breach", "KAY/O", "Fade", "Gekko"],
    "controller": ["Omen", "Astra", "Viper", "Brimstone", "Harbor", "Clove"],
    "sentinel": ["Sage", "Killjoy", "Cypher", "Chamber", "Deadlock"],
    "flex": AGENTS,
}


def _pick_agent(role: str, team_agents_used: set[str]) -> str:
    pool = [a for a in ROLE_AGENTS.get(role, AGENTS) if a not in team_agents_used]
    return random.choice(pool) if pool else random.choice(AGENTS)


def generate_match(team_a: dict, team_b: dict, match_date: datetime,
                   tournament: str = "VCT Americas 2026") -> dict:
    match_id = f"m_{uuid.uuid4().hex[:8]}"
    maps_to_play = random.choice([1, 2, 3])
    maps = []

    for map_num in range(1, maps_to_play + 1):
        map_name = random.choice(MAPS)
        rounds = _generate_rounds(team_a, team_b)
        team_a_score = sum(1 for r in rounds if r["winningTeamId"] == team_a["id"])
        team_b_score = sum(1 for r in rounds if r["winningTeamId"] == team_b["id"])
        winner_id = team_a["id"] if team_a_score > team_b_score else team_b["id"]

        maps.append({
            "id": f"map_{uuid.uuid4().hex[:8]}",
            "name": map_name,
            "number": map_num,
            "scores": {"teamA": team_a_score, "teamB": team_b_score},
            "winnerId": winner_id,
            "rounds": rounds,
        })

    map_wins_a = sum(1 for m in maps if m["winnerId"] == team_a["id"])
    map_wins_b = sum(1 for m in maps if m["winnerId"] == team_b["id"])

    return {
        "id": match_id,
        "tournament": {"name": tournament},
        "stage": random.choice(["Group Stage", "Playoffs", "Grand Final"]),
        "date": match_date.isoformat(),
        "patch": f"9.{random.randint(0, 9):02d}",
        "bestOf": maps_to_play,
        "teams": [
            {**team_a, "players": ROSTERS.get(team_a["id"], []), "score": map_wins_a},
            {**team_b, "players": ROSTERS.get(team_b["id"], []), "score": map_wins_b},
        ],
        "winnerId": team_a["id"] if map_wins_a > map_wins_b else team_b["id"],
        "maps": maps,
    }


def _generate_rounds(team_a: dict, team_b: dict) -> list[dict]:
    rounds = []
    score_a, score_b = 0, 0
    round_num = 1

    # Assign agents for this map
    agents_a: dict[str, str] = {}
    agents_b: dict[str, str] = {}
    used_a: set[str] = set()
    used_b: set[str] = set()

    for p in ROSTERS.get(team_a["id"], []):
        agent = _pick_agent(p.get("role", "flex"), used_a)
        agents_a[p["id"]] = agent
        used_a.add(agent)

    for p in ROSTERS.get(team_b["id"], []):
        agent = _pick_agent(p.get("role", "flex"), used_b)
        agents_b[p["id"]] = agent
        used_b.add(agent)

    while score_a < 13 and score_b < 13:
        is_attack_a = round_num <= 12 or round_num > 24
        winner_id = random.choices(
            [team_a["id"], team_b["id"]], weights=[0.52, 0.48]
        )[0]

        if winner_id == team_a["id"]:
            score_a += 1
        else:
            score_b += 1

        economy = random.choices(
            ECONOMY_TYPES, weights=[0.45, 0.20, 0.15, 0.12, 0.08]
        )[0]

        spike_planted = random.random() < 0.55 if is_attack_a == (winner_id == team_a["id"]) else random.random() < 0.3
        win_condition = random.choice(WIN_CONDITIONS)

        player_stats = []
        for p in ROSTERS.get(team_a["id"], []):
            player_stats.append(_generate_player_stat(
                p, team_a["id"], agents_a.get(p["id"], "Jett"), economy
            ))
        for p in ROSTERS.get(team_b["id"], []):
            player_stats.append(_generate_player_stat(
                p, team_b["id"], agents_b.get(p["id"], "Sage"), economy
            ))

        # Mark first kill/death
        if player_stats:
            fk_idx = random.randint(0, len(player_stats) - 1)
            player_stats[fk_idx]["firstKill"] = True
            fd_candidates = [i for i, s in enumerate(player_stats) if s["teamId"] != player_stats[fk_idx]["teamId"]]
            if fd_candidates:
                player_stats[random.choice(fd_candidates)]["firstDeath"] = True

        ability_events = _generate_ability_events(
            ROSTERS.get(team_a["id"], []) + ROSTERS.get(team_b["id"], []),
            {**agents_a, **agents_b}
        )

        rounds.append({
            "id": f"r_{uuid.uuid4().hex[:8]}",
            "number": round_num,
            "winningTeamId": winner_id,
            "winCondition": win_condition,
            "spikePlanted": spike_planted,
            "spikeDefused": win_condition == "spike_defused",
            "economyType": economy,
            "durationMs": random.randint(20000, 100000),
            "playerStats": player_stats,
            "abilityEvents": ability_events,
        })
        round_num += 1

    return rounds


def _generate_player_stat(player: dict, team_id: str, agent: str, economy: str) -> dict:
    # Skill-weighted kill generation
    base_kills = random.choices([0, 1, 2, 3, 4, 5], weights=[30, 35, 20, 10, 4, 1])[0]
    loadout_value = {
        "full_buy": random.randint(3800, 7000),
        "half_buy": random.randint(2000, 3800),
        "eco": random.randint(0, 800),
        "force_buy": random.randint(1500, 3000),
        "pistol": random.randint(800, 1000),
    }.get(economy, 2000)

    return {
        "id": f"prs_{uuid.uuid4().hex[:8]}",
        "playerId": player["id"],
        "teamId": team_id,
        "agent": agent,
        "kills": base_kills,
        "deaths": random.choices([0, 1], weights=[40, 60])[0],
        "assists": random.choices([0, 1, 2], weights=[60, 30, 10])[0],
        "firstKill": False,
        "firstDeath": False,
        "loadout": {
            "value": loadout_value,
            "primaryWeapon": random.choices(
                WEAPONS, weights=[20, 20, 8, 10, 8, 10, 8, 6, 5, 5]
            )[0],
            "armor": random.choices(["heavy", "light", "none"], weights=[50, 30, 20])[0],
        },
        "remainingCredits": random.randint(0, 4000),
    }


ABILITY_NAMES = {
    "Jett": ["Updraft", "Tailwind", "Cloudburst", "Blade Storm"],
    "Sova": ["Recon Bolt", "Owl Drone", "Shock Bolt", "Hunter's Fury"],
    "Sage": ["Slow Orb", "Barrier Orb", "Healing Orb", "Resurrection"],
    "Omen": ["Shrouded Step", "Paranoia", "Dark Cover", "From the Shadows"],
    "Killjoy": ["Nanoswarm", "Alarmbot", "Turret", "Lockdown"],
    "Viper": ["Snake Bite", "Poison Cloud", "Toxic Screen", "Viper's Pit"],
}


def _generate_ability_events(players: list[dict], agent_map: dict[str, str]) -> list[dict]:
    events = []
    for player in random.sample(players, min(len(players), random.randint(2, 5))):
        agent = agent_map.get(player["id"], "Jett")
        abilities = ABILITY_NAMES.get(agent, ["Ability 1", "Ability 2"])
        events.append({
            "id": f"ae_{uuid.uuid4().hex[:8]}",
            "playerId": player["id"],
            "agent": agent,
            "ability": random.choice(abilities),
            "timeMs": random.randint(1000, 90000),
        })
    return events


def generate_sample_dataset(output_dir: str, num_matches: int = 30) -> None:
    """Generate sample match data and write to output_dir."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    team_list = TEAMS.copy()
    base_date = datetime(2026, 3, 1)
    matches_written = 0

    for i in range(num_matches):
        random.shuffle(team_list)
        team_a, team_b = team_list[0], team_list[1]
        match_date = base_date + timedelta(days=i * 3)
        match = generate_match(team_a, team_b, match_date)
        filepath = out / f"match_{match['id']}.json"
        with open(filepath, "w") as f:
            json.dump(match, f, indent=2)
        matches_written += 1

    print(f"Generated {matches_written} sample matches in {output_dir}")


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "../data/samples"
    generate_sample_dataset(out)
