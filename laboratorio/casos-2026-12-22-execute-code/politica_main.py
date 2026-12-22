"""approvals.tools en main (árbol de la PR #174468): qué decide para execute_code. Uso: politica_main.py <arbol>"""
import sys, glob, json
sys.path.insert(0, sys.argv[1]); sys._hermes_relaunched = True
sys.path[1:1] = glob.glob('/srv/hh-lab/home/.hermes/installs/*/environments/*/venv/lib/python3.14/site-packages') + glob.glob('/srv/hh-lab/home/.hermes/installs/*/pm-runtime/generations/*/lib/python3.14/site-packages')
from approval.tool_policy import explain_tool_call
for code in ["import shutil; shutil.rmtree('datos')", "print(1)"]:
    v = explain_tool_call("execute_code", {"code": code})
    print(json.dumps({"code": code, "verdict": v["verdict"], "deciding_rules": v["deciding_rules"]}, ensure_ascii=False))
