import tempfile
import unittest
from pathlib import Path
import install_profiles as p

class TestProfiles(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
    def test_all_profiles(self):
        files=p.plan(self.root, [])
        self.assertEqual(len(files),12)
        self.assertEqual(len({dst for _,dst in files}),12)
    def test_dry_run_no_files(self):
        self.assertEqual(p.main(["--project",str(self.root),"--dry-run"]),0)
        self.assertEqual(list(self.root.iterdir()),[])
    def test_selected_role_installs_and_repeats(self):
        args=["--project",str(self.root),"--role","akt-video-editor"]
        self.assertEqual(p.main(args),0)
        self.assertEqual(len([s for s in self.root.rglob("*") if s.is_file()]),3)
        self.assertEqual(p.main(args),0)
    def test_conflict_does_not_overwrite(self):
        f=self.root/".codex/agents/akt_video_editor.toml"
        f.parent.mkdir(parents=True); f.write_text("existing custom profile")
        result=p.main(["--project",str(self.root),"--role","akt-video-editor"])
        self.assertEqual(result,2);self.assertEqual(f.read_text(),"existing custom profile")
        self.assertFalse((self.root/".agents").exists())
    def test_unknown_role(self):
        self.assertEqual(p.main(["--project",str(self.root),"--role","invalid"]),2)

if __name__=="__main__":unittest.main()

