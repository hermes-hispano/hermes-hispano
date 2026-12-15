#!/usr/bin/env python3
"""Lee state.db del laboratorio: sesiones iniciadas después de <inicio>, si la habilidad estaba en el índice y qué habilidades cargó."""
import json, sqlite3, sys
t0 = float(sys.argv[1])
c = sqlite3.connect('file:/srv/hh-lab/home/.hermes/state.db?mode=ro', uri=True)
ses = c.execute('select id, system_prompt_hash from sessions where started_at >= ?', (t0 - 1,)).fetchall()
en_indice = False
for _, h in ses:
    r = c.execute('select prompt from system_prompts where hash=?', (h,)).fetchone()
    if r and 'document-to-action-items' in r[0]:
        en_indice = True
precargada = False
for _, h in ses:
    r = c.execute('select prompt from system_prompts where hash=?', (h,)).fetchone()
    if r and 'Turn documents into cited facts' in r[0]:
        precargada = True
for sid, _ in ses:
    for (txt,) in c.execute('select content from messages where session_id=?', (sid,)):
        if txt and 'Turn documents into cited facts' in str(txt):
            precargada = True
herr, cargadas = {}, []
for sid, _ in ses:
    for (calls,) in c.execute('select tool_calls from messages where session_id=?', (sid,)):
        if not calls:
            continue
        try:
            for tc in json.loads(calls):
                f = tc.get('function', tc)
                n = f.get('name')
                herr[n] = herr.get(n, 0) + 1
                if n == 'skill_view':
                    a = f.get('arguments')
                    a = json.loads(a) if isinstance(a, str) else (a or {})
                    cargadas.append(a.get('name'))
        except Exception:
            pass
print(json.dumps({"sesiones": len(ses), "habilidad_en_indice": en_indice,
                  "cargo_habilidad": 'document-to-action-items' in cargadas,
                  "habilidades_cargadas": cargadas, "texto_habilidad_en_contexto": precargada, "herramientas": herr}))
