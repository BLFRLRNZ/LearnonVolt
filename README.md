# LearnOnVolt

![LearnOnVolt: impara l'elettricità in tre laboratori 3D](anteprima.jpg)

Un'app per imparare l'elettricità facendo. Ci sono tre laboratori, ognuno parte da un ambiente 3D vuoto e ogni lezione fa comparire un pezzo da provare:

- **Circuiti**: un banco di lavoro con pila, fili, lampadina, interruttore, resistenza, LED e multimetro.
- **Elettricista**: la stanza di una casa, dal contatore al quadro, ai cavi nei tubi, alla lampada con il suo interruttore e al deviatore.
- **Schede e PCB**: una scheda che nasce strato dopo strato, dal laminato ai componenti saldati.

L'alone arancione dice dove c'è tensione, i trattini che scorrono dicono dove passa corrente, e i due display in basso le misurano.

## Cosa c'è nella versione 0.1

- Le prime 5 lezioni di ogni laboratorio, più la lezione del deviatore (16 lezioni su 32 previste).
- I pezzi si toccano nella scena per leggerne la scheda; interruttori e selettori funzionano davvero.
- **Atlante**: l'elenco dei pezzi incontrati, da riaprire nel loro laboratorio.
- **Percorso**: tutte le lezioni, quelle fatte e quelle in arrivo.
- I progressi restano salvati nel browser del dispositivo. Non c'è nessun server e nessun dato lascia il telefono.
- `banco.html` contiene gli strumenti della prima versione (il banco libero per costruire circuiti e il simulatore del magnete nella bobina), raggiungibili dal Percorso.

## Aprirla e installarla sul telefono

1. Nel repository: **Settings → Pages → Build and deployment → Deploy from a branch → `main`, cartella `/ (root)` → Save**.
2. Dopo un paio di minuti l'app è su <https://blfrlrnz.github.io/LearnonVolt/>.
3. Dal telefono apri quell'indirizzo e scegli **Aggiungi alla schermata Home** (su iPhone dal tasto Condividi di Safari). Si apre a schermo intero con la sua icona e, dopo la prima apertura, funziona anche senza linea.

## I file

| File | A cosa serve |
|---|---|
| `index.html` | Tutta l'app: schermate, scene 3D e codice in una pagina sola |
| `banco.html` | Banco libero e magnete nella bobina (usa Three.js dalla rete) |
| `manifest.webmanifest`, `sw.js` | Installazione sul telefono e uso senza linea |
| `icons/`, `anteprima.jpg` | Icona dell'app e immagine di anteprima dei link |
| `fonts/` | Barlow e Barlow Semi Condensed (licenza SIL Open Font) |
| `src/` | I sorgenti che generano tutto il resto |

## Rigenerare l'app

`index.html` non si modifica a mano: lo scrive `src/app.py` partendo dalle scene e dai testi.

```
python3 src/app.py --senza-immagini     # riscrive index.html, banco.html, manifest e sw.js
python3 src/app.py                      # rifà anche icone e anteprima (servono Playwright e Chrome)
python3 src/appsweep.py 390x844 360x640 # passa tutti gli stati dell'app e segnala testo tagliato o errori
```

- `src/iso3d.py`: il piccolo motore che disegna le scene in assonometria.
- `src/scenes.py`: le tre scene (banco, stanza, scheda) e quello che compare a ogni lezione.
- `src/build.py`: i modelli delle schermate, i testi delle lezioni e le schede dei pezzi.
- `src/appsrc/runtime.js`: il motore dell'app (modelli, navigazione, progressi salvati).
- `src/logo.py`, `src/brand.py`: icona e scritta.
- `src/banco/`: i sorgenti di `banco.html`.
