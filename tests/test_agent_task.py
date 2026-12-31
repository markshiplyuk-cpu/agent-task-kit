import copy
import json
import tempfile
import unittest
from pathlib import Path
import agent_task as a

class TestGate(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = {"project":"example","goal":"demo","worker":"builder","reviewer":"qa","constraints":["preserve sources"],
            "stages":[{"id":"one","objective":"first","depends_on":[],"artifacts":["one.txt"],"checks":["verified"]},
                {"id":"two","objective":"second","depends_on":["one"],"artifacts":["two.txt"],"checks":["complete"]}]}
        a.validate(self.data, self.root)
        self.state = a.empty_state(self.data)
    def report(self, check="verified", verdict=True, reviewer="qa"):
        return {"reviewer":reviewer,"notes":"checked actual artifact","checks":{check:verdict}}
    def accept_one(self):
        (self.root/"one.txt").write_text("one")
        a.record_review(self.data,self.root,self.state,"one",self.report())
    def test_gate_blocks_unaccepted_dependencies(self):
        self.assertEqual(a.statuses(self.data,self.root,self.state),{"one":"ready","two":"blocked"})
        with self.assertRaises(a.ContractError):
            a.make_prompt(self.data,self.root,self.state,"two","worker")
    def test_pass_unlocks_next(self):
        self.accept_one()
        self.assertEqual(a.statuses(self.data,self.root,self.state)["two"],"ready")
        self.assertIn("Do not self-approve",a.make_prompt(self.data,self.root,self.state,"two","worker"))
    def test_changed_artifact_invalidates(self):
        self.accept_one()
        (self.root/"one.txt").write_text("modified")
        self.assertEqual(a.statuses(self.data,self.root,self.state)["two"],"blocked")
    def test_missing_artifact(self):
        with self.assertRaises(a.ContractError):
            a.record_review(self.data,self.root,self.state,"one",self.report())
    def test_self_review_rejected(self):
        with self.assertRaises(a.ContractError):
            a.record_review(self.data,self.root,self.state,"one",self.report(reviewer="builder"))
    def test_false_check_blocks(self):
        a.record_review(self.data,self.root,self.state,"one",self.report(verdict=False))
        self.assertEqual(a.statuses(self.data,self.root,self.state)["two"],"blocked")
    def test_unsafe_path(self):
        bad=copy.deepcopy(self.data);bad["stages"][0]["artifacts"]=["../outside"]
        with self.assertRaises(a.ContractError):a.validate(bad,self.root)
    def test_invalid_deps(self):
        bad=copy.deepcopy(self.data);bad["stages"][0]["depends_on"]=["two"]
        with self.assertRaises(a.ContractError):a.validate(bad,self.root)
    def test_contract_change_invalidates(self):
        p=self.root/"state.json";a.save_state(p,self.state)
        changed=copy.deepcopy(self.data);changed["goal"]="changed"
        with self.assertRaises(a.ContractError):a.load_state(p,changed)
    def test_re_review_invalidates_descendants(self):
        self.accept_one();(self.root/"two.txt").write_text("two")
        a.record_review(self.data,self.root,self.state,"two",self.report("complete"))
        self.assertEqual(a.statuses(self.data,self.root,self.state)["two"],"accepted")
        self.accept_one()
        self.assertEqual(a.statuses(self.data,self.root,self.state)["two"],"ready")
    def test_cli_no_overwrite(self):
        p=self.root/"contract.json";p.write_text(json.dumps(self.data))
        result=a.main(["--contract",str(p),"--workspace",str(self.root),"--state","contract.json","status"])
        self.assertEqual(result,2)
if __name__=="__main__":unittest.main()

