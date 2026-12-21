# LearnOnVolt

![LearnOnVolt: impara l'elettricità in tre laboratori 3D](anteprima.jpg)

Un'app per imparare l'elettricità facendo. Ci sono tre laboratori, ognuno parte da un ambiente 3D vuoto e ogni lezione fa comparire un pezzo da provare:

- **Circuiti**: un banco di lavoro con pila, fili, lampadina, interruttore, resistenza, LED e multimetro.
- **Elettricista**: la stanza di una casa, dal contatore al quadro, ai cavi nei tubi, alla lampada con il suo interruttore e al deviatore.
- **Schede e PCB**: una scheda che nasce strato dopo strato, dal laminato ai componenti saldati.

L'alone arancione dice dove c'è tensione, i trattini che scorrono dicono dove passa corrente, e i due display in basso le misurano.

## Cosa c'è nella versione 0.3

- **Si adatta allo schermo**: sul telefono la colonna di sempre; sul tablet in piedi la stessa, più larga e più grande; sul tablet sdraiato e sul computer la scena prende tutto lo schermo e gli strumenti stanno in una colonna a destra. Col mouse si trascina per girare, la rotella avvicina e il doppio clic riporta alla vista iniziale.
- **Scene in 3D vero**: si girano con un dito e si avvicinano con due. Un muro che finisce davanti si fa trasparente.
- **Pezzi da esplorare**: tocchi un pezzo, resta solo lui e lo rigiri come vuoi. Contatore e quadro elettrico si aprono per vedere dentro.
- **Banco libero**: un ripiano vuoto e otto attrezzi (filo, pila, bobina col magnete, lampadina, interruttore, resistenza, LED, gomma). Appoggi i pezzi tra due punti e il circuito funziona davvero: se manca la resistenza il LED si brucia, se colleghi i poli c'è il cortocircuito.
- **Bobina col magnete**: l'esperimento da cui è nata l'app, ora un pezzo del banco. Lasci cadere il magnete nel tubo e, al rallentatore, vedi il lampo del LED e la corrente che frena la caduta. Puoi cambiare il numero di spire.
- Le prime 5 lezioni di ogni laboratorio, più la lezione del deviatore (16 lezioni su 32 previste).
- **Atlante** dei pezzi incontrati e **Percorso** con tutte le lezioni, fatte e in arrivo.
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
```

- `src/scenes.py`: le tre scene (banco, stanza, scheda), quello che compare a ogni lezione e i modelli da aprire.
- `src/rec3d.py`, `src/defs3d.py`: trasformano le scene in elenchi di solidi per il 3D.
- `src/appsrc/lov3d.js`: il motore 3D (modelli, camera, gesti, punti toccabili).
- `src/appsrc/banco_libero.js`: il banco libero; il circuito lo risolve `src/banco/bench.js`.
- `src/appsrc/magnete.js`: il magnete che cade nella bobina (flusso, tensione indotta, frenata).
- `src/appsrc/runtime.js`: il motore dell'app (modelli delle schermate, navigazione, progressi salvati).
- `src/build.py`: i modelli delle schermate, i testi delle lezioni e le schede dei pezzi.
- `src/iso3d.py`: il disegno in assonometria usato per le tavole di progetto.
- `src/logo.py`, `src/brand.py`: icona e scritta.
- `src/appsrc/test_magnete.js`, `src/banco/test_bench.js`: le prove dei due modelli (`node src/appsrc/test_magnete.js`).
