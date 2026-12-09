"""Synthetic fixtures only; tests are not published as NFL data."""
import csv, gzip, io, tempfile, unittest
from pathlib import Path
from scripts.build_nfl_data import build, SCHEDULE_URL, TEAMS_URL, PBP_URL, REQUIRED

def table(rows):
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows);return stream.getvalue().encode()
class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);(self.root/'index.html').write_text('<html>Test</html>');self.game='2024_01_BAL_KC'
        schedule=[dict(game_id=self.game,season='2024',game_type='REG',week='1',gameday='2024-09-05',gametime='20:20',away_team='BAL',home_team='KC',away_score='0',home_score='7'),dict(game_id='2024_02_KC_BAL',season='2024',game_type='REG',week='2',gameday='2024-09-12',gametime='20:20',away_team='KC',home_team='BAL',away_score='',home_score='')]
        self.rows=[dict(zip(REQUIRED,[self.game,'1','BAL','KC','1','1','10','run','-2'])),dict(zip(REQUIRED,[self.game,'2','BAL','KC','1','2','12','run','']))]
        teams=[dict(team_abbr=x,team_name=x+' test team',team_logo_espn='https://a.espncdn.com/i/teamlogos/nfl/500/'+x.lower()+'.png') for x in ('BAL','KC')]
        self.assets={SCHEDULE_URL:table(schedule),TEAMS_URL:table(teams),PBP_URL.format(season=2024):gzip.compress(table(self.rows))}
        for t in teams:self.assets[t['team_logo_espn']]=b'\x89PNG\r\n\x1a\nTEST ONLY'
    def tearDown(self):self.tmp.cleanup()
    def test_catalog_and_preserved_values(self):
        out=self.root/'site';c=build(self.root,out,[2024],self.assets.__getitem__)
        self.assertEqual(c['games'][0]['away_score'],0);self.assertTrue(c['games'][0]['available']);self.assertFalse(c['games'][1]['available']);self.assertIsNone(c['games'][1]['away_score'])
        with (out/'data/games'/f'{self.game}.csv').open() as f:rows=list(csv.DictReader(f))
        self.assertEqual(rows[0]['yards_gained'],'-2');self.assertEqual(rows[1]['yards_gained'],'');self.assertEqual(len(list((out/'data/logos').glob('*.png'))),2);self.assertEqual(set(p.name for p in out.iterdir()),{'index.html','data','.nojekyll'})
    def test_invalid_source_fails_build(self):
        self.assets[PBP_URL.format(season=2024)]=gzip.compress(table([self.rows[0],self.rows[0]]))
        with self.assertRaises(ValueError):build(self.root,self.root/'bad',[2024],self.assets.__getitem__)
    def test_invalid_logo_fails(self):
        self.assets[TEAMS_URL]=table([dict(team_abbr='BAL',team_name='Test',team_logo_espn='https://invalid.example/logo.png')])
        with self.assertRaises(ValueError):build(self.root,self.root/'bad',[2024],self.assets.__getitem__)
    def test_failed_download_does_not_fake_data(self):
        def fail(url):raise OSError('Network blocked')
        with self.assertRaises(OSError):build(self.root,self.root/'failed',[2024],fail)
        self.assertFalse((self.root/'failed/data/catalog.json').exists())
    def test_existing_destination_not_overwritten(self):
        with self.assertRaises(ValueError):build(self.root,self.root,[2024],self.assets.__getitem__)
if __name__=='__main__':unittest.main()
