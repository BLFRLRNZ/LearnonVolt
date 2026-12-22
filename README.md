# LearnOnVolt

![LearnOnVolt: impara l'elettricità in tre laboratori 3D](anteprima.jpg)

Un'app per imparare l'elettricità facendo. Ci sono tre laboratori, ognuno parte da un ambiente 3D vuoto e ogni lezione fa comparire un pezzo da provare:

- **Circuiti**: un banco di lavoro con pila, fili, lampadina, interruttore, resistenza, LED e multimetro.
- **Elettricista**: la stanza di una casa, dal contatore al quadro, ai cavi nei tubi, alla lampada con il suo interruttore e al deviatore.
- **Schede e PCB**: una scheda che nasce strato dopo strato, dal laminato ai componenti saldati, e poi si guarda dentro: vie, piano di massa, schema, produzione.

L'alone arancione dice dove c'è tensione, i trattini che scorrono dicono dove passa corrente, e i due display in basso le misurano.

## Cosa c'è nella versione 0.6

- **Schede e PCB ha tutte e dieci le lezioni.** Dopo le prime cinque arrivano: fori e vie, SMD e THT, il piano di massa, dallo schema al layout, come si produce.
- **Vista in trasparenza**: la scheda diventa di vetro, con lo spessore ingrandito cinque volte. Si vedono il rame di sopra (arancio), quello di sotto (azzurro) e le vie, colonnine di rame che uniscono le due facce.
- **A foro passante o in superficie**: un selettore lascia sulla scheda una sola famiglia di componenti, e si vede chi la attraversa coi piedini e chi ci sta solo appoggiato.
- **Il piano di massa si accende e si spegne**: con il piano la corrente di ritorno scende in una via e torna dritta al morsetto; senza, fa il giro lungo su una pista.
- **Lo schema elettrico** sta in piedi dietro la scheda: scegli un collegamento (+5 V, 3,3 V, massa) e si accende sia sullo schema sia sul rame.
- **La produzione**: il pannello con quattro schede nella cornice, la pasta saldante sulle piazzole, i pezzi saldati dal forno.
- **Otto pezzi nuovi con la loro scheda** e un modello da rigirare: via, strato di sotto, montaggio a foro passante, montaggio superficiale, piano di massa, schema, pannello, pasta saldante.
- **Banco libero che vive nel tempo**: diciotto pezzi da appoggiare tra due punti, e ognuno fa qualcosa. Ci sono anche i pezzi a tre piedini: il deviatore, che sceglie tra due strade, e il transistor, che una piccola corrente in base apre o chiude. Il motorino fa girare l'elica, il cicalino suona, il condensatore si carica piano, la corrente alternata va e viene, il fusibile salta, la fotoresistenza reagisce a luce e buio, il potenziometro regola, il pulsante torna su da solo. Un LED senza resistenza brilla troppo e dopo un attimo si brucia.
- **Il banco capisce che cosa monti** e lo dice: pile in fila (in serie) o affiancate (in parallelo), lampadine che si dividono la tensione, il LED al contrario o con pochi volt, il cortocircuito.
- **Banco che si allarga**: quattro grandezze, da 5 × 4 a 12 × 9 punti. Con due dita (o il tasto destro del mouse) sposti la vista.
- **Bobina col magnete**: l'esperimento da cui è nata l'app. Lasci cadere il magnete nel tubo e, al rallentatore, vedi il lampo del LED e la corrente che frena la caduta.
- **Una scheda per ogni pezzo**: nei laboratori e sul banco ogni pezzo si isola, si rigira e racconta com'è fatto, come funziona e a che cosa stare attenti. Hanno la loro scheda anche fili, scatole di derivazione, quarzo, connettore e i deviatori della lezione 6. Contatore e quadro elettrico si aprono; all'interruttore a parete si toglie la placca per vedere meccanismo e morsetti.
- **Scene in 3D vero**: un dito gira, due dita avvicinano e spostano; col mouse trascini, usi la rotella e il doppio clic riporta alla vista iniziale.
- **Si adatta allo schermo**: telefono, tablet in piedi, tablet sdraiato e computer hanno ciascuno la sua impaginazione.
- Le 10 lezioni di Schede e PCB, le prime 5 di Circuiti, le prime 5 di Elettricista più quella del deviatore (21 lezioni su 32 previste), con **Atlante** dei pezzi e **Percorso**.
- I progressi e il circuito del banco restano salvati nel browser del dispositivo. Non c'è nessun server e nessun dato lascia il telefono.

## Aprirla e installarla sul telefono

1. Nel repository: **Settings → Pages → Build and deployment → Deploy from a branch → `main`, cartella `/ (root)` → Save**.
2. Dopo un paio di minuti l'app è su <https://blfrlrnz.github.io/LearnonVolt/>.
3. Dal telefono apri quell'indirizzo e scegli **Aggiungi alla schermata Home** (su iPhone dal tasto Condividi di Safari). Si apre a schermo intero con la sua icona e, dopo la prima apertura, funziona anche senza linea.

## I file

| File | A cosa serve |
|---|---|
| `index.html` | Tutta l'app: schermate, scene e codice in una pagina sola |
| `vendor/three.min.js` | Three.js 0.147, la libreria che disegna il 3D (licenza MIT) |
| `manifest.webmanifest`, `sw.js` | Installazione sul telefono e uso senza linea |
| `icons/`, `anteprima.jpg` | Icona dell'app e immagine di anteprima dei link |
| `fonts/` | Barlow e Barlow Semi Condensed (licenza SIL Open Font) |
| `src/` | I sorgenti che generano tutto il resto |

## Rigenerare l'app

`index.html` non si modifica a mano: lo scrive `src/app.py` partendo dalle scene e dai testi.

```
python3 src/app.py --senza-immagini     # riscrive index.html, manifest e sw.js
python3 src/app.py                      # rifà anche icone e anteprima (servono Playwright e Chrome)
python3 src/appsweep.py 390x844 360x640 # passa tutti gli stati dell'app e segnala testo tagliato o errori
python3 src/appwalk.py                  # percorre le lezioni 5-10 di Schede e PCB e controlla progressi, Percorso e Atlante
```

- `src/scenes.py`: le tre scene (banco, stanza, scheda), quello che compare a ogni lezione e i modelli da aprire.
- `src/rec3d.py`, `src/defs3d.py`: trasformano le scene in elenchi di solidi per il 3D.
- `src/appsrc/lov3d.js`: il motore 3D (modelli, camera, gesti, punti toccabili, gruppi che si muovono, inquadrature).
- `src/appsrc/banco_libero.js`: il banco libero; il circuito lo risolve `src/banco/bench.js`.
- `src/appsrc/magnete.js`: il magnete che cade nella bobina (flusso, tensione indotta, frenata).
- `src/appsrc/runtime.js`: il motore dell'app (modelli delle schermate, navigazione, progressi salvati).
- `src/build.py`: i modelli delle schermate, i testi delle lezioni e le schede dei pezzi.
- `src/iso3d.py`: il disegno in assonometria usato per le tavole di progetto.
- `src/logo.py`, `src/brand.py`: icona e scritta.
- `src/appsrc/test_magnete.js`, `src/banco/test_bench.js`, `src/banco/test_tre.js`: le prove dei modelli (`node src/banco/test_tre.js` per deviatore e transistor).
