import sys,tempfile,subprocess, pathlib, unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from context_passport_probe import passport
def git(p,*a):return subprocess.check_output(['git','-C',str(p),*a],text=True,stderr=subprocess.DEVNULL).strip()
class TestPassport(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=pathlib.Path(self.tmp.name)
  git(self.p,'init','-q');git(self.p,'config','user.name','Fixture');git(self.p,'config','user.email','fixture@example.invalid')
  (self.p/'app.py').write_text('x=1\n');git(self.p,'add','app.py');git(self.p,'commit','-qm','first');self.sha=git(self.p,'rev-parse','HEAD')
 def tearDown(self): self.tmp.cleanup()
 def test_local(self):self.assertEqual(passport(self.p)['graph'],'not_shared')
 def test_match(self): self.assertEqual(passport(self.p,shared=True,index_state='ready',index_commit=self.sha)['readiness'],'scoped_ready')
 def test_dirty(self):
  (self.p/'app.py').write_text('x=2\n')
  self.assertEqual(passport(self.p,shared=True,index_state='ready',index_commit=self.sha)['graph'],'revision_mismatch')
 def test_other_commit(self):
  git(self.p,'commit','--allow-empty','-qm','second')
  self.assertEqual(passport(self.p,shared=True,index_state='ready',index_commit=self.sha)['graph'],'revision_mismatch')
 def test_index_error(self): self.assertEqual(passport(self.p,shared=True,index_state='failed')['graph'],'failed')
 def test_unknown_ref(self): self.assertEqual(passport(self.p,shared=True,index_state='ready')['graph'],'unknown')
 def test_invalid_repo(self):self.assertEqual(passport(self.p/'missing')['readiness'],'blocked')
 def test_detached(self):
  git(self.p,'checkout','--detach',self.sha);self.assertEqual(passport(self.p)['branch'],'(detached HEAD)')
 def test_no_write(self):
  before=git(self.p,'status','--porcelain');passport(self.p);self.assertEqual(git(self.p,'status','--porcelain'),before)
if __name__=='__main__':unittest.main(verbosity=2)
