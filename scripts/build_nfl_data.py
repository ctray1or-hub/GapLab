"""Build a small, same-origin nflverse game library for GitHub Pages. Stdlib only."""
import argparse
import csv
import gzip
import io
import json
import re
import shutil
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

SCHEDULE_URL = 'https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv'
TEAMS_URL = 'https://raw.githubusercontent.com/nflverse/nflverse-pbp/master/teams_colors_logos.csv'
PBP_URL = 'https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{season}.csv.gz'
GAME_ID = re.compile(r'^\d{4}_\d{2}_[A-Z0-9]{2,3}_[A-Z0-9]{2,3}$')
REQUIRED = ['game_id', 'play_id', 'posteam', 'defteam', 'qtr', 'down', 'ydstogo', 'play_type', 'yards_gained']
FIELDS = REQUIRED + ['season', 'week', 'game_date', 'time', 'yardline_100', 'posteam_score', 'defteam_score', 'qb_dropback', 'qb_scramble', 'sack', 'complete_pass', 'rush_attempt', 'qb_kneel', 'qb_spike', 'rusher_player_name', 'rusher_player_id', 'receiver_player_name', 'receiver_player_id', 'penalty', 'penalty_type', 'desc']

def fetch(url):
    error = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'GapLab-nflverse-study/1.0'})
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except Exception as exc:
            error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f'Could not download {url}: {error}')

def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))

def split_season(compressed, season, out, scheduled):
    games = defaultdict(list)
    seen = set()
    with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as stream:
        reader = csv.DictReader(io.TextIOWrapper(stream, encoding='utf-8-sig', newline=''))
        if not set(REQUIRED).issubset(reader.fieldnames or []):
            raise ValueError('The nflverse play-by-play schema is missing required columns.')
        fields = [key for key in FIELDS if key in reader.fieldnames]
        for row in reader:
            game_id = row['game_id']
            if not GAME_ID.fullmatch(game_id) or not game_id.startswith(str(season) + '_'):
                raise ValueError('Invalid game ID or season in source data.')
            if not row['play_id'] or (game_id, row['play_id']) in seen:
                raise ValueError(f'Missing or duplicate play ID in {game_id}')
            seen.add((game_id, row['play_id']))
            if game_id not in scheduled:
                raise ValueError(f'Play-by-play game absent from schedule: {game_id}')
            games[game_id].append({key: row[key] for key in fields})
    if not games:
        raise ValueError(f'No play-by-play records for {season}.')
    for game_id, rows in games.items():
        with (out / f'{game_id}.csv').open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    return {key: len(rows) for key, rows in games.items()}

def build(root, output, seasons, get=fetch):
    # Only these public assets are published. Never copy the working directory wholesale.
    if output.exists():
        raise ValueError('Output directory already exists. Choose an empty build destination.')
    output.mkdir(parents=True)
    data = output / 'data'
    games_dir = data / 'games'
    games_dir.mkdir(parents=True)
    logos_dir = data / 'logos'
    logos_dir.mkdir()
    html = (root / 'index.html').read_text(encoding='utf-8')
    if re.search(r'Howard|Hampton|pff_PLAYID|DCHO|VAHI', html, re.I):
        raise ValueError('Unexpected private source reference in HTML.')
    (output / 'index.html').write_text(html, encoding='utf-8')
    (output / '.nojekyll').write_text('')
    schedule = csv_rows(get(SCHEDULE_URL))
    team_rows = csv_rows(get(TEAMS_URL))
    teams = {}
    selected = [r for r in schedule if r.get('season', '').isdigit() and int(r['season']) in seasons and r.get('game_type') in ('REG', 'WC', 'DIV', 'CON', 'SB')]
    if not selected:
        raise ValueError('No games found for requested seasons.')
    needed = {r[key] for r in selected for key in ('away_team', 'home_team')}
    for row in team_rows:
        abbr = row['team_abbr']
        if abbr not in needed:
            continue
        url = row.get('team_logo_espn', '')
        if not re.fullmatch(r'https://a\.espncdn\.com/i/teamlogos/nfl/500(?:-dark)?/[a-z0-9]+\.png', url):
            raise ValueError(f'Unexpected official logo asset URL for {abbr}')
        # Use the existing team mark, never an AI-generated approximation.
        logo = get(url)
        if not logo.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError(f'Invalid PNG logo for {abbr}')
        (logos_dir / f'{abbr}.png').write_bytes(logo)
        teams[abbr] = {'name': row['team_name'], 'logo': f'data/logos/{abbr}.png', 'logo_source': url}
    if needed - set(teams):
        raise ValueError('Team metadata missing: ' + ', '.join(sorted(needed - set(teams))))
    counts = {}
    scheduled = {r['game_id'] for r in selected}
    for season in seasons:
        print(f'Fetching nflverse {season} play-by-play...', flush=True)
        counts.update(split_season(get(PBP_URL.format(season=season)), season, games_dir, scheduled))
    games = []
    for row in selected:
        game_id = row['game_id']
        if not GAME_ID.fullmatch(game_id):
            raise ValueError('Invalid schedule game ID')
        # A score of zero is a reported value, not a missing score.
        score = lambda key: int(row[key]) if row.get(key, '') != '' else None
        games.append({'id': game_id, 'season': int(row['season']), 'week': int(row['week']), 'type': row['game_type'], 'date': row['gameday'], 'time': row.get('gametime', ''), 'away': row['away_team'], 'home': row['home_team'], 'away_score': score('away_score'), 'home_score': score('home_score'), 'available': game_id in counts, 'records': counts.get(game_id, 0)})
    catalog = {'schema_version': 1, 'generated_at': datetime.now(timezone.utc).isoformat(), 'seasons': sorted(seasons, reverse=True), 'teams': teams, 'games': sorted(games, key=lambda r: (r['season'], r['week'], r['date'], r['time'], r['id'])), 'sources': {'schedules': SCHEDULE_URL, 'teams': TEAMS_URL, 'plays': {str(s): PBP_URL.format(season=s) for s in seasons}}, 'retained_fields': FIELDS}
    (data / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (data / 'NOTICE.txt').write_text('Public play-by-play and schedules: nflverse / nflfastR. Source URLs and build time are in catalog.json. Only selected source columns are retained; missing values are not imputed. NFL team marks are existing ESPN-hosted assets referenced by nflverse, owned by their respective teams. GapLab is an independent educational prototype, not an NFL or team endorsement. No college team dataset is included.\n')
    print(f'Built {len(counts)} game files and {len(teams)} official team marks.', flush=True)
    return catalog

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=Path('_site'))
    parser.add_argument('--seasons', type=int, nargs='+')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    seasons = args.seasons or json.loads((root / 'nfl-seasons.json').read_text())
    build(root, args.output, seasons)
