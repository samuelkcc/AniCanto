"""Test the Cantonese draft contract on isolated, unrelated inputs."""
from pathlib import Path
import tempfile
import unittest
from test_basic_flow253 import cfg, cue
import dialogue_draft460 as dialogue
import draft_length
import script_resume
import worker


class DialogueDraft(unittest.TestCase):
    def test_frozen_episode_names(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            dialogue.saved_terms(root,'Lake - 012.mov',{'白玉':'小白'})
            request=cfg()
            dialogue.freeze(request,root,'Lake - 013.mp4')
            dialogue.saved_terms(root,'Lake - 014.mov',{'白玉':'阿玉'})
            rows=[dict(text='白玉呢？')]
            self.assertEqual(dialogue.terms_for(request,rows,0),{'白玉':'小白'})
            self.assertFalse(dialogue.saved_terms(root,'Rain 013.mp4'))
            self.assertFalse(dialogue.saved_terms(root,'Lake.mp4'))
            request['termRules']=[dict(source='白玉',yue='玉兒',locked=True)]
            self.assertEqual(dialogue.terms_for(request,rows,0)['白玉'],'玉兒')
            request['keepOriginalNamePronunciation']=True
            self.assertFalse(dialogue.terms_for(request,rows,0))

    def test_read_only_context_and_clock(self):
        with tempfile.TemporaryDirectory() as d:
            cs=[dict(cue(i*2,i*2+1,'',i),japanese=t) for i,t in enumerate(['昨日','你們去了海邊嗎？','拜託你等我！','秘密'])]
            cs[0]['captionOnly']=True
            cs[3]['preserveOriginalSpeech']=True
            cs[2].update(sourceClockUnconfirmed=True,speechEnd=4.65)
            c=cfg()
            dialogue.freeze(c)
            row=draft_length.apply(c,Path(d),cs,{'2':{'japanese':cs[2]['japanese']}},'yue')['2']
            self.assertEqual(len(row['readOnlyTurns']),1)
            self.assertIn('多人',str(row['readOnlyTurns']))
            self.assertNotIn('海邊',str(row))
            self.assertEqual(row['deliveryHint'],'懇求')
            self.assertAlmostEqual(row['durationGuidance']['sourceSeconds'],.65)
            self.assertIn('unconfirmed',row['durationGuidance']['clockSource'])
            for lang in ('zh','en'):
                self.assertNotIn('readOnlyTurns',draft_length.apply(c,Path(d),cs,{'2':{}},lang)['2'])
            self.assertNotIn(dialogue.DIRECTION,draft_length.instruction(cfg(),'yue'))
            self.assertIn(dialogue.DIRECTION,draft_length.instruction(c,'yue'))

    def test_no_call_or_audio_rejection(self):
        c=cfg()
        dialogue.freeze(c)
        rows=[dict(text='你不能放棄42張票！',cantonese='畀我')]
        dialogue.check(c,rows,0)
        self.assertTrue({'negation','possible-omission','number-reading'} <= set(rows[0]['dialogueAdvisories']))
        self.assertEqual(rows[0]['cantonese'],'畀我')
        self.assertNotIn('skipped',rows[0])
        self.assertEqual(dialogue.findings('まだ','',{}),['missing'])
        self.assertIn('tone',dialogue.findings('他回來了','條仆街返嚟喇',{}))
        self.assertIn('register',dialogue.findings('hello','我們到了',{}))
        self.assertIn('kana',dialogue.findings('大家','みんな',{}))
        self.assertIn('repetition',dialogue.findings('Run','快啲跑'*3,{}))
        self.assertFalse(dialogue.findings('等23天','等廿三日',{}))
        self.assertTrue(dialogue.findings('等2天','等十二日',{}))

    def test_quoted_terms_and_gaps(self):
        c=cfg()
        dialogue.freeze(c)
        rows=[dict(text='「流星劍」',cantonese='「飛星劍」',start=0,end=1),dict(text='又是流星劍',start=20,end=21)]
        row={}
        dialogue.attach(c,rows,1,row)
        self.assertFalse(row['readOnlyTurns'])
        self.assertEqual(row['matchedTerms'],{'流星劍':'飛星劍'})
        self.assertEqual(dialogue.findings('流星劍','飛劍',row['matchedTerms']),['term'])
        self.assertFalse(dialogue.confirmed('好的','好呀'))

    def test_resume_refuses_new_rules_for_old_text(self):
        with tempfile.TemporaryDirectory() as d:
            c=cfg()
            worker.atomic_json(Path(d)/'review.json',dict(config=c,cues=[cue()]))
            dialogue.freeze(c)
            self.assertFalse(script_resume.restore(worker,c,Path(d),[cue()]))


if __name__=='__main__':
    unittest.main()
