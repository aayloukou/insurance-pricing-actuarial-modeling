import csv,json,html
from pathlib import Path
r=json.loads(Path('results.json').read_text())
g=list(csv.DictReader(open('grid.csv',encoding='utf-8')))
def fmt(v,k=0):return f'{v:,.{k}f}'.replace(',',' ').replace('.',',')
def money(v):return fmt(v,2)+' €'
def pct(v):return fmt(v*100,2)+' %'
def table(head,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def compare(key,label):
    return table(label+'|Contrats|Sinistres|Fréquence|Observé / an|Prévu / an|Écart',[[k,fmt(v[0]),fmt(v[2]),pct(v[2]/v[1]),money(v[5]),money(v[6]),pct(v[6]/v[5]-1)] for k,v in r[key].items()])
def fields():
    s=''
    for k,title,value in [('age','Âge du conducteur','35–49'),('bm','Bonus-malus','≤ 50'),('car','Âge du véhicule','6–10'),('power','Classe de puissance','6–8')]:
        options=''.join(f'<option {"selected" if x==value else ""}>{x}</option>' for x in dict.fromkeys(row[k] for row in g))
        s+=f'<label>{title}<select id="{k}">{options}</select></label>'
    return s
raw=r['raw']
t=r['test']
frequency=table('Modèle|Déviance de Poisson ↓|Sinistres prévus|Prévu / observé|Erreur absolue¹',[[label,fmt(r[k][0],6),fmt(r[k][1]),pct(r[k][2]),fmt(r[k][3],5)] for k,label in [('base','Fréquence unique'),('poisson','Poisson'),('nb','Binomiale négative')]])
severity=table('Modèle|Déviance Gamma ↓|Erreur absolue|Coût prévu moyen',[[label,fmt(r[k][0],5),money(r[k][1]),money(r[k][2])] for k,label in [('constant','Coût unique'),('gamma','Gamma logarithmique')]])
css="""*{box-sizing:border-box}body{max-width:980px;margin:auto;padding:3%;font:17px/1.6 system-ui;color:#0b1640}header{background:#0b1640;padding:5%;border-top:6px solid #3ddc97;color:white}h1{font-size:clamp(34px,5vw,58px);line-height:1.04;max-width:840px}small{color:#66efbe;letter-spacing:1px}nav,section{display:flex;flex-wrap:wrap;gap:14px;margin:20px 0}article{flex:1;background:#edf3ff;min-width:175px;padding:18px}strong{font-size:clamp(22px,3vw,30px);display:block}h2{font-size:28px;line-height:1.2;color:#2541b2;margin-top:2em}a{color:#2541b2}aside{background:#e2fff4;border-left:5px solid #139270;padding:18px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px;white-space:nowrap;border-bottom:1px solid #dee5ee}th:first-child,td:first-child{text-align:left}th{background:#edf3ff}tr:hover{background:#edf9ff}footer{margin-top:42px;font-size:15px;border-top:2px solid #0b1640}label{flex:1;font-size:15px;min-width:174px}select,input{display:block;width:100%;margin-top:6px;padding:10px;font:inherit;color:#0b1640}output{display:block;font-size:36px;font-weight:700}.line{display:grid;grid-template-columns:22% 50% 25%;align-items:center;gap:1%;font-size:15px;margin:9px 0}.line b{text-align:right}.line i{height:16px;background:#2541b2}.line i.active{background:#11966f}button{background:#2541b2;color:white;border:0;padding:10px;cursor:pointer}"""
js="""const grid=DATA,el=id=>document.getElementById(id),keys=['age','bm','car','power'],eur=n=>Number(n).toLocaleString('fr-FR',{style:'currency',currency:'EUR'}),fr=n=>Number(n).toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2});
function draw(){
 const rows=grid.filter(x=>keys.every(k=>k==='bm'||x[k]===el(k).value)),a=rows.find(x=>x.bm===el('bm').value),m=+el('months').value;
 el('duration').textContent=m+' mois';
 el('price').textContent=eur(a.premium*m/12);
 el('calc').textContent=fr(a.frequency*100)+' sinistres pour 100 années-contrat × '+eur(a.severity)+' par sinistre ÷ 100 = '+eur(a.premium)+' par an.';
 el('support').textContent=a.policies+' contrats similaires dans l’apprentissage, dont '+a.claims+' avec au moins un sinistre.'+(a.claims<30?' Effectif faible, résultat fragile.':'');
 el('bars').replaceChildren();
 for(const x of rows){let row=document.createElement('div');row.className='line';let text=document.createElement('span'),bar=document.createElement('i'),value=document.createElement('b');text.textContent=x.bm;bar.style.width=100*x.premium/Math.max(...rows.map(y=>+y.premium))+'%';if(x===a)bar.className='active';value.textContent=eur(x.premium*m/12);row.append(text,bar,value);el('bars').append(row)}
}
document.querySelector('form').addEventListener('input',draw);document.querySelector('form').onreset=()=>setTimeout(draw,0);draw()""".replace('DATA',json.dumps(g,ensure_ascii=False))
tail=r['tail']
s=f"""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Prime pure automobile • Axel Loukou</title><style>{css}</style>
<header><small>AXEL LOUKOU　 /　 ACTUARIAT　 /　 04</small><h1>Combien coûte le risque automobile ?</h1>Responsabilité civile en France • Étude de tarification en R • freMTPL2</header>
<nav><a href="#simulation">Simulateur</a><a href="#freq">Fréquence</a><a href="#sev">Coût</a><a href="#validation">Validation</a><a href="#method">Sources</a></nav>
<section><article><strong>{fmt(raw[0])}</strong>polices</article><article><strong>{fmt(raw[1])}</strong>sinistres chiffrés</article><article><strong>{pct(raw[1]/raw[3])}</strong>fréquence annuelle¹</article><article><strong>{money(r['cost']/raw[3])}</strong>charge par année-contrat</article></section>
<p>¹ Nombre de sinistres pour 100 années-contrat, à distinguer du pourcentage de conducteurs sinistrés. Le portefeuille représente {fmt(raw[3],1)} années d’exposition et {money(r['cost'])} de charge cumulée.</p>
<aside><b>Le nombre de sinistres est bien estimé, leur coût beaucoup moins.</b> Sur les {fmt(t[0])} polices de test, le modèle prévoit {fmt(r['poisson'][1])} sinistres pour {fmt(t[2])} observés. La prime pure annuelle prévue atteint {money(t[6])} contre {money(t[5])} de charge réelle, soit une sous-estimation de {pct(1-t[6]/t[5])}.</aside>
<h2 id="simulation">01　Simuler la prime pure</h2>
<p>Choisissez un profil parmi 240 combinaisons. La fréquence annuelle estimée par Poisson est multipliée par le coût moyen Gamma, puis par la fraction d’année couverte. Le coefficient 50 correspond à un bonus-malus de 0,50. La puissance désigne une classe ordonnée du fichier.</p>
<form><section>{fields()}</section><label>Durée de couverture • <b id="duration">12 mois</b><input type="range" min="1" max="12" value="12" id="months"></label><button type="reset">Profil initial</button></form>
<aside><output id="price"></output><div id="calc"></div><p id="support"></p></aside>
<h3>Effet du bonus-malus à profil identique</h3><div id="bars"></div>
<p>La barre verte indique le profil sélectionné. Les coefficients sont communs aux profils, sans interaction. Une combinaison rare ou absente peut donc produire une estimation par extrapolation. Le seuil d’alerte de 30 contrats sinistrés est indicatif.</p>
<p>Simulation pédagogique sur données historiques, hors frais, taxes, marge, réassurance et inflation. Elle ne constitue pas un devis. La version web lit la grille produite en R. Le <a href="https://github.com/aayloukou/insurance-pricing-actuarial-modeling/blob/main/app.R">tableau de bord R Shiny</a> utilise les mêmes estimations.</p>
<h2 id="freq">02　Combien de sinistres attendre ?</h2>
<p>La séparation aléatoire par police réserve {fmt(r['train'])} contrats à l’apprentissage et {fmt(t[0])} au test. Les deux GLM utilisent l’âge du conducteur, le bonus-malus, l’âge du véhicule et sa puissance. Le logarithme de l’exposition entre dans le prédicteur avec un coefficient fixé à 1. Six mois représentent ainsi la moitié de la charge annuelle attendue.</p>
{frequency}
<p>¹ Erreur absolue moyenne du nombre de sinistres par police. Une déviance plus basse est préférable. La dispersion de Pearson de {fmt(r['disp'],2)} suggère une surdispersion. La binomiale négative réduit très légèrement la déviance, mais Poisson se rapproche davantage du nombre total observé. La grille privilégie ce dernier pour sa simplicité et sa calibration globale.</p>
<h2 id="sev">03　Quel est le coût d’un sinistre ?</h2>
<p>Sur l’ensemble du portefeuille, la médiane est de {money(r['median'])} et la moyenne de {money(r['cost']/raw[1])}. Les 1 % de sinistres les plus coûteux concentrent {pct(r['top'])} de la charge. Le GLM Gamma à lien logarithmique porte sur les montants strictement positifs, un enregistrement par sinistre.</p>
{severity}
<p>Le modèle Gamma améliore la déviance par rapport au coût constant, mais son erreur absolue moyenne augmente. Le coût réel moyen du test est de {money(r['actual'])}. Les résultats ne justifient pas de considérer le modèle comme prêt à tarifer un portefeuille réel.</p>
<h3>Que se passe-t-il si on plafonne les très gros sinistres ?</h3>
<p>Le sinistre maximal du test atteint {money(tail[0])}, soit {pct(tail[1])} de sa charge. On fixe le plafond au 99ᵉ percentile de l’apprentissage ({money(tail[2])}), puis on réestime Gamma sur les coûts plafonnés. La fréquence reste identique.</p>
{table('Couverture|Observé / an|Prévu / an|Écart relatif',[[k,money(a),money(b),pct(b/a-1)] for k,a,b in [('Intégrale',t[5],t[6]),('Plafonnée',tail[3],tail[4])]])}
<p>Le scénario plafonné change le risque couvert. Pour revenir à une couverture intégrale, il faudrait estimer séparément le coût attendu au-delà du plafond.</p>
<h2 id="validation">04　Quels profils sont mal calibrés ?</h2>
<p>Sur les données de test, les montants par an sont rapportés à la somme des expositions. L’écart compare la prévision à l’observation. Les profils reflètent aussi les différences de composition du portefeuille.</p>
<h3>Âge du conducteur</h3>{compare('by_age','Âge')}
<h3>Bonus-malus</h3>{compare('by_bm','Coefficient')}
<p>Les 18–24 ans représentent {fmt(r['by_age']['18–24'][0])} polices de test, avec {fmt(tail[5])} sinistres au-dessus du plafond. L’écart sur ce groupe mérite un examen des dossiers lourds avant de modifier les coefficients.</p>
<aside><b>Décision proposée.</b> Conserver Poisson comme référence de fréquence. Refaire la validation sur plusieurs découpages, chiffrer l’incertitude par rééchantillonnage des polices et modéliser séparément les coûts extrêmes avant toute utilisation commerciale.</aside>
<h2 id="method">05　Contrôles et limites</h2>
<p>Les identifiants de police sont uniques dans la table de fréquence. Après rapprochement, {r['orphan']} sinistre sans contrat, {r['mismatch']} contrat avec écart de dénombrement et {raw[5]} coût non positif. Les {fmt(raw[4])} expositions supérieures à un an sont conservées sans plafonnement. Le contrôle réconcilie les montants avant et après agrégation. Le découpage est aléatoire et ne mesure pas la stabilité sur une année future.</p>
<footer><p>Axel Loukou • <a href="https://github.com/aayloukou/insurance-pricing-actuarial-modeling">Modèles, résultats et application R</a></p>Source • <a href="https://github.com/dutangc/CASdatasets/blob/master/man-md/freMTPL2sev.md">CASdatasets, freMTPL2freq et freMTPL2sev</a>. Montants interprétés en euros historiques. Calculs sous {r['version']}.</footer><script>{js}</script></html>"""
Path('docs').mkdir(exist_ok=True)
Path('docs/index.html').write_text(s,encoding='utf8')


from comparison import publish
publish()
