#!/usr/bin/env bash
# Tanda: acta de reunión sin la habilidad (2) y con la habilidad instalada a mano (2).
H=/srv/hh-lab/hermes-limpio; C=/srv/hh-lab/casos; SK=/srv/hh-lab/home/.hermes/skills/productividad/acta-reunion
P="Prepara el acta de la reunión a partir de notas.txt y guárdala en esta carpeta."
correr() { cond=$1; rep=$2; d=$C/acta-$cond-$rep; rm -rf $d; mkdir -p $d; cp $C/notas.txt $d/; cd $d
  t0=$(date +%s); $H -z "$P" --usage-file $d/uso.json > $d/salida.txt 2>&1; t1=$(date +%s)
  echo "$cond $rep segundos=$((t1-t0))" >> $C/tanda.log; bash $C/matar.sh
  python3 $C/comprobar.py $d >> $C/tanda.log 2>&1; ls $d >> $C/tanda.log; }
rm -rf $SK; : > $C/tanda.log
correr sin 1; correr sin 2
mkdir -p $SK && cp /srv/hh-lab/casos/SKILL-acta.md $SK/SKILL.md
$H skills list > $C/hab-log/10-list-con-acta.txt 2>&1
correr con 1; correr con 2
echo FIN >> $C/tanda.log
