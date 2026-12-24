# LearnOnVolt

![LearnOnVolt: impara l'elettricità in tre laboratori 3D](anteprima.jpg)

Un'app per imparare l'elettricità facendo. Ci sono tre laboratori, ognuno parte da un ambiente 3D vuoto e ogni lezione fa comparire un pezzo da provare:

- **Circuiti**: un banco di lavoro che parte da pila, fili e lampadina e arriva a condensatore, diodi, transistor, breadboard, bobina e alimentatore.
- **Elettricista**: la stanza di una casa, dal contatore al quadro, ai cavi nei tubi, alla lampada col suo interruttore, fino alle prese, alla messa a terra, a bagno e cucina e alla ricerca di un guasto.
- **Schede e PCB**: una scheda che nasce strato dopo strato, dal laminato ai componenti saldati, e poi si guarda dentro: vie, piano di massa, schema, produzione.

L'alone arancione dice dove c'è tensione, i trattini che scorrono dicono dove passa corrente, e i due display in basso le misurano.

## Cosa c'è nella versione 0.13

- **Annulla e Rifai sui due banchi**: due tasti sotto la freccia per tornare alla home, su Circuito e Breadboard. Ogni tocco torna indietro di una mossa (un pezzo messo, tolto o girato, un valore cambiato, lo Svuota, la grandezza del banco) e Rifai la rimette. La storia tiene le ultime 50 mosse.
- **Solo le mosse che costruiscono**: accendere un interruttore, premere un pulsante o fare buio non entrano nella storia, così non si mettono in mezzo. Un filo steso trascinando il dito vale una mossa sola.
- **Sul computer** vanno anche Ctrl+Z (o Cmd+Z) e Ctrl+Maiusc+Z.
- **Breadboard più grande sul telefono**: l'inquadratura segue la basetta e i fori vengono un po' più larghi.

Dalla versione 0.12:

- **La breadboard**: il banco ha una terza faccia, tra Circuito e PCB. È una basetta vera: i binari del + e del −, le colonne da cinque fori, il solco al centro. La pila da 9 V è già attaccata ai binari in alto.
- **Si impara a usarla in sette passi**: le colonne, i binari, il solco, poi un circuito costruito un pezzo alla volta fino al LED acceso. Ogni passo aspetta che tu lo faccia, e se sbagli dice che cosa non va.
- **Si guarda dentro**: con un tocco la plastica diventa trasparente e si vedono le lamelle di metallo. Toccando un foro si accende la lamella a cui appartiene; l'alone arancione mostra fin dove arriva la tensione.
- **I pezzi si infilano da foro a foro**: tocchi il primo foro e poi il secondo, oppure trascini il dito. Ci sono cavetti, resistenze, LED, pulsante (a cavallo del solco), cicalino, condensatore, diodo, fotoresistenza e transistor, su basette da 17, 23 o 29 colonne.
- **Riconosce gli errori tipici**: due gambe sulla stessa lamella, il LED al contrario o senza resistenza, i binari in basso non collegati alla pila, una gamba rimasta sola nella sua colonna, il cortocircuito.
- **Banco libero coi fori più fitti**: il passo è dimezzato, da 9 × 7 fino a 23 × 17 fori. I fili vanno anche in diagonale e si stendono trascinando il dito da un foro all'altro. I circuiti salvati prima si convertono da soli.

Dalla versione 0.11:

- **Luce vera**: una luce principale di lato con le sue ombre morbide, una stanza di pannelli luminosi che si specchia negli oggetti, colori mescolati in luce lineare. I pezzi fanno ombra sul banco, sulla scheda e l'uno sull'altro.
- **Materia**: il metallo riflette (ottone, acciaio, rame, stagno), la plastica ha il suo lucido, il vetro è trasparente e prende i riflessi, gli spigoli sono smussati.
- **Pezzi rimodellati**: resistenze a osso di cane con le fasce che seguono la forma, LED di resina con dentro asta e incudine, condensatori con la guaina, la fascia del meno e l'incisione di sicurezza, lampadine di vetro col filamento, fusibili di vetro, avvolgimenti di rame filo per filo, motorino con la cassa di lamiera, pila con i due bottoni a pressione, interruttori a coltello con le colonnine a vite. Gli stessi modelli stanno sul banco libero, sulle schede e nel laboratorio Circuiti.
- **Per i dispositivi lenti**: se i fotogrammi arrivano a fatica l'app prima disegna meno pixel, poi rinuncia alle ombre. Dove il browser disegna senza scheda grafica parte da sola una resa leggera.
- Le ombre si ricalcolano solo quando un pezzo si muove, compare o sparisce: girare la scena non costa di più.

Dalla versione 0.10:

- **Dal circuito alla scheda**: il banco ha due facce, Circuito e PCB. Prendi il circuito che hai montato, uno degli otto già pronti o una scheda vuota, e ne fai un circuito stampato.
- **La progetti tu**: trascini i pezzi col dito, li giri, allarghi o stringi la scheda. Poi tracci le piste, toccando due piazzole o tirandole col dito. L'app rispetta le distanze, rifiuta un collegamento che sarebbe un cortocircuito e, se sopra non c'è posto, scende sotto con un foro di passaggio. Se preferisci, dispone e traccia da sola.
- **Il piano di massa** occupa la faccia di sotto. Si apre attorno a tutto quello che non è massa e raccoglie la corrente che torna alla pila: lo vedi in trasparenza mentre disegni, e capovolgendo la scheda quando è finita.
- **La fabbrica, in diciassette passaggi**: piano di massa, isolante, rame, pressa, fori, rame nei fori, film sensibile alla luce, laser, sviluppo, incisione, pulizia, vernice, scritte, stagno o oro, taglio, collaudo, montaggio. Le macchine passano sulla tua scheda, con le tue piste, e un disegno di taglio mostra ogni volta lo strato in più.
- **Le ultime scelte sono tue**: sei colori di vernice, piazzole in stagno o in oro, il nome stampato sulla scheda. Gli strati si aprono a ventaglio con un tocco.
- **Alla fine si accende**: la corrente passa per le piste che hai disegnato, e interruttori, pulsanti e sensori funzionano come sul banco. Se hai dimenticato una pista il collaudo la trova, e il circuito non va.
- **Corretto**: su un dispositivo lento la scena in 3D poteva restare vuota finché non la si toccava.

Dalle versioni precedenti:

- **Banco libero, tutti i pezzi sempre a portata**: al posto della striscia e del cassetto da aprire e chiudere c'è un pannello fisso. Su tablet e computer i pezzi si vedono tutti insieme; sul telefono il pannello scorre con un dito, e filo e gomma restano fermi al loro posto.
- **Sette pezzi nuovi, venticinque in tutto**: voltmetro, amperometro, relè, cella solare, elettrocalamita, termistore, filo caldo. Ognuno ha il suo simbolo, il modello da rigirare e la scheda.
- **Voltmetro e amperometro** mostrano il numero sul loro schermo, col segno. Se li monti nel posto sbagliato il banco lo dice: il voltmetro messo in fila fa da tappo, l'amperometro a cavallo della pila è un cortocircuito.
- **Il relè** ha quattro piedini e due circuiti separati: una corrente piccola nella bobina ne comanda una più grande. Col contatto a riposo chiuso, alimentato da sé stesso, vibra come un vecchio campanello.
- **La cella solare** lavora al sole, con le nuvole o al buio; **l'elettrocalamita** solleva una sferetta d'acciaio; **il termistore** si scalda con un tocco; **il filo caldo** diventa rovente e poi si raffredda piano.
- **Con la corrente alternata il banco si spiega meglio**: dice che cosa succede in un'onda intera, invece di cambiare frase di continuo.
- **Svuotare il banco si può annullare**, con un tocco.
- **Tutte e 32 le lezioni sono pronte**: 12 di Circuiti, 10 di Elettricista, 10 di Schede e PCB.
- **Elettricista ha tutte e dieci le lezioni.** Dopo il deviatore arrivano: le prese, la messa a terra, bagno e cucina, cerca il guasto.
- **Le prese**: una linea coi fili più grossi, che passa da una presa all'altra. Accendi una stufetta e poi due: le correnti si sommano e, arrivati a 4,4 kW, il contatore stacca tutta la casa.
- **La messa a terra**: una lavatrice con un filo che tocca la carcassa. Con la terra la dispersione corre al dispersore e il differenziale stacca; senza, la carcassa resta a 230 V e nessuno se ne accorge.
- **Bagno e cucina**: le due stanze accanto prendono forma. In bagno le zone attorno alla vasca, con la presa che si può mettere e quella che no; in cucina la linea dedicata a forno e piano cottura.
- **Cerca il guasto**: la luce non si accende. Col tester misuri al quadro, in scatola e alla lampada, trovi il morsetto lento e lo stringi.
- **Otto pezzi di Elettricista con la loro scheda** e un modello da rigirare: presa, stufetta, dispersore di terra, differenziale, zone del bagno, linea dedicata, tester, morsetto lento.
- Il display della corrente segna milliampere per le luci e ampere per le prese.
- **Circuiti ha tutte e dodici le lezioni.** Dopo le prime cinque il banco si riordina a ogni lezione col suo circuito: serie e parallelo, il condensatore, il diodo e il ponte, il transistor, la breadboard, il magnete e la bobina, l'alimentatore.
- **Serie e parallelo**: due lampadine e tre modi di collegarle. I display dicono quando si dividono la tensione e quando sommano le correnti.
- **Il condensatore tiene acceso il LED**: apri l'interruttore e per un paio di secondi la corrente la dà lui, mentre sul display la tensione cala.
- **La pila si gira**: il diodo da solo blocca e la lampadina si spegne; il ponte di quattro diodi raddrizza e il LED resta acceso.
- **Il transistor** con la base staccata, con 22 kΩ e con 4,7 kΩ: una corrente piccola ne comanda una cento volte più grande.
- **La breadboard si guarda dentro**: la plastica diventa trasparente e si vedono le strisce di metallo che uniscono i fori. C'è anche l'errore classico: un piedino nel foro accanto.
- **Il magnete cade nella bobina**, al rallentatore: la tensione va prima da un verso e poi dall'altro, e si accende prima un LED e poi l'altro. Se risale piano, niente.
- **L'alimentatore**: trasformatore, ponte e condensatore, con un oscilloscopio che mostra l'onda alternata, le gobbe raddrizzate e la continua spianata.
- **Dieci pezzi di Circuiti con la loro scheda** e un modello da rigirare: due lampadine, condensatore, diodo, ponte di diodi, transistor, breadboard, bobina, magnete, trasformatore, oscilloscopio.
- **Schede e PCB ha tutte e dieci le lezioni.** Dopo le prime cinque arrivano: fori e vie, SMD e THT, il piano di massa, dallo schema al layout, come si produce.
- **Vista in trasparenza**: la scheda diventa di vetro, con lo spessore ingrandito cinque volte. Si vedono il rame di sopra (arancio), quello di sotto (azzurro) e le vie, colonnine di rame che uniscono le due facce.
- **A foro passante o in superficie**: un selettore lascia sulla scheda una sola famiglia di componenti, e si vede chi la attraversa coi piedini e chi ci sta solo appoggiato.
- **Il piano di massa si accende e si spegne**: con il piano la corrente di ritorno scende in una via e torna dritta al morsetto; senza, fa il giro lungo su una pista.
- **Lo schema elettrico** sta in piedi dietro la scheda: scegli un collegamento (+5 V, 3,3 V, massa) e si accende sia sullo schema sia sul rame.
- **La produzione**: il pannello con quattro schede nella cornice, la pasta saldante sulle piazzole, i pezzi saldati dal forno.
- **Otto pezzi di Schede e PCB con la loro scheda** e un modello da rigirare: via, strato di sotto, montaggio a foro passante, montaggio superficiale, piano di massa, schema, pannello, pasta saldante.
- **Banco libero che vive nel tempo**: venticinque pezzi da appoggiare tra due punti, e ognuno fa qualcosa. Ci sono anche i pezzi a tre piedini: il deviatore, che sceglie tra due strade, e il transistor, che una piccola corrente in base apre o chiude. Il motorino fa girare l'elica, il cicalino suona, il condensatore si carica piano, la corrente alternata va e viene, il fusibile salta, la fotoresistenza reagisce a luce e buio, il potenziometro regola, il pulsante torna su da solo. Un LED senza resistenza brilla troppo e dopo un attimo si brucia.
- **Il banco capisce che cosa monti** e lo dice: pile in fila (in serie) o affiancate (in parallelo), lampadine che si dividono la tensione, il LED al contrario o con pochi volt, il cortocircuito.
- **Banco che si allarga**: quattro grandezze. Con due dita (o il tasto destro del mouse) sposti la vista.
- **Bobina col magnete**: l'esperimento da cui è nata l'app. Lasci cadere il magnete nel tubo e, al rallentatore, vedi il lampo del LED e la corrente che frena la caduta.
- **Una scheda per ogni pezzo**: nei laboratori e sul banco ogni pezzo si isola, si rigira e racconta com'è fatto, come funziona e a che cosa stare attenti. Hanno la loro scheda anche fili, scatole di derivazione, quarzo, connettore e i deviatori della lezione 6. Contatore e quadro elettrico si aprono; all'interruttore a parete si toglie la placca per vedere meccanismo e morsetti.
- **Scene in 3D vero**: un dito gira, due dita avvicinano e spostano; col mouse trascini, usi la rotella e il doppio clic riporta alla vista iniziale.
- **Si adatta allo schermo**: telefono, tablet in piedi, tablet sdraiato e computer hanno ciascuno la sua impaginazione.
- Con le lezioni ci sono l'**Atlante**, che raccoglie i pezzi incontrati, e il **Percorso**, che le mette tutte in fila.
- I progressi, il circuito del banco e la tua scheda restano salvati nel browser del dispositivo. Non c'è nessun server e nessun dato lascia il telefono.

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
python3 src/appscheda.py 390x844        # progetta, fabbrica e accende una scheda come farebbe una persona
python3 src/appwalk.py                  # percorre le lezioni dei tre laboratori, legge i display e controlla progressi, Percorso e Atlante
```

- `src/scenes.py`: le tre scene (banco, stanza, scheda), quello che compare a ogni lezione e i modelli da aprire.
- `src/rec3d.py`, `src/defs3d.py`: trasformano le scene in elenchi di solidi per il 3D.
- `src/appsrc/lov3d.js`: il motore 3D (modelli, luci e ombre, materiali, camera, gesti, punti toccabili, gruppi che si muovono, inquadrature).
- `src/appsrc/parts3d.js`: i pezzi, modellati una volta sola (resistenza, LED, condensatore, lampadina, interruttori, pila, motorino e gli altri) e usati dal banco, dalle schede e dai laboratori.
- `src/appsrc/banco_libero.js`: il banco libero; il circuito lo risolve `src/banco/bench.js`.
- `src/appsrc/breadboard.js`: la breadboard (lamelle, pezzi da foro a foro, guida, errori tipici); usa lo stesso motore del banco.
- `src/appsrc/pcb_model.js`: la scheda come la vede un programma di progetto (collegamenti, impronte dei pezzi, disposizione, tracciatura delle piste su due facce, piano di massa, distanze).
- `src/appsrc/pcb_scene.js`: la scheda in 3D (pezzi montati, strati, macchine della fabbrica); `src/appsrc/pcb_libera.js`: la schermata.
- `src/appsrc/magnete.js`: il magnete che cade nella bobina (flusso, tensione indotta, frenata).
- `src/appsrc/runtime.js`: il motore dell'app (modelli delle schermate, navigazione, progressi salvati).
- `src/build.py`: i modelli delle schermate, i testi delle lezioni e le schede dei pezzi.
- `src/iso3d.py`: il disegno in assonometria usato per le tavole di progetto.
- `src/logo.py`, `src/brand.py`: icona e scritta.
- `src/appsrc/test_magnete.js`, `src/banco/test_bench.js`, `src/banco/test_tre.js`, `src/banco/test_nuovi.js`: le prove dei modelli (`node src/banco/test_tre.js` per deviatore e transistor, `node src/banco/test_nuovi.js` per relè, strumenti, cella solare e gli altri pezzi della 0.9, `node src/banco/test_pcb.js` per la scheda).
- `src/banco/progetti.js`: undici circuiti già disposti sulla griglia del banco, provati col motore; servono anche alle prove della scheda.
