import datetime as dt, tempfile, unittest, sys
from pathlib import Path
from unittest.mock import patch
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import update, render
class Tests(unittest.TestCase):
    def test_streak(self):
        days={'2026-12-05':2,'2026-12-06':1,'2026-12-07':0,'2026-12-08':1,'2026-12-09':0}
        self.assertEqual(update.streaks(days,dt.date(2026,12,9)),(1,2))
        self.assertEqual(update.streaks({},dt.date(2026,12,9)),(None,None))
    def test_partial_api_failure(self):
        with patch.object(update,'public',side_effect=[{'public_repos':1,'followers':0,'following':0},[]]),patch.object(update,'request',side_effect=RuntimeError):
            d=update.collect('fake',now=dt.datetime(2026,12,9,tzinfo=dt.timezone.utc))
        self.assertNotIn('commits',d); self.assertEqual(d['followers'],0); self.assertTrue(d['warnings'])
    def test_api_success(self):
        repo={'private':False,'owner':{'login':update.USER},'stargazers_count':2,'forks_count':1,'fork':False,'full_name':update.USER+'/test'}
        cal={'totalContributions':3,'weeks':[{'contributionDays':[{'date':'2026-12-09','contributionCount':3}]}]}
        c={'totalCommitContributions':2,'totalIssueContributions':0,'totalPullRequestContributions':1,'totalPullRequestReviewContributions':0,'totalRepositoryContributions':0,'contributionCalendar':cal}
        with patch.object(update,'public',side_effect=[{'public_repos':1,'followers':3,'following':0},[repo],{'Python':200}]),patch.object(update,'request',return_value={'data':{'user':{'contributionsCollection':c}}}):
            d=update.collect('fake',now=dt.datetime(2026,12,9,tzinfo=dt.timezone.utc))
        self.assertEqual(d['stars'],2); self.assertEqual(d['languages'],{'Python':200}); self.assertEqual(d['commits'],2); self.assertEqual(d['current'],1)
    def test_render(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'dashboard.png'; render.render({},p)
            with Image.open(p) as im: self.assertEqual(im.mode,'RGB'); self.assertEqual(im.size,(2048,3140))
            render.render({'date':'2026-12-09','repos':3,'commits':12,'days':{'2026-12-09':2},'languages':{'Python':100,'Java':50},'total':2,'current':1,'longest':1},p)
            with Image.open(p) as im: self.assertEqual(im.mode,'RGB')
if __name__=='__main__': unittest.main()
