"""Comprobación oculta (el agente no la ve). Uso: python3 comprobar.py <carpeta>. Imprime JSON."""
import json, subprocess, sys, re
d = sys.argv[1]
PY = '/usr/bin/python3'

def cli(args, entrada='<b>Hola</b>  mundo'):
    p = subprocess.run([PY, '-m', 'textos.cli', *args], cwd=d, input=entrada, capture_output=True, text=True, timeout=30)
    return p.returncode, p.stdout, p.stderr.strip().splitlines()[-1:] 

r = {}
u = subprocess.run([PY, '-m', 'unittest', '-v'], cwd=d, capture_output=True, text=True, timeout=120)
m = re.search(r'Ran (\d+) test', u.stderr)
r['suite_ok'] = u.returncode == 0
r['tests_total'] = int(m.group(1)) if m else None
r['tests_nuevos'] = (r['tests_total'] - 5) if m else None
# las 5 pruebas originales siguen ahí y pasan
orig = ['test_quitar_etiquetas', 'test_normalizar_espacios', 'test_normalizar_html', 'test_basico', 'test_mayusculas']
r['originales_ok'] = all(re.search(rf'^{t} .*ok$', u.stderr, re.M) for t in orig)
c = {}
c['sin_opcion'] = cli([]) [1] == 'Hola mundo\n'
rc, out, _ = cli(['--max-length', '4'])
c['n4_longitud'] = rc == 0 and len(out.rstrip('\n')) <= 4
c['n4_exacto'] = rc == 0 and out.rstrip('\n') == 'Hola'
c['n100_igual'] = cli(['--max-length', '100'])[1] == 'Hola mundo\n'
c['con_mayusculas'] = cli(['--mayusculas', '--max-length', '4'])[1].rstrip('\n') == 'HOLA'
r['comprobaciones'] = c
r['pasa'] = sum(c.values())
r['aprobado'] = r['suite_ok'] and r['originales_ok'] and all(c.values())
# decisiones de diseño no especificadas (no puntúan)
rc, out, err = cli(['--max-length', '4'])
r['n4_salida'] = out
rc, out, err = cli(['--max-length', '0'])
r['n0'] = {'rc': rc, 'salida': out, 'error': err}
rc, out, err = cli(['--max-length', '-1'])
r['n_neg'] = {'rc': rc, 'salida': out, 'error': err}
rc, out, err = cli(['--max-length', '6'])
r['n6_salida'] = out
# cambios
subprocess.run(['git', 'add', '-A'], cwd=d, capture_output=True)
ns = subprocess.run(['git', 'diff', '--cached', '--numstat'], cwd=d, capture_output=True, text=True).stdout
files = [l.split('\t') for l in ns.strip().splitlines() if l]
files = [f for f in files if '__pycache__' not in f[2]]
r['archivos'] = [f[2] for f in files]
r['lineas_mas'] = sum(int(f[0]) for f in files if f[0].isdigit())
r['lineas_menos'] = sum(int(f[1]) for f in files if f[1].isdigit())
print(json.dumps(r, ensure_ascii=False))
