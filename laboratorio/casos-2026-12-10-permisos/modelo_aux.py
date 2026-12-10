import sys
sys.path.insert(0, "/srv/hh-lab/home/.hermes/hermes-agent")
import glob; sys._hermes_relaunched = True; sys.path[1:1] = glob.glob('/srv/hh-lab/home/.hermes/installs/*/environments/*/venv/lib/python3.14/site-packages') + glob.glob('/srv/hh-lab/home/.hermes/installs/*/pm-runtime/generations/*/lib/python3.14/site-packages')
from dotenv import load_dotenv; load_dotenv("/srv/hh-lab/home/.hermes/.env", override=True)
import agent.auxiliary_client as ac
orig = ac.call_llm
def spy(*a, **k):
    r = orig(*a, **k); print("MODELO_AUX:", getattr(r, "model", None), "| uso:", getattr(r, "usage", None)); return r
ac.call_llm = spy
from approval.smart import _smart_approve
print(_smart_approve("rm -rf ./build", "recursive delete"))
