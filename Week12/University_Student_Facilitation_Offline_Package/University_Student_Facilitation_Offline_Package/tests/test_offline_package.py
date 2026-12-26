import tempfile,unittest
from pathlib import Path
from app.kb import load_chunks,retrieve
from app.agentic_rag import agentic_retrieve
from app.memory import MemoryStore
from app.tools import get_office_route,create_escalation_ticket
from app.assistant import FacilitationAssistant
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.chunks=load_chunks(ROOT/"data"/"knowledge_base")
 def test_kb_loaded(self): self.assertGreaterEqual(len(self.chunks),6)
 def test_registration_retrieval(self): self.assertTrue(retrieve("course registration add drop",self.chunks))
 def test_bounded_agentic_rag(self): self.assertLessEqual(len(agentic_retrieve("unknown scholarship rule",self.chunks)["attempts"]),2)
 def test_memory_consent_and_forget(self):
  with tempfile.TemporaryDirectory() as d:
   m=MemoryStore(Path(d)/"m.db")
   with self.assertRaises(PermissionError): m.remember("u","style","brief",False)
   m.remember("u","style","brief",True); self.assertEqual(m.preferences("u")["style"],"brief")
   m.forget("u"); self.assertEqual(m.preferences("u"),{})
 def test_tool_allowlist(self):
  with self.assertRaises(ValueError): get_office_route("arbitrary",ROOT/"data"/"office_directory.json")
 def test_ticket_simulated(self): self.assertEqual(create_escalation_ticket("test","general")["status"],"SIMULATED_NOT_SUBMITTED")
 def test_answer_cites(self):
  with tempfile.TemporaryDirectory() as d:
   b=FacilitationAssistant(ROOT/"data"/"knowledge_base",Path(d)/"m.db")
   self.assertTrue(b.answer("How do I request a transcript?")["citations"])
if __name__=="__main__": unittest.main()
