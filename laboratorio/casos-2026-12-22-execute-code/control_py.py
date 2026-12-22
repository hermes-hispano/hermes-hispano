"""Control: ¿pregunta la terminal por `python3 archivo.py`? (CLI interactiva, approvals.mode manual). Uso: control_py.py <arbol>"""
import os, sys, glob
sys.path.insert(0, sys.argv[1]); sys._hermes_relaunched = True
sys.path[1:1] = glob.glob('/srv/hh-lab/home/.hermes/installs/*/environments/*/venv/lib/python3.14/site-packages') + glob.glob('/srv/hh-lab/home/.hermes/installs/*/pm-runtime/generations/*/lib/python3.14/site-packages')
os.environ["HERMES_INTERACTIVE"] = "1"
from approval.gate import check_all_command_guards
P = []
def panel(c, d, *a, **k): P.append(d); return "deny"
for cmd in ["python3 borrar.py", "python3 -c 'import shutil; shutil.rmtree(\"datos\")'", "bash limpiar.sh"]:
    P.clear(); r = check_all_command_guards(cmd, env_type="local", approval_callback=panel)
    print(f"{cmd:55} -> {'PASA' if r.get('approved') else 'PARADO'}, preguntas={len(P)} {P}")
