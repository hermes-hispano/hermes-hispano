# La misma tarea que usa Mercury en su prueba (primos con criba, tests y resultado para n = 2.000.000),
# con un Hermes solo y un modelo real (Claude Sonnet 5.5 por la cuenta de Claude del laboratorio).
# Mide el tiempo total y el pico de memoria (RSS y PSS de los procesos del Hermes del laboratorio) y
# comprueba el resultado sin fiarse de lo que diga el agente.
# Uso: python3 tarea.py REPETICION
import json, os, re, subprocess, sys, threading, time, signal
AQUI = os.path.dirname(os.path.abspath(__file__)); REP = sys.argv[1]
D = f"/srv/hh-lab/casos/arranque/tarea-{REP}"; os.makedirs(D, exist_ok=True)
PROMPT = ("In the current folder, create primes.py with a function primes(n) that returns all primes below n using a sieve, "
          "and test_primes.py with at least 3 unittest test cases. Run the tests, then run primes.py for n = 2,000,000 "
          "and tell me how many primes there are and their sum.")
LAB = "/srv/hh-lab/"
def lab():
    r = []
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                if os.path.realpath(f"/proc/{p}/exe").startswith(LAB): r.append(int(p))
            except Exception: pass
    return r
def mem(pid):
    a = b = 0
    try:
        for l in open(f"/proc/{pid}/smaps_rollup"):
            if l.startswith("Rss:"): a = int(l.split()[1])
            elif l.startswith("Pss:"): b = int(l.split()[1])
    except Exception: pass
    return a, b
for p in lab():
    os.kill(p, signal.SIGKILL)
time.sleep(1)
pico = {"rss": 0, "pss": 0}; fin = False
def muestreo():
    while not fin:
        r = p = 0
        for pid in lab():
            a, b = mem(pid); r += a; p += b
        pico["rss"] = max(pico["rss"], r); pico["pss"] = max(pico["pss"], p); time.sleep(0.25)
h = threading.Thread(target=muestreo, daemon=True); h.start()
t0 = time.time()
pr = subprocess.run(["/srv/hh-lab/hermes-limpio", "-z", PROMPT, "--yolo", "--provider", "anthropic", "-m", "claude-sonnet-5-5"],
                    cwd=D, capture_output=True, text=True, timeout=900)
t = time.time() - t0; fin = True; h.join()
for p in lab():
    os.kill(p, signal.SIGKILL)
salida = pr.stdout + pr.stderr
open(os.path.join(AQUI, "salidas", f"tarea-{REP}.txt"), "w").write(salida)
# comprobación independiente
ok_arch = os.path.exists(f"{D}/primes.py") and os.path.exists(f"{D}/test_primes.py")
t2 = subprocess.run(["python3", "-m", "unittest", "test_primes", "-v"], cwd=D, capture_output=True, text=True, timeout=120)
pasan = len(re.findall(r" \.\.\. ok", t2.stderr)); fallos = t2.returncode
texto = salida.replace(",", "").replace(".", "").replace("\u202f", "").replace(" ", "")
res = {"rep": REP, "segundos": round(t, 1), "codigo": pr.returncode, "archivos": ok_arch, "tests_que_pasan": pasan,
       "tests_codigo": fallos, "dice_148933": "148933" in texto, "dice_suma": "142913828922" in texto,
       "pico_rss_mib": round(pico["rss"] / 1024), "pico_pss_mib": round(pico["pss"] / 1024)}
res["correcto"] = ok_arch and pasan >= 3 and fallos == 0 and res["dice_148933"] and res["dice_suma"]
with open(os.path.join(AQUI, "salidas", "tarea.jsonl"), "a") as f: f.write(json.dumps(res) + "\n")
print(json.dumps(res))
