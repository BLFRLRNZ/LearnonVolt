"""Compone l'app LearnOnVolt (pagina unica + file per installarla) a partire dalle stesse scene e dagli stessi modelli della tela.

    python3 src/app.py [cartella di uscita] [--senza-immagini]

Senza cartella scrive in quella sopra src/. Le immagini (icone, anteprima) si rifanno con Chrome tramite Playwright;
con --senza-immagini restano quelle che ci sono.

Schermate: Home, i tre laboratori, la lezione del deviatore, Atlante, Percorso. Il motore è appsrc/runtime.js.
"""
import json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B
import scenes as S
import brand
import logo as LG
from iso3d import build as scene

ARGS = [x for x in sys.argv[1:] if not x.startswith('--')]
OUT = os.path.abspath(ARGS[0] if ARGS else os.path.join(HERE, '..'))       # nel repository: la cartella sopra src/
SITE = 'https://blfrlrnz.github.io/LearnonVolt/'
LABS = [('Lab-Circuiti', 'circuiti', 'Circuiti', 'Circuiti'), ('Lab-Elettricista', 'elettricista', 'Elettricista', 'Elettricista'), ('Lab-PCB', 'pcb', 'Schede', 'Schede e PCB')]
ENV = {'circuiti': 'Un banco di lavoro: pila, fili, componenti.', 'elettricista': 'La stanza di una casa: dal contatore alla luce.', 'pcb': 'Una scheda che nasce strato dopo strato.'}
SCENES = {'circuiti': 'banco', 'elettricista': 'casa', 'pcb': 'scheda'}
AFTER = {'circuiti': ('#/percorso', 'Vedi il percorso'), 'elettricista': ('#/percorso', 'Vedi il percorso'), 'pcb': ('#/percorso', 'Vedi il percorso')}
DETOUR = {'elettricista': {6: '#/elettricista/deviatore'}}      # lezioni che si fanno in una schermata tutta loro: il laboratorio le salta e manda lì
# i pezzi che sono comandi non hanno una scheda nel laboratorio: nell'Atlante serve comunque una riga
ACT_DESC = {('circuiti', 'interruttore'): 'Apre o chiude l’anello del circuito: aperto, la corrente si ferma dappertutto.',
            ('elettricista', 'interruttore'): 'Interrompe la fase prima della lampada: a luce spenta al portalampada non arriva tensione.',
            ('elettricista', 'guasto'): 'Il filo che sale alla lampada non è stretto nel suo morsetto: la tensione arriva in scatola e lì si ferma.',
            ('pcb', 'morsetto'): 'Porta sulla scheda i 5 volt dell’alimentazione: da qui partono le piste.'}
VERSION = '0.13'
# pezzi in più che hanno una scheda: fili, scatole e parti minori delle scene
EXTRA = {
 'circuiti': [dict(id='fili', frm=2, quiet=5, max=5, side='b', name='Fili', full='Fili di collegamento', desc='Portano la corrente da un pezzo all’altro: rosso per il lato del +, nero per il ritorno al −.', chips=['rame', 'guaina isolante'])],
 'elettricista': [dict(id='scatola', frm=3, quiet=5, side='b', name='Scatola', full='Scatola di derivazione', desc='Il punto dove i fili si incontrano e si uniscono: da qui la linea si dirama verso lampade, interruttori e prese.', chips=['giunzioni', 'coperchio a vista'])],
 'pcb': [dict(id='quarzo', frm=5, quiet=5, side='t', name='Quarzo', full='Quarzo', desc='Dà il ritmo al microcontrollore: un cristallo che vibra a una frequenza precisissima.', chips=['16 MHz', 'orologio del chip']),
         dict(id='connettore', frm=5, quiet=5, side='b', name='Connettore', full='Connettore a pettine', desc='Una fila di piedini che porta fuori dalla scheda i segnali del chip, per collegare sensori, fili o altre schede.', chips=['passo 2,54 mm', '6 piedini']),
         dict(id='smd', frm=5, quiet=5, side='b', name='LED del chip', full='LED comandato dal chip', desc='Un LED minuscolo a montaggio superficiale, con la sua resistenza accanto: lo accende e lo spegne il programma.', chips=['montaggio superficiale', 'resistenza in serie'])],
}
# le schede ricche dei pezzi dei laboratori: com'è fatto, come funziona, una cosa da ricordare
MORE = {
 ('circuiti', 'fili'): [('Come sono fatti.', 'Tanti fili sottilissimi di rame intrecciati, dentro una guaina di plastica. Alle estremità hanno puntali o coccodrilli per fare contatto.'),
                        ('Come funzionano.', 'Il rame oppone pochissima resistenza: ai due capi di un filo la tensione è quasi la stessa. Per il circuito, due punti uniti da un filo sono lo stesso punto.'),
                        ('I colori.', 'Sono una convenzione per non sbagliare: rosso dal +, nero verso il −. Il rame dentro è identico.')],
 ('elettricista', 'scatola'): [('Com’è fatta.', 'Una scatola di plastica murata, chiusa da un coperchio che resta a vista. I tubi corrugati vi entrano dai lati.'),
                               ('A che cosa serve.', 'I fili non si giuntano mai dentro i tubi: si uniscono qui, con morsetti a cappuccio o a leva, dove restano ispezionabili.'),
                               ('Da sapere.', 'Ogni giunzione unisce fili dello stesso colore: fase con fase, neutro con neutro, terra con terra.')],
 ('pcb', 'quarzo'): [('Com’è fatto.', 'Una lamina di cristallo di quarzo tra due elettrodi, chiusa in una capsula di metallo.'),
                     ('Come funziona.', 'Il quarzo si deforma se gli applichi una tensione e, deformandosi, ne produce una: in un circuito oscilla a una frequenza fissa, milioni di volte al secondo.'),
                     ('A che cosa serve.', 'È il metronomo del chip: ogni istruzione del programma avanza a tempo con lui. Gli orologi al quarzo funzionano allo stesso modo.')],
 ('pcb', 'connettore'): [('Com’è fatto.', 'Piedini dorati quadrati, distanti 2,54 mm (un decimo di pollice), tenuti in fila da una barretta di plastica nera e saldati alla scheda.'),
                         ('A che cosa serve.', 'Ogni piedino è collegato da una pista a un piedino del microcontrollore o all’alimentazione. Ci infili cavetti a innesto, senza saldare.'),
                         ('Da sapere.', 'È lo stesso passo delle breadboard e di molte schede per imparare: per questo i moduli si impilano.')],
 ('pcb', 'smd'): [('Com’è fatto.', 'Un LED grande come un chicco di riso, senza piedini: ha due piazzole metalliche sotto, saldate direttamente sulla scheda. Accanto c’è la sua resistenza, altrettanto piccola.'),
                  ('Come funziona.', 'Un piedino del microcontrollore va a 3,3 V e la corrente passa nella resistenza e nel LED; torna a 0 V e il LED si spegne. Il lampeggio è il programma che ripete questo scambio.'),
                  ('Da sapere.', 'I componenti a montaggio superficiale li posa una macchina e li salda un forno: per questo le schede moderne sono così piccole.')],
 ('circuiti', 'pila'): [('Com’è fatta.', 'Sei pilette da 1,5 V impilate in fila dentro l’involucro: per questo fa 9 V. I due bottoni in alto sono i poli: quello più piccolo e liscio è il +.'),
                        ('Come funziona.', 'Una reazione chimica tiene i due poli a tensioni diverse. Chiudendo il circuito la corrente esce dal +, attraversa i pezzi e rientra dal −.'),
                        ('Attenzione.', 'Non unire mai i due poli con un filo solo: è un cortocircuito, la pila scalda e si scarica in pochi minuti.')],
 ('circuiti', 'lampadina'): [('Com’è fatta.', 'Un filamento di tungsteno a spirale in un bulbo di vetro senz’aria. I due capi arrivano uno alla punta e uno alla vite dell’attacco.'),
                             ('Come funziona.', 'Il filamento frena la corrente e si scalda fino a diventare incandescente. Funziona in tutti e due i versi.'),
                             ('Da sapere.', 'Quasi tutta l’energia diventa calore e solo poca luce: per questo in casa oggi si usano i LED.')],
 ('circuiti', 'interruttore'): [('Com’è fatto.', 'Una lamella di metallo che si appoggia su un contatto o se ne stacca. Tra i contatti aperti resta aria, che non conduce.'),
                                ('Come funziona.', 'Chiuso è un pezzo di filo; aperto interrompe l’anello, e la corrente si ferma dappertutto, non solo lì.'),
                                ('Da sapere.', 'Non consuma niente: lascia passare o ferma. Il suo simbolo è un tratto sollevato tra due pallini.')],
 ('circuiti', 'resled'): [('La resistenza.', 'Un cilindretto con fasce colorate che ne dicono il valore in ohm. Non ha un verso: si monta come capita.'),
                          ('Il LED.', 'Una cupola di resina con dentro un cristallo. Il piedino lungo è il +; montato al contrario non si accende.'),
                          ('Perché stanno insieme.', 'Il LED lasciato solo farebbe passare troppa corrente e si brucerebbe. La resistenza in serie la limita a pochi milliampere.')],
 ('circuiti', 'multimetro'): [('Com’è fatto.', 'Uno strumento con un selettore al centro e due puntali: rosso per il +, nero per il −. Il selettore sceglie che cosa misurare.'),
                              ('Come si usa.', 'Per la tensione i puntali si appoggiano ai due capi del pezzo, in parallelo. Per la corrente va messo in fila, aprendo il circuito.'),
                              ('Attenzione.', 'Sulla portata della corrente è quasi un filo: appoggiato ai poli di una pila fa un cortocircuito.')],
 ('circuiti', 'serie'): [('In serie.', 'Una dopo l’altra sullo stesso filo: la corrente è la stessa per tutte e i volt della pila si dividono. Se ne sviti una, si spengono tutte.'),
                        ('In parallelo.', 'Ognuna collegata per conto suo ai due poli: tutte ricevono la tensione piena e le correnti si sommano. Se ne sviti una, le altre restano accese.'),
                        ('Da sapere.', 'In casa lampade e prese sono tutte in parallelo: per questo ognuna funziona da sola. I conti qui trattano la lampadina come una resistenza fissa: in una vera il filamento, più freddo, lascerebbe passare un po’ più di 50 mA.')],
 ('circuiti', 'condensatore'): [('Com’è fatto.', 'Due lunghi fogli di alluminio separati da un isolante sottilissimo, arrotolati in un cilindro. Questo, elettrolitico, ha un verso: la striscia chiara segna il piedino del meno.'),
                               ('Come funziona.', 'Collegato alla pila si riempie di carica finché arriva alla sua stessa tensione. Staccata la pila la restituisce a chi gliela chiede, e intanto la sua tensione cala.'),
                               ('Da sapere.', 'La capacità si misura in farad: più è grande, più a lungo regge. Qui 2200 microfarad tengono acceso il LED per un paio di secondi; sotto i 2 volt il LED non conduce più e la carica rimasta resta lì.')],
 ('circuiti', 'diodo'): [('Com’è fatto.', 'Un cristallo di silicio chiuso in un cilindretto nero con due piedini. La fascia chiara segna il catodo, il lato da cui la corrente esce.'),
                        ('Come funziona.', 'È una valvola a senso unico: nel verso giusto lascia passare la corrente e si tiene circa 0,7 volt; nell’altro la blocca. Anche il LED è un diodo: per questo ha un verso.'),
                        ('Da sapere.', 'Messo in fila all’alimentazione, protegge un circuito da una pila infilata al contrario.')],
 ('circuiti', 'ponte'): [('Com’è fatto.', 'Quattro diodi disposti a rombo. Due angoli opposti ricevono la tensione; dagli altri due esce: uno è sempre il più, l’altro sempre il meno.'),
                        ('Come funziona.', 'Da qualunque verso arrivi la tensione, conducono i due diodi orientati nel verso giusto e la corrente attraversa il carico sempre nella stessa direzione. Passando per due diodi si perdono circa 1,4 volt.'),
                        ('Da sapere.', 'È il cuore di ogni alimentatore: raddrizza la corrente alternata della presa, che cambia verso cento volte al secondo.')],
 ('circuiti', 'transistor'): [('Com’è fatto.', 'Un cristallo di silicio a tre strati dentro una capsula nera, con tre piedini: collettore (C), base (B) ed emettitore (E).'),
                             ('Come funziona.', 'Una piccola corrente che entra in base apre il passaggio tra collettore ed emettitore a una corrente fino a cento volte più grande. Senza corrente in base resta chiuso.'),
                             ('Da sapere.', 'Fa da interruttore comandato e da amplificatore. Un microcontrollore, che dai suoi piedini dà pochi milliampere, lo usa per accendere motori, relè e lampade. La base va sempre protetta con una resistenza.')],
 ('circuiti', 'breadboard'): [('Com’è fatta.', 'Una base di plastica con centinaia di fori. Sotto ogni fila corta di cinque fori c’è una molletta di metallo che li unisce; lungo il bordo corrono i due binari dell’alimentazione, uniti per tutta la lunghezza.'),
                             ('Come si usa.', 'Due piedini infilati nella stessa fila sono collegati; in file diverse no. I pezzi lunghi, come il LED qui, si mettono a cavallo della scanalatura centrale, che separa le due metà.'),
                             ('Da sapere.', 'Serve a provare un circuito in pochi minuti, prima di disegnare la scheda vera. L’errore più comune è proprio un piedino infilato nella fila accanto.')],
 ('circuiti', 'bobina'): [('Com’è fatta.', 'Filo di rame smaltato avvolto in centinaia di spire attorno a un tubo. Lo smalto isola ogni spira da quella accanto.'),
                         ('Come funziona.', 'Quando il magnete si avvicina o si allontana, il campo magnetico dentro la bobina cambia e nel filo nasce una tensione: è la legge di Faraday. Col magnete fermo, niente: conta il cambiamento.'),
                         ('Da sapere.', 'Ogni spira dà il suo contributo: più spire, più tensione. Così lavorano dinamo e centrali. Nel Banco libero trovi lo stesso pezzo: lì puoi cambiare le spire e quello che gli colleghi.')],
 ('circuiti', 'magnete'): [('Com’è fatto.', 'Un cilindretto di neodimio, il magnete più forte che si trovi in commercio. Ha due poli, nord e sud.'),
                          ('Che cosa fa.', 'Avvicinandosi alla bobina fa crescere il campo che la attraversa, allontanandosi lo fa calare: nei due casi la tensione ha verso opposto. Per questo si accende prima un LED e poi l’altro.'),
                          ('Da sapere.', 'La corrente che nasce nella bobina frena il magnete: è la legge di Lenz. L’energia elettrica non è gratis: la paga il movimento.')],
 ('circuiti', 'trasformatore'): [('Com’è fatto.', 'Due bobine avvolte sullo stesso nucleo di ferro, senza toccarsi. Quella collegata alla presa ha molte spire sottili; l’altra, poche e più grosse.'),
                                ('Come funziona.', 'La corrente alternata nella prima bobina crea nel ferro un campo magnetico che cambia di continuo, e quel campo fa nascere tensione nella seconda. Meno spire, meno tensione: qui 230 volt diventano 7,5.'),
                                ('Attenzione.', 'Funziona solo con l’alternata: con la continua il campo non cambia e dall’altra parte non esce nulla. Il lato a 230 volt è pericoloso: negli alimentatori veri sta chiuso e isolato, e non si tocca mai.')],
 ('circuiti', 'oscilloscopio'): [('Che cos’è.', 'Uno strumento che disegna come cambia la tensione nel tempo: verso destra scorre il tempo, verso l’alto sale la tensione.'),
                                ('Che cosa mostra qui.', 'All’uscita del trasformatore un’onda che va su e giù cinquanta volte al secondo. Dopo il ponte le mezze onde stanno tutte dallo stesso lato. Col condensatore resta quasi una linea dritta: il picco dell’onda, meno gli 1,4 volt del ponte.'),
                                ('Da sapere.', 'Il multimetro dà un numero solo; l’oscilloscopio fa vedere la forma. La pallina gialla sul filo è la sonda: dice dove sta guardando.')],
 ('elettricista', 'presa'): [('Com’è fatta.', 'Dietro la placca c’è una scatola murata con il frutto: tre alveoli chiusi da uno schermo che si apre solo quando i due spinotti entrano insieme. Sul retro, tre morsetti a vite: giralo per vederli.'),
                            ('Come si collega.', 'La linea entra ed esce dagli stessi morsetti e prosegue verso la presa dopo: tutte le prese sono in parallelo. Marrone e blu ai lati, giallo-verde al centro.'),
                            ('Da sapere.', 'Per le prese da 16 ampere servono fili da 2,5 mm² e un magnetotermico da 16 A. La presa bipasso accetta sia le spine piccole da 10 A sia quelle grandi da 16.')],
 ('elettricista', 'stufetta'): [('Che cos’è.', 'Una resistenza che la corrente arroventa: tutta l’energia elettrica diventa calore. Per questo è tra i carichi più pesanti di casa.'),
                               ('I conti.', 'Potenza diviso tensione dà la corrente: 2200 watt diviso 230 volt fanno 9,6 ampere. Due stufette insieme chiedono 19 ampere, cioè 4,4 chilowatt.'),
                               ('Da sapere.', 'Con un contratto da 3 kW il contatore lascia passare 3,3 kW senza limiti e fino a 4 kW per circa tre ore; oltre i 4 kW stacca entro due minuti. Qui il tempo è accorciato a pochi secondi.')],
 ('elettricista', 'terra'): [('Com’è fatto.', 'Un picchetto di acciaio ramato, lungo un metro e mezzo o più, piantato nel terreno dentro un pozzetto. Un morsetto lo unisce al conduttore di terra che arriva dal quadro.'),
                            ('A che cosa serve.', 'Tiene le carcasse di metallo degli apparecchi allo stesso potenziale del terreno. Se un filo in tensione tocca una carcassa, la corrente trova subito una strada verso terra e il differenziale stacca.'),
                            ('Da sapere.', 'Nel quadro tutti i fili giallo-verdi si riuniscono su una barra, il collettore di terra. L’impianto di terra va controllato ogni tanto: un morsetto ossidato lo rende inutile senza che nessuno se ne accorga.')],
 ('elettricista', 'differenziale'): [('Com’è fatto.', 'Fase e neutro passano insieme dentro un anello di ferro, il toroide. Fuori si vedono la leva che lo riarma e un tasto, segnato T, che serve a provarlo.'),
                                    ('Come funziona.', 'Se tutta la corrente che va torna indietro, nell’anello i due effetti si annullano. Se una parte scappa verso terra, la differenza fa scattare lo sgancio: bastano 30 milliampere, e ci mette pochi centesimi di secondo.'),
                                    ('Da sapere.', 'Protegge anche dove la terra manca, ma solo dopo che la corrente ha cominciato a passare da chi tocca: per questo terra e differenziale lavorano insieme. Il tasto T va premuto ogni tanto, per controllare che scatti.')],
 ('elettricista', 'zone'): [('Come sono fatte.', 'La zona 0 è l’interno della vasca o del piatto doccia. La zona 1 è lo spazio sopra, fino a 2,25 metri da terra. La zona 2 è una fascia di 60 centimetri tutto attorno.'),
                           ('Che cosa cambia.', 'Dentro queste zone non si mettono prese né interruttori normali, e quello che è ammesso deve essere protetto contro gli spruzzi. La presa per il phon va fuori dalla zona 2, sotto un differenziale da 30 mA.'),
                           ('Da sapere.', 'In bagno i tubi e le parti di metallo si collegano tra loro e alla terra: è il collegamento equipotenziale. Le regole precise stanno nella norma CEI 64-8, sezione 701: un bagno vero lo progetta e lo certifica un installatore abilitato.')],
 ('elettricista', 'dedicata'): [('Che cos’è.', 'Una linea che parte dal quadro con il suo magnetotermico e arriva a un apparecchio solo, senza passare da altre prese.'),
                               ('Perché serve.', 'Forno e piano a induzione assorbono migliaia di watt per molto tempo. Con una linea loro il cavo ha la sezione giusta, e un guasto o un sovraccarico spegne solo loro.'),
                               ('Da sapere.', 'Anche lavatrice, lavastoviglie e condizionatore stanno meglio su linee separate. E con un contratto da 3 kW conviene non accendere insieme due carichi grossi.')],
 ('elettricista', 'tester'): [('Com’è fatto.', 'Un multimetro col selettore sui volt in alternata e due puntali, uno rosso e uno nero: si appoggiano sui due punti tra cui vuoi conoscere la tensione.'),
                             ('Come si usa.', 'Si parte da dove la tensione c’è di sicuro e si va avanti un punto alla volta. Dove passa da 230 a 0 volt, lì in mezzo c’è l’interruzione.'),
                             ('Attenzione.', 'Qui si misura con l’impianto in tensione, come fa un elettricista con strumenti e guanti adatti. Prima di mettere le mani su un morsetto si stacca il magnetotermico e si controlla col tester che la tensione non ci sia più.')],
 ('elettricista', 'guasto'): [('Che cosa è successo.', 'Nella scatola di derivazione il filo di ritorno dell’interruttore si unisce a quello che sale alla lampada. Il morsetto si è allentato e il contatto non c’è più.'),
                             ('Come si ripara.', 'Si stacca il magnetotermico delle luci, si controlla col tester che la tensione sia sparita, si rimette il filo nel morsetto e si stringe. Poi si richiude la scatola e si riattacca.'),
                             ('Da sapere.', 'Un morsetto lento che ancora tocca è peggio di uno staccato: scalda, annerisce la plastica e può far partire un incendio. Per questo le giunzioni si fanno solo nelle scatole, con morsetti veri.')],
 ('elettricista', 'contatore'): [('Com’è fatto.', 'Una scatola sigillata dal distributore, con un display e un limitatore. Dentro passano fase e neutro appena arrivati dalla strada.'),
                                 ('Come funziona.', 'Misura tensione e corrente istante per istante e somma l’energia consumata, in chilowattora. Se chiedi più della potenza del contratto, il limitatore stacca.'),
                                 ('Da sapere.', 'È il confine: prima è della rete, dopo è il tuo impianto. Il sigillo non si tocca.')],
 ('elettricista', 'quadro'): [('Com’è fatto.', 'Una cassetta con una guida di metallo su cui si agganciano gli interruttori, uno accanto all’altro, dietro uno sportello.'),
                              ('Che cosa c’è dentro.', 'Il differenziale stacca se una parte della corrente sfugge verso terra, per esempio attraverso una persona. I magnetotermici, uno per linea, staccano per sovraccarico o cortocircuito.'),
                              ('Attenzione.', 'Prima di lavorare su una linea si abbassa la sua leva e si controlla col tester che la tensione non ci sia più.')],
 ('elettricista', 'cavi'): [('Come sono fatti.', 'Fili di rame con guaina colorata, infilati in un tubo corrugato murato nella parete. Le scatole di derivazione sono i punti dove i fili si uniscono.'),
                            ('I colori.', 'Marrone (o nero o grigio) la fase, blu il neutro, giallo-verde la terra. Il giallo-verde non si usa mai per altro.'),
                            ('Le sezioni.', 'Più corrente deve passare, più grosso è il rame: 1,5 mm² per le luci, 2,5 mm² per le prese. Un filo troppo sottile scalda.')],
 ('elettricista', 'lampada'): [('Com’è fatto.', 'Dal soffitto escono fase, neutro e terra. Il portalampada regge la lampadina e le porta i due contatti.'),
                               ('Come funziona.', 'La lampada sta tra la fase, che arriva passando dall’interruttore, e il neutro, che torna al quadro. Una lampadina a LED da 9 W assorbe circa 39 mA.'),
                               ('Attenzione.', 'La lampadina si cambia a interruttore spento, meglio ancora con la linea luci abbassata al quadro.')],
 ('elettricista', 'interruttore'): [('Com’è fatto.', 'Una scatola murata nella parete, un supporto, il meccanismo con il tasto e la placca di finitura. Dietro ha due morsetti a vite.'),
                                    ('Come funziona.', 'Interrompe la fase prima che arrivi alla lampada; il neutro invece va diretto. Così a luce spenta al portalampada non c’è tensione.'),
                                    ('Da sapere.', 'Per comandare la stessa luce da due punti servono due deviatori, che hanno tre morsetti invece di due.')],
 ('pcb', 'laminato'): [('Com’è fatto.', 'Strati di tessuto di vetro impregnati di resina e pressati a caldo, con sopra un foglio di rame spesso 35 millesimi di millimetro.'),
                       ('Perché questo materiale.', 'È rigido, isola bene, regge il calore del saldatore e non brucia facilmente: FR sta per «ritardante di fiamma».'),
                       ('Da sapere.', 'Le schede semplici hanno rame su una o due facce; quelle dei telefoni hanno anche dieci strati interni.')],
 ('pcb', 'piste'): [('Come si fanno.', 'Si protegge il rame che deve restare e si scioglie via tutto il resto con un bagno chimico: quello che rimane sono le piste.'),
                    ('Come funzionano.', 'Una pista è un filo piatto. Più è larga, più corrente porta senza scaldarsi: quelle di alimentazione sono più grosse di quelle dei segnali.'),
                    ('Le vie.', 'Fori con le pareti ramate, che portano il collegamento da una faccia all’altra della scheda.')],
 ('pcb', 'mask'): [('Com’è fatta.', 'Una vernice, di solito verde, stesa su tutta la scheda tranne che sulle piazzole da saldare.'),
                   ('A che cosa serve.', 'Isola le piste, le protegge dall’ossido e impedisce allo stagno di fare ponti tra piazzole vicine.'),
                   ('La serigrafia.', 'Le scritte bianche sopra la vernice: sigle dei componenti (R1, C1, U1), versi e polarità. Servono a chi monta e a chi ripara.')],
 ('pcb', 'morsetto'): [('Com’è fatto.', 'Un blocchetto di plastica con dentro due gabbiette di metallo e due viti. I piedini sotto sono saldati alla scheda.'),
                       ('Come funziona.', 'Infili il filo spelato nella gabbietta e stringi la vite: il contatto è fatto, e si può disfare quando vuoi.'),
                       ('Attenzione.', 'Qui entrano i 5 V: il + e il − sono segnati sulla serigrafia. Invertiti possono rovinare il chip.')],
 ('pcb', 'resled'): [('Come sono fatti.', 'Componenti a foro passante: i piedini attraversano la scheda e vengono saldati dall’altra parte.'),
                     ('Come funzionano.', 'Come sul banco: la resistenza da 330 Ω limita a circa 9 mA la corrente che accende il LED.'),
                     ('La saldatura.', 'Lo stagno fuso bagna piedino e piazzola e, raffreddandosi, li unisce sia elettricamente sia meccanicamente.')],
 ('pcb', 'regcap'): [('Il regolatore.', 'Un piccolo chip con tre piedini: ingresso, massa, uscita. Dentro ha un transistor che si apre più o meno per tenere fissa l’uscita.'),
                     ('Come funziona.', 'Riceve 5 V e ne restituisce 3,3 stabili, trasformando la differenza in calore. Il microcontrollore ha bisogno di una tensione precisa.'),
                     ('Il condensatore.', 'Sta accanto e fa da serbatoio: quando il chip chiede corrente all’improvviso gliela dà subito, e la tensione non traballa.')],
 ('pcb', 'via'): [('Com’è fatta.', 'Si fora la scheda da parte a parte e si deposita rame sulla parete del foro. Attorno al foro, sopra e sotto, restano due anelli di rame.'),
                  ('Come funziona.', 'La parete ramata unisce i due anelli: una pista che arriva di sopra prosegue di sotto. Così due piste si incrociano senza toccarsi, una per faccia.'),
                  ('Da sapere.', 'Il foro di una via è largo pochi decimi di millimetro. I fori per i piedini dei componenti sono fatti allo stesso modo, solo più larghi.')],
 ('pcb', 'sotto'): [('Com’è fatto.', 'È una faccia come quella di sopra: rame inciso in piste e piazzole, coperto dalla vernice. Qui la scheda è rovesciata: girala come vuoi.'),
                    ('A che cosa serve.', 'Su una faccia sola le piste finirebbero per sbarrarsi la strada. Con due, una pista scende in una via, passa sotto le altre e risale.'),
                    ('Da sapere.', 'Di sotto spuntano i piedini dei pezzi a foro passante, ognuno con la sua saldatura. Le schede più fitte hanno anche strati interni.')],
 ('pcb', 'tht'): [('Com’è fatto.', 'Ogni piedino entra in un foro con la parete ramata e sporge di sotto. Lo stagno riempie il foro e forma un piccolo cono attorno al piedino.'),
                  ('Quando si usa.', 'Per i pezzi che devono reggere uno sforzo o molta corrente: morsetti, connettori, condensatori grossi. E quando si salda a mano.'),
                  ('Da sapere.', 'THT sta per «through-hole technology», tecnologia a foro passante. Ogni foro attraversa tutta la scheda: lì il posto è occupato su tutte e due le facce.')],
 ('pcb', 'smt'): [('Com’è fatto.', 'Niente piedini lunghi: il pezzo ha due estremità metalliche che poggiano su due piazzole. Lo stagno le unisce con un piccolo raccordo ai lati.'),
                  ('Perché si usa.', 'I pezzi sono minuscoli, non servono fori e una macchina ne posa migliaia all’ora. Si possono montare su tutte e due le facce.'),
                  ('Da sapere.', 'SMD sta per «surface-mount device», componente a montaggio superficiale. La sigla 331 sul corpo vuol dire 33 seguito da uno zero: 330 Ω.')],
 ('pcb', 'piano'): [('Com’è fatto.', 'Invece di togliere il rame che non serve, lo si lascia e lo si collega tutto al negativo. Attorno ai fori degli altri segnali resta un anello vuoto, perché non si tocchino. Qui la scheda è rovesciata: il piano è il verde più chiaro.'),
                    ('Come funziona.', 'Una lastra larga oppone molta meno resistenza di una pista sottile: la corrente di ritorno trova sempre una strada corta. In più fa da schermo contro i disturbi.'),
                    ('Da sapere.', 'Massa, GND, 0 V: sono nomi dello stesso punto, il riferimento da cui si misurano tutte le tensioni della scheda.')],
 ('pcb', 'schema'): [('Com’è fatto.', 'Ogni pezzo è un simbolo con la sua sigla: R per le resistenze, C per i condensatori, D per diodi e LED, U per i chip, J per i connettori, Y per i quarzi.'),
                     ('Come si legge.', 'Le linee dicono solo che cosa è collegato a che cosa. Non dicono dove sta il pezzo né quanto è lunga la pista: quello lo decide il layout.'),
                     ('Da sapere.', 'Le sigle dello schema sono le stesse stampate sulla scheda. Per trovare R1 sul rame, cerchi R1 nella serigrafia.')],
 ('pcb', 'pannello'): [('Com’è fatto.', 'Le schede sono ritagliate quasi del tutto: restano unite alla cornice da ponticelli con una fila di forellini, che alla fine si spezzano come un francobollo.'),
                       ('A che cosa serve.', 'Le macchine lavorano una lastra per volta: più schede ci stanno, meno costa ognuna. La cornice dà alle macchine un bordo da afferrare.'),
                       ('I riferimenti.', 'I bollini di rame sulla cornice si chiamano fiducial: la macchina li fotografa per sapere con precisione dov’è il pannello.')],
 ('pcb', 'pasta'): [('Com’è fatta.', 'Microsfere di lega di stagno impastate con il flussante, che pulisce il metallo mentre scalda. È grigia e appiccicosa.'),
                    ('Come si usa.', 'Si spalma con una spatola sopra lo stencil, una lamina d’acciaio con un’apertura per ogni piazzola: la pasta resta solo lì. Sopra si posano i pezzi, che ci restano attaccati.'),
                    ('Nel forno.', 'La scheda attraversa un forno che sale per gradi fin verso i 240 gradi: la pasta fonde, bagna piazzole e terminali e, raffreddandosi, li salda. I pezzi a foro passante si saldano dopo, a onda o a mano.')],
 ('pcb', 'mcu'): [('Com’è fatto.', 'Un quadratino di plastica nera con dentro una scheggia di silicio: milioni di transistor che formano processore, memoria e porte. I piedini sono saldati in superficie.'),
                  ('Come funziona.', 'Esegue un programma, un’istruzione dopo l’altra, milioni di volte al secondo. Ogni piedino può essere un’uscita, accesa o spenta, oppure un ingresso che legge una tensione.'),
                  ('Da sapere.', 'Per far lampeggiare il LED il programma mette il piedino a 3,3 V, aspetta, lo riporta a 0 e ricomincia.')],
}
FH, FB, KEY, KEYY = B.FH, B.FB, B.KEY, B.KEYY
HI, MID, LOW = '#F4F2EC', '#C6C8CC', '#979BA3'
GRAPH = 'radial-gradient(120% 46% at 50% 0%,#2B2F36 0%,#17191D 62%,#0E0F12 100%)'
GEDGE = '#0E0F12'
ICON_GO = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none;color:#979BA3"><path d="m9 5 7 7-7 7"></path></svg>'
ICON_OK = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"></path></svg>'
JS = lambda x: json.dumps(x, ensure_ascii=False)


def once(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:90])
    return s.replace(old, new)


def block(kind, name, body, **meta):
    attrs = ''.join(f' data-{k}="{v}"' for k, v in meta.items())
    assert '</script' not in body
    return f'<script type="text/x-lov" data-kind="{kind}" data-name="{name}"{attrs}>{body.strip()}</script>\n'


# ---------------------------------------------------------------------------
# I LABORATORI
# ---------------------------------------------------------------------------
def lab_body():
    t = B.LAB_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:@@BG@@', 'width:390px;height:100%;overflow:hidden;background:@@BG@@')
    a = t.index('<div class="cam" ')
    b = t.index('@@SPOTS@@\n</div>') + len('@@SPOTS@@\n</div>')
    t = t[:a] + STAGE + '\n<div class="pins" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px;pointer-events:none">\n@@SPOTS@@\n</div>' + t[b:]
    t = once(t, 'Tocca i punti nella scena per conoscere i pezzi.', 'Trascina per girare la scena. Tocca un pezzo per esplorarlo.')
    t = once(t, '@@METERS@@\n<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">', '<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">@@METERS@@</sc-if>\n<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">')
    t = once(t, '<p style="@@TXT@@">{{ pText }}</p>', '<div class="scroll" style="flex:1;min-height:0;overflow-y:auto;margin-top:6px"><p style="@@TXT@@;margin-top:0">{{ pText }}</p>'
             '<sc-for list="{{ pInfo }}" as="q" hint-placeholder-count="3"><p style="margin:9px 0 0;font:400 16px/22px @@FB@@;color:#C6C8CC"><span style="font-weight:600;color:#F4F2EC">{{ q.k }}</span> {{ q.t }}</p></sc-for></div>')
    t = once(t, '<sc-if value="{{ hasSwitch }}" hint-placeholder-val="{{ false }}">\n<button type="button" role="switch" aria-checked="{{ swOn }}" onClick="{{ swTap }}" class="key" style="@@KEY@@;width:100%;height:56px;',
             '<sc-if value="{{ hasSwitch }}" hint-placeholder-val="{{ false }}">\n<div style="display:flex;gap:8px">\n<button type="button" role="switch" aria-checked="{{ swOn }}" onClick="{{ swTap }}" class="key" style="@@KEY@@;flex:1;min-width:0;height:56px;')
    t = once(t, '@@ROCKER@@\n</button>\n</sc-if>', '@@ROCKER@@\n</button>\n<sc-if value="{{ swPiece }}" hint-placeholder-val="{{ false }}"><button type="button" onClick="{{ swCard }}" aria-label="Apri la scheda di questo pezzo" class="key" '
             'style="@@KEY@@;height:56px;padding:0 14px;flex:none;font:600 16px/20px @@FB@@">Scheda</button></sc-if>\n</div>\n</sc-if>')
    chips = '<div style="margin-top:auto;padding-top:10px;display:flex;flex-wrap:wrap;gap:8px">'
    a = t.index(chips)
    b = t.index('</div>', t.index('</sc-for>', a)) + len('</div>')
    opener = ('<sc-if value="{{ pOpenable }}" hint-placeholder-val="{{ false }}"><button type="button" role="switch" aria-checked="{{ pOpen }}" onClick="{{ pToggle }}" class="key" '
              'style="@@KEY@@;width:100%;height:52px;margin-top:auto;padding:0 10px 0 14px;justify-content:space-between;text-align:left">'
              '<span style="font:600 17px/20px @@FB@@">{{ pOpenLabel }}</span>' + B.rocker('po') + '</button></sc-if>')
    t = t[:a] + '<sc-if value="{{ pChipsOn }}" hint-placeholder-val="{{ true }}">' + t[a:b] + '</sc-if>' + opener + t[b:]
    nomi = '<button type="button" aria-pressed="{{ namesOn }}" onClick="{{ toggleNames }}"'
    a = t.index(nomi)
    b = t.index('</button>', a) + len('</button>')
    hint = ('<sc-if value="{{ isPiece }}" hint-placeholder-val="{{ false }}"><span style="position:absolute;right:14px;bottom:@@NB@@px;height:44px;box-sizing:border-box;display:flex;align-items:center;padding:0 14px;'
            'border-radius:13px;background:rgba(17,19,23,.62);font:500 15px/20px @@FB@@;color:#C6C8CC;pointer-events:none">Trascina per girarlo</span></sc-if>')
    t = t[:a] + '<sc-if value="{{ isLesson }}" hint-placeholder-val="{{ true }}">' + t[a:b] + '</sc-if>' + hint + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64%', 'left:0;right:0;top:0;bottom:@@VB@@px;pointer-events:none;background:radial-gradient(80% 64%')
    t = once(t, 'position:absolute;right:14px;top:@@NTOP@@px;', 'position:absolute;right:14px;bottom:@@NB@@px;')
    assert t.count('@@NB@@') == 2
    t = once(t, 'href="Home.dc.html"', 'href="#/"')
    t = once(t, '<a href="@@AFTER@@" class="key"', '<a href="@@AFTER@@" onClick="{{ fin }}" class="key"')
    t = once(t, f'<button type="button" class="key" style="@@KEY@@;height:54px;padding:0 18px;font:600 18px/22px @@FH@@">Atlante</button>',
             f'<a href="#/atlante" class="key" style="@@KEY@@;height:54px;padding:0 18px;font:600 18px/22px @@FH@@">Atlante</a>')
    return t


STAGE = '<div class="stage3d" data-keep="1" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px"></div>'
SPOTS3D = once(once(once(B.SPOTS, 'white-space:nowrap;padding:3px 9px;', 'white-space:nowrap;pointer-events:none;padding:3px 9px;'), 'left:{{sp.left}};top:{{sp.top}};', 'left:0;top:0;pointer-events:auto;'),
               '<button type="button" aria-label="{{ sp.aria }}"', '<button type="button" data-at="{{ sp.at }}" aria-label="{{ sp.aria }}"')
NO3D = ("function no3d(host) { const s = host.querySelector('.stage3d'); if (s && !s.firstChild) { const p = document.createElement('p'); "
        "p.textContent = 'Su questo dispositivo la scena 3D non parte.'; p.style.cssText = 'position:absolute;left:24px;right:24px;top:38%;margin:0;text-align:center;font:500 17px/24px Barlow,Arial,sans-serif;color:#C6C8CC'; s.appendChild(p); } }\n")


def lab_js():
    t = B.LAB_JS
    t = once(t, "return { aria: p.act ? p.aria : 'Apri la scheda: ' + p.name, left: p.x + 'px', top: p.y + 'px',", "return { id: p.id, at: p.tag || p.id, aria: p.act ? p.aria : 'Apri la scheda: ' + p.name,")
    t = once(t, "v.toggleNames = () => this.setState({ names: !st.names });\nreturn v;\n}\n}", """v.toggleNames = () => this.setState({ names: !st.names });
if (st.f) v.spots = [];
const ap = v.hasSwitch ? PIECES.find((p) => p.act && acts[p.act] === v.swTap && st.s >= p.from) : null;      // il pezzo che questo comando muove
v.swPiece = !!ap; v.swCard = () => { if (ap) this.setState({ f: ap.id, k: st.k + 1, op: false }); };
v.pInfo = fp ? (fp.more || []).map((m) => ({ k: m[0], t: m[1] })) : [];
this.__v = v; this.__acts = acts;
return v;
}
afterDraw(host) {
if (this.props && this.props.anteprima) return;
const st = this.state;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), SCENE, host.querySelector('.pins'), { top: 84, bottom: 30, onPick: (tag) => this.pick(tag) })) { no3d(host); return; }
LOV3D.set(this.__v);
const fp = st.f ? PIECES.find((p) => p.id === st.f) : null;
LOV3D.focus(fp ? (fp.tag || fp.id) : null);
LOV3D.fit(this.__v.fit || null);
LOV3D.sync();
if (this.__v.anim && !this.__timer) this.__timer = setTimeout(() => { this.__timer = 0; this.setState({ tk: performance.now() }); }, 40);      // qualcosa cambia nel tempo (un condensatore che si scarica, un magnete che cade): si ridisegna tra un attimo
}
pick(tag) {
const st = this.state, s = st.s;
const p = PIECES.find((q) => (q.tag || q.id) === tag && s >= q.from && (!q.until || s <= q.until));
if (!p) return;
if (p.act) { const f = this.__acts && this.__acts[p.act]; if (f) f(); } else if (st.f !== p.id) this.setState({ f: p.id, k: st.k + 1, op: false });
}
}""")
    t = once(t, "this.state = Object.assign({ s: @@INIT@@, r: 1, bk: false, names: false, f: null, k: 0 }, @@RESET@@);",
             """const q = props || {}, far = LOV.far(ID), LAST = @@LAST@@;
let s0 = q.anteprima ? Math.max(0, Math.min(LAST, q.lezione | 0)) : q.lezione != null ? Math.max(0, Math.min(LAST, far, q.lezione | 0)) : Math.min(LAST, LOV.at(ID)), f0 = null;
const pz = q.pezzo ? PIECES.find((p) => p.id === q.pezzo && p.from <= far) : null;
if (pz) { s0 = Math.max(pz.from, Math.min(s0, pz.until || pz.max || LAST)); f0 = pz.id; }      // max: l'ultima lezione in cui quel pezzo sta al suo posto
if (DETOUR[s0]) s0 -= 1;      // una lezione che sta altrove: qui si resta su quella prima (di norma ci pensa già la navigazione a mandare là)
if (!q.anteprima) LOV.reach(ID, s0);
this.state = Object.assign({ s: s0, r: 1, bk: false, names: false, f: f0, k: 0, op: false }, @@RESET@@);""")
    t = once(t, "tap: p.act ? acts[p.act] : () => this.setState({ f: on ? null : p.id, k: st.k + 1 }) };", "tap: p.act ? acts[p.act] : () => this.setState({ f: on ? null : p.id, k: st.k + 1, op: false }) };")
    t = once(t, "v.close = () => this.setState({ f: null, k: st.k + 1 }); }", """v.close = () => this.setState({ f: null, k: st.k + 1, op: false });
v.pOpenable = !!fp.apri; v.pChipsOn = !fp.apri; v.pOpen = String(!!st.op); v.pOpenLabel = fp.apri ? fp.apri + (/a$/.test(fp.apri) ? (st.op ? ': tolta' : ': al suo posto') : (st.op ? ': aperto' : ': chiuso')) : '';
v.pToggle = () => this.setState({ op: !st.op });
if (fp.apri && st.op) v.pText = fp.aperto;
v.poA = 'O'; v.poB = 'I'; v.pooBg = st.op ? '#1B1D22' : '#3B4048'; v.pooFg = st.op ? '#6F747C' : '#F4F2EC'; v.poiBg = st.op ? '#FFC918' : '#1B1D22'; v.poiFg = st.op ? '#1A1300' : '#6F747C'; }
v.xo = fp && st.op ? 1 : 0; v.xc = v.xo ? 0 : 1;""")
    t = once(t, 'const P = @@PIECES@@;', 'const P = PIECES;')
    t = once(t, "const jump = (n) => this.setState(Object.assign({ s: n, f: null, k: st.k + 1 }, @@RESET@@));",
             "const jump = (n) => { if (DETOUR[n]) { LOV.go(DETOUR[n]); return; } LOV.reach(ID, n); this.setState(Object.assign({ s: n, f: null, k: st.k + 1 }, @@RESET@@)); };")
    t = once(t, "v.nextLink = @@HASAFTER@@ && s === LAST; v.nextBtn = !v.nextLink;", "v.nextLink = s === LAST; v.nextBtn = !v.nextLink; v.fin = () => LOV.finish(ID, LAST);")
    return t


def labs():
    blocks, logic, data = '', '', []
    for key, lid, tab, name in LABS:
        c = B.LABS[key]
        w = B.WORLD[c['world']]
        sc, defs, body = scene(c['scene'], 390, B.STH, box=B.BOX, prefix=c['prefix'])
        pieces = []
        every = c['pieces'] + EXTRA.get(lid, [])
        for p in every:
            X, Y = sc.P(*S.SPOTS[c['spots']][p.get('at', p['id'])], track=False)
            q = dict(id=p['id'], x=round(X, 1), y=round(Y, 1), side=p['side'], name=p['name'])
            q['from'] = p['frm']
            for k in ('until', 'quiet', 'max', 'act', 'aria', 'full', 'desc', 'chips'):
                if k in p:
                    q[k] = p[k]
            if 'at' in p:
                q['tag'] = p['at']
            for k in ('apri', 'aperto'):
                if k in p:
                    q[k] = p[k]
            if p.get('act'):                               # anche i pezzi che si comandano hanno la loro scheda
                q['full'] = p['name']; q['desc'] = ACT_DESC[(lid, p['id'])]; q['chips'] = []
            if (lid, p['id']) == ('elettricista', 'interruttore'):
                q['apri'] = 'Placca'
                q['aperto'] = 'Tolta la placca resta il supporto col tasto. Dietro, nella scatola murata, ci sono i due morsetti a vite: su L arriva la fase, da 1 riparte il filo per la lampada. Giralo per guardarlo da dietro.'
            q['more'] = MORE[(lid, p['id'])]
            pieces.append(q)
        html = B.fill(lab_body(), BG=w['bg'], EDGE=w['edge'], EDGE0=B.rgba0(w['edge']), INK=w['ink'], NAME=c['name'], STH=B.STH, SH=B.SH, NB=B.SH + 12, VB=B.SH - 24,
                      SPOTS=SPOTS3D, METERS=B.METERS, ROCKER=B.rocker('sw'), LED=B.LED.replace('@@O@@', 'o'),
                      KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, H2=B.H2, TXT=B.TXT, CTAF=B.CTA_FONT, BACK=B.ICON_BACK, PIN=B.ICON_PIN, FH=FH, FB=FB,
                      AFTER=AFTER[lid][0], AFTERLABEL=AFTER[lid][1])
        blocks += block('screen', 'lab-' + lid, html, title=name, edge=w['edge'])
        js = B.fill(lab_js(), LESSONS=JS(c['lessons']), TOTAL=c['total'], LAST=len(c['lessons']) - 1, RESET=JS(B.reset_of(c)), INK=w['ink'], LOGIC=c['logic'], LCDJS=B.LCD_JS, CY=280)
        logic += f"(function () {{\nconst ID = '{lid}', SCENE = '{SCENES[lid]}', DETOUR = {JS({str(k): v for k, v in DETOUR.get(lid, {}).items()})};\nconst PIECES = {JS(pieces)};\n{js}\nLOV.logic['lab-{lid}'] = Component;\n}})();\n"
        full = B.LISTS[name]
        assert [t for t, _ in full[:len(c['lessons']) - 1]] == [l['t'] for l in c['lessons'][1:]], name
        atl = [dict(id=p['id'], name=p.get('full', p['name']), desc=p.get('desc') or ACT_DESC[(lid, p['id'])], frm=p['frm'], act=bool(p.get('act'))) for p in every]
        data.append(dict(id=lid, scene=SCENES[lid], tab=tab, name=name, env=ENV[lid], total=c['total'], titles=[t for t, _ in full], pieces=atl, **w))
    return blocks, logic, data


# ---------------------------------------------------------------------------
# LA LEZIONE DEL DEVIATORE
# ---------------------------------------------------------------------------
def pin3d(at, aria, tap):
    return once(once(B.pin(0, 0, aria, tap, 'ring'), '<button type="button" aria-label=', f'<button type="button" data-at="{at}" aria-label='), 'left:0px;top:0px;', 'left:0;top:0;pointer-events:auto;')


def deviatore():
    sth, sh = 440, 434
    w = B.WORLD['blue']
    bars = ''.join(f'<span style="flex:1;height:4px;border-radius:2px;background:{w["ink"] if i < 5 else "#FFFFFF" if i == 5 else "rgba(255,255,255,.2)"}"></span>' for i in range(10))
    t = B.LEZ_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:@@BG@@', 'width:390px;height:100%;overflow:hidden;background:@@BG@@')
    a = t.index('<div style="position:absolute;left:0;top:0;width:390px;height:@@STH@@px">\n@@SVG@@')
    b = t.index('@@PINB@@\n</div>') + len('@@PINB@@\n</div>')
    t = t[:a] + STAGE + '\n<div class="pins" style="position:absolute;left:0;top:0;right:0;bottom:@@VB@@px;pointer-events:none">\n@@PINA@@\n@@PINB@@\n</div>' + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:@@STH@@px;pointer-events:none;background:radial-gradient(80% 64%', 'left:0;right:0;top:0;bottom:@@VB@@px;pointer-events:none;background:radial-gradient(80% 64%')
    t = once(t, 'href="Lab-Elettricista.dc.html"', 'href="#/elettricista"')
    t = once(t, '@@PINA@@\n@@PINB@@', '<sc-if value="{{ lesson }}" hint-placeholder-val="{{ true }}">@@PINA@@\n@@PINB@@</sc-if>')
    a = t.index('<section class="glass"'); a = t.index('>', a) + 1; b = t.index('</section>')
    card = ('<div aria-live="polite" style="flex:1;min-height:0;display:flex;flex-direction:column"><h2 style="@@H2@@">Deviatore</h2>'
            '<div class="scroll" style="flex:1;min-height:0;overflow-y:auto;margin-top:6px"><p style="@@TXT@@;margin-top:0">Sembra un interruttore, ma dietro ha tre morsetti invece di due: il comune (L) e due uscite (1 e 2).</p>'
            '<sc-for list="{{ info }}" as="q" hint-placeholder-count="3"><p style="margin:9px 0 0;font:400 16px/22px @@FB@@;color:#C6C8CC"><span style="font-weight:600;color:#F4F2EC">{{ q.k }}</span> {{ q.t }}</p></sc-for></div></div>'
            '<div style="flex:none;display:flex;gap:10px;margin-top:12px"><button type="button" onClick="{{ closeCard }}" class="key" style="@@KEYY@@;flex:1;height:54px;@@CTAF@@">Torna alla lezione</button></div>')
    t = (t[:a] + '<sc-if value="{{ lesson }}" hint-placeholder-val="{{ true }}">' + t[a:b] + '</sc-if><sc-if value="{{ card }}" hint-placeholder-val="{{ false }}">' + card + '</sc-if>'
         + '</section>\n<sc-if value="{{ lesson }}" hint-placeholder-val="{{ true }}"><button type="button" onClick="{{ openCard }}" aria-label="Apri la scheda del deviatore" class="key" '
         'style="@@KEY@@;position:absolute;right:14px;bottom:@@NB@@px;height:44px;padding:0 14px;font:600 16px/20px @@FB@@">Scheda</button></sc-if>'
         '<sc-if value="{{ card }}" hint-placeholder-val="{{ false }}"><span style="position:absolute;right:14px;bottom:@@NB@@px;height:44px;box-sizing:border-box;display:flex;align-items:center;padding:0 14px;'
         'border-radius:13px;background:rgba(17,19,23,.62);font:500 15px/20px @@FB@@;color:#C6C8CC;pointer-events:none">Trascina per girarlo</span></sc-if>' + t[b + len('</section>'):])
    t = once(t, '<button type="button" aria-label="Passo precedente" class="key" style="@@KEY@@;width:54px;height:54px;flex:none">@@BACK@@</button>',
             '<a href="#/elettricista?lezione=5" aria-label="Lezione precedente" class="key" style="@@KEY@@;width:54px;height:54px;flex:none">@@BACK@@</a>')
    t = once(t, '<button type="button" disabled="{{ notDone }}" class="key"', '<button type="button" disabled="{{ notDone }}" onClick="{{ avanti }}" class="key"')
    html = B.fill(t, BG=w['bg'], EDGE=w['edge'], INK=w['ink'], STH=sth, SH=sh, VB=sh - 24, NB=sh + 12, BARS=bars,
                  PINA=pin3d('A', 'Deviatore A sulla parete: premi per scambiarlo', 'toggleA'),
                  PINB=pin3d('B', 'Deviatore B sulla parete: premi per scambiarlo', 'toggleB'),
                  METERS=B.METERS, ROCKA=B.rocker('a'), ROCKB=B.rocker('b'), C11=B.cell('c11'), C12=B.cell('c12'), C21=B.cell('c21'), C22=B.cell('c22'),
                  KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, H2=B.H2, TXT=B.TXT, CTAF=B.CTA_FONT, BACK=B.ICON_BACK, X=B.ICON_X, FH=FH, FB=FB)
    js = B.fill(B.LEZ_JS, LCDJS=B.LCD_JS, INK=w['ink'])
    js = once(js, "this.state = { a: 1, b: 1, seen: { '11': true } };", "this.state = { a: 1, b: 1, seen: LOV.far('elettricista') > 6 ? { '11': true, '12': true, '21': true, '22': true } : { '11': true }, f: null };      // chi l'ha già finita e ci ripassa non deve rifare le quattro prove\nLOV.reach('elettricista', 6);")
    js = once(js, "return v;\n}\n}", """v.avanti = () => { LOV.finish('elettricista', 6); LOV.go('#/elettricista?lezione=7'); };
const card = !!this.state.f;                                // la scheda del deviatore: il pezzo da solo, con la placca tolta
v.card = card; v.lesson = !card; v.xo = card ? 1 : 0; v.xc = card ? 0 : 1;
v.openCard = () => this.setState({ f: 'B' }); v.closeCard = () => this.setState({ f: null });
v.info = [['Com’è fatto.', 'Nella scatola murata c’è lo stesso meccanismo dell’interruttore, con una lamella che dal comune tocca l’uscita 1 oppure la 2. Qui la placca è tolta: giralo per vedere i tre morsetti.'],
  ['Come funziona.', 'Non accende e non spegne: sceglie una delle due navette, i fili che lo uniscono all’altro deviatore. La luce si accende solo quando tutti e due scelgono la stessa navetta.'],
  ['Da sapere.', 'Sul primo deviatore arriva la fase, dal secondo parte il filo per la lampada. Per comandare la luce da tre punti si aggiunge in mezzo un invertitore.']].map((m) => ({ k: m[0], t: m[1] }));
this.__v = v;
return v;
}
afterDraw(host) {
const v = this.__v;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), 'dev', host.querySelector('.pins'), { top: 84, bottom: 30, onPick: (tag) => { if (tag === 'A') v.toggleA(); else if (tag === 'B') v.toggleB(); } })) { no3d(host); return; }
LOV3D.set(v); LOV3D.focus(this.state.f || null); LOV3D.sync();
}
}""")
    return (block('screen', 'deviatore', html, title='Il deviatore', edge=w['edge']),
            f"(function () {{\n{js}\nLOV.logic['deviatore'] = Component;\n}})();\n")


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
ICON_BENCH = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="M3 8h18v4H3zM6 12v8M18 12v8"></path></svg>'


def nav(cur):
    items = [('#/', B.ICON_LABS, 'Laboratori'), ('#/banco', ICON_BENCH, 'Banco'), ('#/atlante', B.ICON_BOOK, 'Atlante'), ('#/percorso', B.ICON_BARS, 'Percorso')]
    out = ''
    for i, (href, icon, label) in enumerate(items):
        on = i == cur
        out += (f'<a href="{href}"{" aria-current=\"page\"" if on else ""} style="height:48px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;'
                f'font:600 13px/16px {FB};color:{HI if on else LOW};text-decoration:none">{icon}{label}</a>')
    return out


def home():
    t = B.HOME_BODY
    t = once(t, 'width:390px;height:844px;overflow:hidden;background:{{ bg }}', 'width:390px;height:100%;overflow:hidden;background:{{ bg }}')
    a = t.index('<div style="position:absolute;left:0;top:0;width:390px;height:570px">')
    b = t.index('<div aria-hidden="true" style="position:absolute;left:0;top:0;width:390px;height:570px;pointer-events:none;background:{{ vig }}"></div>')
    stage = '<div class="stage3d" data-keep="1" style="position:absolute;left:0;top:0;right:0;bottom:268px"></div>\n'
    t = t[:a] + stage + t[b:]
    t = once(t, 'left:0;top:0;width:390px;height:570px;pointer-events:none;background:{{ vig }}', 'left:0;right:0;top:0;bottom:268px;pointer-events:none;background:{{ vig }}')
    t = once(t, '>5 lezioni su 32</span>', '>{{ total }}</span>')
    t = once(t, '<div style="margin-top:auto">', '<div class="go" style="margin-top:auto">')      # su schermo largo il tasto sta sotto il testo, non in fondo
    a = t.index('<sc-if value="{{ is0 }}" hint-placeholder-val="{{ true }}"><a href="Lab-Circuiti.dc.html"')
    b = t.index('</div>\n<nav aria-label="Sezioni"')
    t = t[:a] + '<a href="{{ href }}" class="key" style="@@KEYY@@;height:54px;@@CTAF@@">{{ cta }}</a>\n' + t[b:]
    t = once(t, 'border-top:1px solid rgba(255,255,255,.1);display:grid;grid-template-columns:repeat(3, minmax(0, 1fr))">', 'border-top:1px solid rgba(255,255,255,.1);display:grid;grid-template-columns:repeat(4, minmax(0, 1fr))">')
    a = t.index('<a href="Home.dc.html" aria-current="page"')
    b = t.index('</nav>')
    t = t[:a] + nav(0) + '\n' + t[b:]
    html = B.fill(t, LED=B.LED.replace('@@O@@', 'o'), KEY=KEY, KEYY=KEYY, SHEET=B.SHEET, CTAF=B.CTA_FONT, FH=FH, FB=FB,
                  WORDMARK=brand.wordmark('h1', 'margin:0;font-size:30px;line-height:32px'))
    assert 'dc.html' not in html and '@@' not in html
    js = """(function () {
class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { i: LOV.tab() };
}
renderVals() {
const i = this.state.i, LABS = LOV.data, lab = LABS[i];
const far = LOV.far(lab.id), done = LOV.done(lab.id), at = LOV.at(lab.id), avail = LOV.avail(lab.id), started = far > 0;
const all = LABS.reduce((n, l) => n + LOV.done(l.id), 0), sum = LABS.reduce((n, l) => n + l.total, 0);
const resume = Math.max(1, Math.min(at || done + 1, avail)), review = done >= avail;
LOV.tint(lab.edge);
return this.__v = {
bg: lab.bg, vig: 'radial-gradient(80% 62% at 50% 52%,rgba(0,0,0,0) 56%,' + lab.edge + ' 100%)', ink: lab.ink,
name: lab.name, env: lab.env,
total: all === 1 ? '1 lezione su ' + sum : all + ' lezioni su ' + sum,
where: !started ? 'Ancora vuoto' : done + ' di ' + lab.total + (done === 1 ? ' fatta' : ' fatte'),
next: review ? (avail >= lab.total ? 'Le hai fatte tutte: puoi ripassarle quando vuoi.' : 'Le lezioni pronte sono finite: le prossime sono in arrivo.') : (started ? 'Prossima: ' : 'Prima lezione: ') + lab.titles[done],
bars: Array.from({ length: lab.total }, (_, n) => ({ bg: n < done ? lab.ink : n === done ? '#FFFFFF' : 'rgba(255,255,255,.2)' })),
cta: !started ? 'Inizia la lezione 1' : review ? 'Ripassa le lezioni' : 'Continua dalla lezione ' + resume,
href: !started ? '#/' + lab.id : review ? '#/' + lab.id + '?lezione=1' : lab.id === 'elettricista' && resume === 6 ? '#/elettricista/deviatore' : '#/' + lab.id + '?lezione=' + resume,
scene3d: { name: lab.scene, vals: LOV.sceneVals('lab-' + lab.id, !started ? 0 : review ? 5 : Math.min(5, resume)) },
is0: i === 0, is1: i === 1, is2: i === 2,
tabs: LABS.map((l, n) => ({ label: l.tab, pressed: String(n === i), pick: () => { LOV.tab(n); this.setState({ i: n }); },
bg: n === i ? 'linear-gradient(180deg,#1B1D22,#24272D)' : 'linear-gradient(180deg,#30343B,#23262C)',
sh: n === i ? 'inset 0 2px 3px rgba(0,0,0,.65)' : 'inset 0 1px 0 rgba(255,255,255,.1),0 2px 0 rgba(0,0,0,.55)',
led: n === i ? '#FFC918' : '#4A4F57', glow: n === i ? '0 0 6px #FFC918' : 'none' }))
};
}
afterDraw(host) {
const s = this.__v.scene3d;
if (!window.LOV3D || !LOV3D.mount(host.querySelector('.stage3d'), s.name, null, { top: 132, bottom: 30, spin: true })) { no3d(host); return; }
LOV3D.set(s.vals); LOV3D.focus(null); LOV3D.sync();
}
}
LOV.logic['home'] = Component;
})();
"""
    return block('screen', 'home', html, title='', edge=B.WORLD['mat']['edge']), js


# ---------------------------------------------------------------------------
# IL BANCO LIBERO
# ---------------------------------------------------------------------------
# (sigla, nome, simbolo, che cos'è in una riga). L'ordine è quello del pannello su schermo largo: una famiglia per riga di quattro.
TOOLS = [('W', 'Filo', '<path d="M3 13h20"></path>', 'Un filo unisce due punti.'),
         # sorgenti
         ('BAT', 'Pila', '<path d="M3 13h7M16 13h7M10 6v14M16 9.5v7"></path>', 'La pila spinge la corrente dal + al −.'),
         ('SOL', 'Cella solare', '<path d="M3 16h7M16 16h7M10 10v12M16 13v6M5.5 2.5l4 4M9.5 6.5V3.3M9.5 6.5H6.3M12.5 2.5l4 4M16.5 6.5V3.3M16.5 6.5h-3.2"></path>', 'Trasforma la luce in corrente: più luce, più corrente.'),
         ('AC', 'Alternata', '<circle cx="13" cy="13" r="7"></circle><path d="M3 13h3M20 13h3M9 13c1.3-4 2.7-4 4 0s2.7 4 4 0"></path>', 'Una sorgente che scambia + e − una volta al secondo.'),
         ('GEN', 'Bobina col magnete', '<path d="M2.5 18H6a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0h3.4"></path><circle cx="13" cy="6" r="3" fill="currentColor" stroke="none"></circle><path d="M13 11.5v1.6"></path>', 'Un magnete che cade in un tubo avvolto di rame: da sola non basta, chiudi un anello con un LED.'),
         # luce, suono, movimento
         ('LAMP', 'Lampadina', '<circle cx="13" cy="13" r="6.5"></circle><path d="M3 13h3.5M19.5 13H23M8.4 8.4l9.2 9.2M17.6 8.4l-9.2 9.2"></path>', 'Fa luce quando la corrente la attraversa.'),
         ('LED', 'LED', '<path d="M3 13h6M17 13h6M9 8v10l8-5zM17 8v10M15 5.5l3-3M19 7.5l3-3"></path>', 'Fa luce con poca corrente, in un verso solo, e vuole una resistenza accanto.'),
         ('BUZ', 'Cicalino', '<path d="M6 15a7 7 0 0 1 14 0zM9.5 15v6M16.5 15v6"></path>', 'Suona quando riceve corrente nel verso giusto.'),
         ('MOT', 'Motorino', '<circle cx="13" cy="13" r="7"></circle><path d="M3 13h3M20 13h3M9.8 16v-6l3.2 4 3.2-4v6"></path>', 'Gira quando riceve corrente.'),
         # comandi
         ('SW', 'Interruttore', '<path d="M3 13h5M18 13h5M8 13l9-5.5"></path><circle cx="8" cy="13" r="1.3"></circle><circle cx="18" cy="13" r="1.3"></circle>', 'Apre e chiude il percorso.'),
         ('PB', 'Pulsante', '<path d="M3 16h5M18 16h5M7 11.5h12M13 11.5V5.5M10 5.5h6"></path><circle cx="8" cy="16" r="1.3"></circle><circle cx="18" cy="16" r="1.3"></circle>', 'Chiude il percorso solo finché resta premuto.'),
         ('DV', 'Deviatore', '<path d="M3 13h5M18 7.5h5M18 18.5h5M8 13l9.5-5"></path><circle cx="8" cy="13" r="1.3"></circle><circle cx="18" cy="7.5" r="1.3"></circle><circle cx="18" cy="18.5" r="1.3"></circle>', 'Sceglie tra due strade. Ha tre piedini: occupa tre punti in fila.'),
         ('RL', 'Relè', '<rect x="3" y="7.5" width="8.5" height="11" rx="1"></rect><path d="M3 18.5l8.5-11M15 18.5h2.5M21 18.5h2.5M17.5 18.5l4.5-4.5"></path><path d="M11.5 11h7.5" stroke-dasharray="1.6 2.6"></path>', 'Un interruttore mosso da una calamita. Ha quattro piedini: occupa quattro punti in fila.'),
         # resistenze e sensori
         ('R', 'Resistenza', '<path d="M3 13h4M19 13h4"></path><rect x="7" y="9.5" width="12" height="7" rx="1"></rect>', 'Frena la corrente.'),
         ('POT', 'Potenziometro', '<path d="M3 15h4M19 15h4M8 21 18 6M18 6h-4M18 6v4"></path><rect x="7" y="11.5" width="12" height="7" rx="1"></rect>', 'Una resistenza che regoli tu.'),
         ('LDR', 'Fotoresistenza', '<path d="M3 16h4M19 16h4M6 3l4 4M10 7V4M10 7H7M13 3l4 4M17 7V4M17 7h-3"></path><rect x="7" y="12.5" width="12" height="7" rx="1"></rect>', 'Frena poco alla luce e molto al buio.'),
         ('NTC', 'Termistore', '<path d="M3 13h4M19 13h4M5 21h3.5L18.5 5"></path><rect x="7" y="9.5" width="12" height="7" rx="1"></rect>', 'Frena molto da freddo e poco da caldo.'),
         # serbatoi, valvole, protezioni
         ('C', 'Condensatore', '<path d="M3 13h8M15 13h8M11 6v14M15 6v14"></path>', 'Un piccolo serbatoio di carica.'),
         ('D', 'Diodo', '<path d="M3 13h6M17 13h6M9 8v10l8-5zM17 8v10"></path>', 'Lascia passare la corrente in un verso solo.'),
         ('Q', 'Transistor', '<circle cx="14" cy="13" r="8"></circle><path d="M3 13h7M10 8.5v9M10 11l7-4.5V3M10 15l7 4.5V23"></path>', 'Un interruttore comandato da una piccola corrente. Tre piedini in fila: C, B, E.'),
         ('FUSE', 'Fusibile', '<path d="M3 13h20"></path><rect x="7" y="9.5" width="12" height="7" rx="3.5"></rect>', 'Si brucia apposta se la corrente è troppa.'),
         # calore, magneti, strumenti
         ('HEAT', 'Filo caldo', '<path d="M3 18h3l1.5-3.5 3 7 3-7 3 7 1.5-3.5h5M8.5 10c-1.3-1.4 1.3-2.9 0-4.3M13 10c-1.3-1.4 1.3-2.9 0-4.3M17.5 10c-1.3-1.4 1.3-2.9 0-4.3"></path>', 'Un filo che si scalda quando la corrente lo attraversa.'),
         ('EM', 'Elettrocalamita', '<path d="M2.5 19H6a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0a2.35 2.35 0 0 1 4.7 0h3.4M6 12h14M6 8.5h14"></path>', 'Diventa una calamita finché la corrente la attraversa.'),
         ('V', 'Voltmetro', '<circle cx="13" cy="13" r="7"></circle><path d="M3 13h3M20 13h3M10.2 10.2l2.8 6 2.8-6"></path>', 'Misura la tensione tra due punti: va messo a cavallo di un pezzo.'),
         ('A', 'Amperometro', '<circle cx="13" cy="13" r="7"></circle><path d="M3 13h3M20 13h3M10.2 16.3l2.8-6.4 2.8 6.4M11.3 14.2h3.4"></path>', 'Misura la corrente che passa: va messo in fila, sul percorso.'),
         ('X', 'Gomma', '<path d="m7 21 12-12-5-5L4 14l4 7zM11 21h10"></path>', '')]
# i nomi troppo lunghi per un tasto del pannello
SHORT = {'GEN': 'Bobina', 'POT': 'Potenziom.', 'LDR': 'Fotoresist.', 'C': 'Condensat.', 'EM': 'Elettrocal.', 'A': 'Amperom.'}
WIDE = {'GEN': 'Bobina'}                                 # sullo schermo largo i tasti sono più larghi e il nome ci sta quasi sempre intero
# su telefono e tablet in piedi il pannello scorre di lato, su due file o, dove lo schermo è alto abbastanza, su tre (data-rows, lo decide
# layout() in runtime.js). Sul tablet con tre file i tasti si stringono quel tanto che basta perché le otto colonne ci stiano tutte. Nella prima fila chi dà o usa l'energia, sotto chi la comanda; nella terza strumenti e componenti.
# Le prime quattro colonne, quelle che si vedono senza scorrere, sono i pezzi con cui si comincia.
ROWS = (['BAT', 'LAMP', 'LED', 'MOT', 'BUZ', 'HEAT', 'EM', 'SOL', 'AC', 'GEN', 'V', 'A'],
        ['SW', 'R', 'PB', 'POT', 'C', 'DV', 'RL', 'D', 'Q', 'FUSE', 'LDR', 'NTC'])
ROWS3 = (['BAT', 'LAMP', 'LED', 'MOT', 'BUZ', 'HEAT', 'EM', 'SOL'],
         ['SW', 'R', 'PB', 'POT', 'DV', 'RL', 'LDR', 'NTC'],
         ['V', 'A', 'C', 'D', 'Q', 'FUSE', 'AC', 'GEN'])

# le schede dei pezzi del banco: che cos'è, com'è fatto, come funziona, una cosa da ricordare
INFO = {
 'W': [('Che cos’è.', 'Una strada per la corrente: unisce due punti quasi senza frenarla.'),
       ('Com’è fatto.', 'Dentro c’è rame, che conduce benissimo; fuori una guaina di plastica isolante, che impedisce alla corrente di uscire dove non deve.'),
       ('Come funziona.', 'Nel rame gli elettroni sono liberi di muoversi: appena c’è una spinta ai capi scorrono tutti insieme, come l’acqua in un tubo già pieno.'),
       ('Attenzione.', 'Un filo da solo tra il + e il − di una pila è un cortocircuito: niente frena la corrente e la pila si scalda.')],
 'BAT': [('Che cos’è.', 'La sorgente: tiene una differenza di tensione tra i suoi due poli e spinge la corrente dal + al − attraverso il circuito.'),
         ('Com’è fatta.', 'Due metalli diversi separati da una pasta chimica. La 9 V contiene sei pilette da 1,5 V in fila; la stilo è una sola.'),
         ('Come funziona.', 'Una reazione chimica sposta le cariche da un polo all’altro. A circuito aperto resta ferma; quando lo chiudi procede, e la pila piano piano si consuma.'),
         ('Da sapere.', 'In fila (in serie) le tensioni si sommano; affiancate (in parallelo) la tensione resta uguale ma durano di più.')],
 'AC': [('Che cos’è.', 'Una sorgente che inverte i poli di continuo: la corrente va avanti e indietro. Qui lo fa una volta al secondo per poterla vedere; nelle prese di casa cinquanta volte.'),
        ('Com’è fatta.', 'Nella realtà è un alternatore o un trasformatore: una bobina e un magnete che ruotano l’uno rispetto all’altra.'),
        ('Come funziona.', 'La tensione sale, scende, si inverte e risale, come un’onda. Una lampadina brilla in tutti e due i versi; un LED solo in uno.'),
        ('Prova.', 'Metti due LED affiancati, uno al contrario dell’altro: si accendono a turno.')],
 'GEN': [('Che cos’è.', 'Un piccolo generatore: un magnete che cade dentro un tubo avvolto da filo di rame.'),
         ('Com’è fatta.', 'Filo di rame smaltato avvolto in centinaia di spire attorno al tubo. Il magnete è una sfera al neodimio, fortissima per la sua misura.'),
         ('Come funziona.', 'Quando il magnete attraversa le spire, il campo magnetico dentro la bobina cambia, e un campo che cambia spinge gli elettroni nel filo. È la legge di Faraday: così lavorano tutte le centrali.'),
         ('Da notare.', 'La corrente che nasce frena il magnete (legge di Lenz): l’energia elettrica non è gratis, la paga la caduta. Più spire danno più tensione.')],
 'LAMP': [('Che cos’è.', 'Una lampadina a filamento: trasforma la corrente in luce, e in molto calore.'),
          ('Com’è fatta.', 'Un filo sottilissimo di tungsteno avvolto a spirale, in un bulbo di vetro senz’aria perché non bruci. I due capi arrivano alla punta e alla vite dell’attacco.'),
          ('Come funziona.', 'Il filamento frena la corrente e si scalda fino a 2500 gradi: così caldo da fare luce. Funziona in tutti e due i versi.'),
          ('Attenzione.', 'Ogni lampadina è fatta per una tensione: con meno fa poca luce, con il doppio si brucia.')],
 'LED': [('Che cos’è.', 'Un diodo che fa luce. Consuma pochissimo: gli bastano 10 o 20 milliampere.'),
         ('Com’è fatto.', 'Un cristallo minuscolo dentro una cupola di resina che fa da lente. Dei due piedini il più lungo è il +; sul bordo c’è una parte piatta dal lato del −.'),
         ('Come funziona.', 'La corrente lo attraversa solo dal + al −. Sotto una soglia (1,8 V il rosso, 2,1 il verde, 2,9 il blu) resta spento; sopra lascia passare quasi tutto.'),
         ('Attenzione.', 'Da solo non sa limitarsi: collegato dritto a una pila si brucia. Gli serve sempre una resistenza in fila.')],
 'BUZ': [('Che cos’è.', 'Un cicalino: trasforma la corrente in suono.'),
         ('Com’è fatto.', 'Dentro ci sono un dischetto che vibra e un piccolo circuito che lo fa oscillare migliaia di volte al secondo. Il foro in alto lascia uscire il suono.'),
         ('Come funziona.', 'Appena riceve qualche volt nel verso giusto il dischetto vibra e sposta l’aria: quella vibrazione è il fischio che senti.'),
         ('Attenzione.', 'Ha un + e un −: al contrario resta muto.')],
 'MOT': [('Che cos’è.', 'Un motorino in corrente continua: trasforma la corrente in movimento.'),
         ('Com’è fatto.', 'Fuori due magneti fissi; dentro una bobina che ruota sull’albero, alimentata da due spazzole che strisciano su un collettore.'),
         ('Come funziona.', 'La corrente fa della bobina una calamita, che i magneti spingono a girare. A ogni mezzo giro il collettore inverte la corrente, e la spinta continua.'),
         ('Prova.', 'Scambia i poli della pila: gira al contrario. È lo stesso principio della bobina col magnete, usato alla rovescia.')],
 'SW': [('Che cos’è.', 'Un interruttore: apre o chiude il percorso della corrente.'),
        ('Com’è fatto.', 'Due contatti di metallo e una leva che li unisce o li separa. Tra i contatti aperti c’è aria, che non conduce.'),
        ('Come funziona.', 'Chiuso è come un filo; aperto è un’interruzione. Basta un solo punto aperto per fermare la corrente in tutto l’anello.'),
        ('Da sapere.', 'In casa si mette sempre sul filo di fase, così a luce spenta al portalampada non arriva tensione.')],
 'PB': [('Che cos’è.', 'Un pulsante: chiude il circuito solo finché resta premuto.'),
        ('Com’è fatto.', 'Come un interruttore, ma con una molla che riporta su il tasto appena lo lasci.'),
        ('Come funziona.', 'Premuto unisce i due contatti; rilasciato li separa. È il comando dei campanelli e dei tasti delle tastiere.'),
        ('Prova.', 'Mettilo in fila con il cicalino e una pila: hai fatto un campanello.')],
 'R': [('Che cos’è.', 'Una resistenza: frena la corrente di una quantità precisa, misurata in ohm (Ω).'),
       ('Com’è fatta.', 'Un cilindretto di ceramica coperto da uno strato sottile di carbone o metallo. Le fasce colorate dicono il valore: giallo, viola, marrone vuol dire 470 Ω.'),
       ('Come funziona.', 'Legge di Ohm: la corrente è la tensione divisa per la resistenza. Con 9 V e 470 Ω passano circa 19 mA; con 1 kΩ la metà.'),
       ('A cosa serve.', 'Protegge i LED, divide le tensioni, regola le correnti. L’energia che toglie diventa calore.')],
 'POT': [('Che cos’è.', 'Un potenziometro: una resistenza che cambi girando una manopola.'),
         ('Com’è fatto.', 'Una pista di carbone ad anello e un contatto strisciante mosso dall’alberino. Più pista attraversa la corrente, più resistenza incontra.'),
         ('Come funziona.', 'Girando sposti il contatto lungo la pista: da zero ohm fino al massimo, qui 1 kΩ.'),
         ('Dove lo trovi.', 'Nelle manopole del volume, nei regolatori di luce, nei joystick.')],
 'LDR': [('Che cos’è.', 'Una fotoresistenza: una resistenza che cambia con la luce.'),
         ('Com’è fatta.', 'Una serpentina di materiale sensibile alla luce su un dischetto di ceramica, sotto una finestrella trasparente.'),
         ('Come funziona.', 'La luce libera cariche nel materiale: illuminata conduce bene (poche centinaia di ohm), al buio quasi per niente (decine di migliaia).'),
         ('Dove la trovi.', 'Nei lampioni che si accendono da soli al tramonto e nelle lucine notturne.')],
 'C': [('Che cos’è.', 'Un condensatore: un piccolo serbatoio di carica elettrica. La capacità si misura in farad; qui in microfarad (µF).'),
       ('Com’è fatto.', 'Due lunghi fogli di alluminio separati da un isolante sottilissimo, arrotolati in un cilindro.'),
       ('Come funziona.', 'Collegato a una pila si riempie finché raggiunge la sua tensione, poi la corrente smette. Tolta la pila, restituisce la carica per un attimo.'),
       ('Attenzione.', 'Quelli veri di questo tipo hanno un verso e una tensione massima: montati al contrario si rovinano. Sul banco, per semplicità, il verso non conta.')],
 'D': [('Che cos’è.', 'Un diodo: una valvola a senso unico per la corrente.'),
       ('Com’è fatto.', 'Un cristallo di silicio con due zone trattate in modo diverso, chiuso in un cilindretto nero. La fascia chiara segna il catodo, il lato da cui la corrente esce.'),
       ('Come funziona.', 'Nel verso giusto conduce, tenendosi circa 0,7 V; nel verso opposto blocca.'),
       ('A cosa serve.', 'Protegge dai collegamenti al contrario e trasforma l’alternata in continua: quattro diodi insieme fanno un ponte raddrizzatore.')],
 'DV': [('Che cos’è.', 'Un deviatore: un interruttore con tre morsetti. Il contatto di mezzo, il comune, tocca uno dei due laterali, mai tutti e due.'),
        ('Com’è fatto.', 'Una lamella imperniata al centro che si appoggia da una parte o dall’altra. Non ha una posizione «spento»: sceglie una strada.'),
        ('Come funziona.', 'La corrente entra dal comune ed esce dal lato scelto. Due deviatori uniti da due fili comandano la stessa luce da due punti, come sulle scale di casa.'),
        ('Prova.', 'Monta due deviatori e unisci i loro laterali a due a due: ogni scambio accende o spegne la lampadina.')],
 'Q': [('Che cos’è.', 'Un transistor: un interruttore comandato dalla corrente invece che dal dito. È il mattone di tutti i chip.'),
       ('Com’è fatto.', 'Un cristallo di silicio a tre strati dentro una capsula nera, con tre piedini: collettore (C), base (B) ed emettitore (E).'),
       ('Come funziona.', 'Una piccola corrente che entra in base apre il passaggio tra collettore ed emettitore a una corrente fino a cento volte più grande. Senza corrente in base resta chiuso.'),
       ('Attenzione.', 'La base va sempre protetta con una resistenza, per esempio da 10 kΩ, e il carico (LED, motorino) si mette sul collettore.')],
 'SOL': [('Che cos’è.', 'Una cella solare, o fotovoltaica: trasforma la luce direttamente in corrente elettrica, senza niente che si muova.'),
         ('Com’è fatta.', 'Una fetta sottile di silicio a due strati, con sopra una griglia di fili sottili che raccolgono la corrente. Tante celle in fila formano un pannello.'),
         ('Come funziona.', 'La luce che colpisce il silicio libera degli elettroni, e il confine tra i due strati li spinge tutti dalla stessa parte. Più luce arriva, più corrente può dare; la tensione cambia poco.'),
         ('Da sapere.', 'Una cella sola dà circa mezzo volt: questa da 5 V ne ha dieci in fila. I pannelli sui tetti lavorano allo stesso modo, in grande.')],
 'NTC': [('Che cos’è.', 'Un termistore: una resistenza che cala quando la temperatura sale.'),
         ('Com’è fatto.', 'Una pastiglia di ossidi metallici cotti come una ceramica, tra due piedini. Questo vale 10 kΩ a temperatura ambiente.'),
         ('Come funziona.', 'Il calore libera cariche nel materiale: più è caldo, meglio conduce. Qui lo scaldi con un tocco e scende a 800 Ω, come quando sfiora i cento gradi.'),
         ('Dove lo trovi.', 'Nei termometri digitali, nei termostati, nelle batterie dei telefoni: ovunque un circuito debba sentire la temperatura.')],
 'HEAT': [('Che cos’è.', 'Un filo che scalda: una resistenza fatta apposta per trasformare la corrente in calore.'),
          ('Com’è fatto.', 'Un filo di nichel-cromo avvolto a spirale tra due colonnine, su una base di ceramica che non teme il calore. Vale 22 Ω.'),
          ('Come funziona.', 'Gli elettroni urtano gli atomi del filo e cedono loro energia: è l’effetto Joule. La potenza è tensione per corrente: con una pila da 9 V passano circa 0,4 A, più di 3 watt.'),
          ('Dove lo trovi.', 'In stufette, phon, tostapane e forni. Anche il filamento di una lampadina è un filo caldo, così caldo da fare luce.')],
 'EM': [('Che cos’è.', 'Un’elettrocalamita: una calamita che si accende e si spegne con la corrente.'),
        ('Com’è fatta.', 'Filo di rame smaltato avvolto in tante spire attorno a un bullone di ferro. Il ferro raccoglie il campo magnetico e lo rende molto più forte.'),
        ('Come funziona.', 'Ogni filo percorso da corrente crea attorno a sé un campo magnetico; avvolto in spire, i campi si sommano. Più corrente e più spire, più forza. Tolta la corrente, il ferro smette di attirare.'),
        ('Dove la trovi.', 'Nei relè, nei campanelli, nelle serrature elettriche, nelle gru che sollevano i rottami. È la bobina col magnete usata alla rovescia.')],
 'RL': [('Che cos’è.', 'Un relè: un interruttore mosso da un’elettrocalamita invece che dal dito.'),
        ('Com’è fatto.', 'Da una parte una bobina; sopra, un’ancora di ferro tenuta su da una molla; dall’altra un contatto. Bobina e contatto sono isolati tra loro: quattro piedini, due circuiti separati.'),
        ('Come funziona.', 'Quando nella bobina passano almeno 20 mA l’ancora viene attratta e sposta il contatto; tolta la corrente, la molla la riporta su. Così una corrente piccola ne comanda una grande.'),
        ('Prova.', 'Scegli il contatto «a riposo: chiuso» (sui relè veri è scritto NC) e alimenta la bobina passando dal suo stesso contatto: vibra da solo, come un vecchio campanello.')],
 'V': [('Che cos’è.', 'Un voltmetro: misura la tensione, cioè la differenza di spinta elettrica tra due punti.'),
       ('Com’è fatto.', 'Dentro ha una resistenza enorme, milioni di ohm, e un circuito che misura la pochissima corrente che la attraversa. Il puntale rosso va verso il +, il nero verso il −.'),
       ('Come si usa.', 'Si mette a cavallo del pezzo da misurare, in parallelo: così non cambia quasi niente nel circuito. Messo in fila, invece, blocca la corrente.'),
       ('Prova.', 'Misura una pila da sola e poi mentre accende una lampadina: sotto sforzo la sua tensione cala un po’.')],
 'A': [('Che cos’è.', 'Un amperometro: misura la corrente, cioè quanta carica passa in un punto ogni secondo.'),
       ('Com’è fatto.', 'Dentro ha una resistenza piccolissima, per non frenare la corrente che deve contare. Il puntale rosso va dalla parte da cui la corrente arriva.'),
       ('Come si usa.', 'Si mette in fila, sul percorso: la corrente lo deve attraversare. In un anello senza diramazioni segna lo stesso valore in qualunque punto.'),
       ('Attenzione.', 'Mai a cavallo di una pila: per la corrente è quasi un filo, e fa un cortocircuito.')],
 'FUSE': [('Che cos’è.', 'Un fusibile: l’anello debole messo apposta nel circuito.'),
          ('Com’è fatto.', 'Un filo sottilissimo dentro un tubetto di vetro, tra due cappucci di metallo. Sul cappuccio è scritta la corrente che regge: qui 500 mA.'),
          ('Come funziona.', 'Se la corrente supera il limite il filo si scalda, fonde e apre il circuito in una frazione di secondo.'),
          ('Perché serve.', 'Meglio perdere un fusibile da pochi centesimi che bruciare fili e pile. In casa lo stesso lavoro lo fa il magnetotermico, che si riarma.')],
}


svg = lambda icon, px=26: f'<svg width="{px}" height="{px}" viewBox="0 0 26 26" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none">{icon}</svg>'


def tile(t, i, extra=''):                                # un tasto del pannello: il simbolo, il nome sotto e la spia che si accende quando l'attrezzo è in mano; i è il suo posto nell'elenco tools
    _, name, icon, _ = next(q for q in TOOLS if q[0] == t)
    led = f'<span aria-hidden="true" style="position:absolute;right:4px;top:4px;width:5px;height:5px;border-radius:50%;background:{{{{ tools.{i}.led }}}};box-shadow:{{{{ tools.{i}.glow }}}}"></span>'
    return (f'<button type="button" aria-label="{name}" aria-pressed="{{{{ tools.{i}.pressed }}}}" onClick="{{{{ tools.{i}.pick }}}}" class="key" '
            f'style="{KEY};position:relative;flex-direction:column;gap:1px;min-width:0;padding:1px 0 0;font:600 var(--fs,11.5px)/13px {FH};{extra}'
            f'background:{{{{ tools.{i}.bg }}}};box-shadow:{{{{ tools.{i}.sh }}}};color:{{{{ tools.{i}.fg }}}}">{led}{svg(icon, 22)}'
            + (f'<span class="s">{SHORT[t]}</span><span class="f">{WIDE.get(t, name)}</span>' if t in SHORT else f'<span>{name}</span>') + '</button>')


def bench_head(cur, right, ink):                         # le tre facce del banco: il circuito, la breadboard e la scheda
    tab = lambda path, name, on: f'<a href="#/{path}"' + (' aria-current="page"' if on else '') + f' class="key" style="{KEY};border-radius:11px;border-color:transparent;min-width:0;padding:0 7px;font:600 var(--tf,17px)/20px {FH};' + (f'color:#1A1300;background:linear-gradient(180deg,#FFD84A,#F7BB00);box-shadow:inset 0 1px 0 rgba(255,255,255,.6)' if on else 'background:transparent;box-shadow:none;color:#F4F2EC') + f'">{name}</a>'
    return f"""<header style="position:absolute;left:0;right:0;top:0;display:flex;align-items:center;gap:10px;padding:14px 16px 0">
<a href="#/" aria-label="Torna ai laboratori" class="key" style="{KEY};width:44px;height:44px;flex:none">{B.ICON_BACK}</a>
<h1 style="margin:0;flex:1;min-width:0;font:700 26px/28px {FH}">Banco libero</h1>
<nav class="duo" aria-label="Che cosa vuoi fare sul banco" style="box-sizing:border-box;height:44px;padding:3px;border-radius:14px;border:1px solid rgba(255,255,255,.13);background:#17191D;box-shadow:inset 0 2px 3px rgba(0,0,0,.65)">{tab('banco', 'Circuito', cur == 0)}{tab('banco/breadboard', 'Breadboard', cur == 1)}{tab('banco/pcb', 'PCB', cur == 2)}</nav>
{right}
</header>"""


GROW = (f'<button type="button" onClick="{{{{ grow }}}}" aria-label="{{{{ sizeAria }}}}" class="key" style="{KEY};height:44px;padding:0 11px;flex:none;gap:6px;white-space:nowrap;font:600 15px/20px {FB};color:@@INK@@">'
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 15v5h-5M4 4l6 6M20 20l-6-6"></path></svg>{{ sizeLabel }}<span class="wd">{{ sizeUnit }}</span></button>')
ICON_UNDO = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 14 4 9l5-5"></path><path d="M4 9h10.500a5.500 5.500 0 0 1 0 11H11"></path></svg>'
ICON_REDO = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 14 5-5-5-5"></path><path d="M20 9H9.500a5.500 5.500 0 0 0 0 11H13"></path></svg>'
# i due tasti sopra il banco: un passo indietro, e di nuovo avanti
UNDO = (f'<div class="undo" role="group" aria-label="Mosse">'
        f'<button type="button" class="key" onClick="{{{{ undo }}}}" aria-label="Annulla l’ultima mossa" aria-disabled="{{{{ undoOff }}}}" style="{KEY};width:44px;height:44px;border-radius:14px;opacity:{{{{ undoDim }}}}">{ICON_UNDO}</button>'
        f'<button type="button" class="key" onClick="{{{{ redo }}}}" aria-label="Rifai la mossa annullata" aria-disabled="{{{{ redoOff }}}}" style="{KEY};width:44px;height:44px;border-radius:14px;opacity:{{{{ redoDim }}}}">{ICON_REDO}</button></div>')
ACTS = (f'<sc-for list="{{{{ acts }}}}" as="a" hint-placeholder-count="2"><button type="button" onClick="{{{{ a.pick }}}}" aria-label="{{{{ a.aria }}}}" class="key" '
        f'style="box-sizing:border-box;display:flex;align-items:center;justify-content:center;height:48px;padding:{{{{ a.pad }}}};flex:{{{{ a.flex }}}};min-width:0;margin-left:{{{{ a.ml }}}};'
        f'border:1px solid {{{{ a.bd }}}};border-radius:13px;background:{{{{ a.bg }}}};box-shadow:{{{{ a.sh }}}};color:{{{{ a.fg }}}};cursor:pointer;white-space:nowrap;font:{{{{ a.font }}}} {FH}">{{{{ a.label }}}}</button></sc-for>')


def banco_libero():
    w = B.WORLD['mat']                                    # l'altezza del foglio sta nella variabile --sh (vedi .bench nel CSS): 394 con due file di pezzi, 447 con tre
    last = len(TOOLS) - 1
    seat = lambda rows: {t: f'{r + 1}/{c + 1}' for r, row in enumerate(rows) for c, t in enumerate(row)}
    two, three = seat(ROWS), seat(ROWS3)
    assert sorted(two) == sorted(three) == sorted(t for t, *_ in TOOLS[1:last]), 'ogni pezzo ha un posto sia nelle due file sia nelle tre'
    fixed = tile('W', 0) + tile('X', last)               # filo e gomma restano fermi: servono di continuo
    bay = ''.join(tile(TOOLS[i][0], i, f'--p:{two[TOOLS[i][0]]};--q:{three[TOOLS[i][0]]};') for i in range(1, last))
    html = f"""
<div class="bench" style="position:relative;width:390px;height:100%;overflow:hidden;background:{w['bg']};color:{HI};font-family:{FB}">
{STAGE.replace('@@VB@@px', 'calc(var(--sh) - 24px)')}
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;bottom:calc(var(--sh) - 24px);pointer-events:none;background:radial-gradient(80% 64% at 50% 50%,rgba(0,0,0,0) 56%,{w['edge']} 100%)"></div>
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;height:132px;pointer-events:none;background:linear-gradient(180deg,{w['edge']} 0%,{w['edge']} 60%,{B.rgba0(w['edge'])} 100%)"></div>
{bench_head(0, GROW.replace('@@INK@@', w['ink']), w['ink'])}
<sc-if value="{{{{ plain }}}}" hint-placeholder-val="{{{{ true }}}}">{UNDO}</sc-if>
<section class="glass" style="{B.SHEET};height:var(--sh)">
<sc-if value="{{{{ plain }}}}" hint-placeholder-val="{{{{ true }}}}">{B.METERS}</sc-if>
<div aria-live="polite" class="say" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<div style="display:flex;align-items:center;gap:10px">
<h2 style="{B.H2};flex:1;min-width:0;color:{{{{ titleColor }}}}">{{{{ title }}}}</h2>
<sc-if value="{{{{ hasLook }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ look }}}}" aria-label="Guarda il pezzo da vicino e leggi la sua scheda" class="key" style="{KEY};height:38px;padding:0 12px;flex:none;font:600 15px/20px {FB}">Scheda</button></sc-if>
</div>
<sc-if value="{{{{ plain }}}}" hint-placeholder-val="{{{{ true }}}}"><p style="{B.TXT}">{{{{ text }}}}</p></sc-if>
<sc-if value="{{{{ looking }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scroll" style="flex:1;min-height:0;overflow-y:auto;margin-top:8px">
<sc-for list="{{{{ info }}}}" as="p" hint-placeholder-count="4"><p style="margin:0 0 10px;font:400 16px/22px {FB};color:{MID}"><span style="font-weight:600;color:{HI}">{{{{ p.k }}}}</span> {{{{ p.t }}}}</p></sc-for>
</div></sc-if>
<div style="margin-top:auto;padding-top:10px;display:flex;gap:8px;min-height:48px">{ACTS}</div>
</div>
<sc-if value="{{{{ plain }}}}" hint-placeholder-val="{{{{ true }}}}"><div role="group" aria-label="Pezzi da appoggiare" class="pal"><div class="fix">{fixed}</div><div class="bay scroll">{bay}</div></div></sc-if>
</section>
</div>
"""
    js = open(os.path.join(HERE, 'appsrc', 'banco_libero.js')).read().replace('@@TOOLS@@', JS([dict(t=t, name=n, hint=h) for t, n, _, h in TOOLS])).replace('@@INFO@@', JS({k: [(a, re.sub(r'(\d) (kΩ|Ω|µF|mA|A|V)(?!\w)', '\\1\u00a0\\2', t)) for a, t in v] for k, v in INFO.items()}))      # il numero e la sua unità restano sulla stessa riga
    bench = open(os.path.join(HERE, 'banco', 'bench.js')).read()
    magnet = open(os.path.join(HERE, 'appsrc', 'magnete.js')).read()
    return block('screen', 'banco', html, title='Banco libero', edge=w['edge']), bench + '\n' + magnet + '\n' + js


# ---------------------------------------------------------------------------
# LA SCHEDA: dal circuito al PCB
# ---------------------------------------------------------------------------
# I circuiti pronti: nome, una riga, il nome stampato sulla scheda, che cosa fare quando è accesa. I collegamenti stanno in pcb_model.js (LIB).
KITS = {
 'banco': dict(name='Il circuito sul banco', text='', label='IL MIO CIRCUITO'),
 'vuota': dict(name='Una scheda vuota', text='Scegli i pezzi uno per uno e collegali come vuoi.', label='LA MIA SCHEDA'),
 'led': dict(name='Un LED con l’interruttore', text='Quattro pezzi: perfetta per cominciare.', label='PRIMA SCHEDA', live='Tocca l’interruttore rosso: il LED si spegne e si riaccende.'),
 'buio': dict(name='Luce che si accende al buio', text='Una fotoresistenza comanda un transistor.', label='LUCE AL BUIO', live='Tocca la fotoresistenza per scoprirla o coprirla: al buio la lampadina si accende.'),
 'tempo': dict(name='Luce a tempo', text='Premi, e il LED si spegne da solo.', label='LUCE A TEMPO', live='Premi il pulsante blu: il LED resta acceso anche dopo, finché il condensatore si svuota.'),
 'turno': dict(name='Due luci a turno', text='Due transistor si spengono a vicenda.', label='A TURNO', live='I due LED si danno il cambio da soli. Sul banco, con una pila sola, i fili si sarebbero incrociati: su una scheda no.'),
 'caldo': dict(name='Allarme per il caldo', text='Suona quando la temperatura sale.', label='ALLARME CALDO', live='Tocca il termistore: da caldo il cicalino suona, da freddo tace.'),
 'rele': dict(name='Lampeggiatore a relè', text='Il relè scatta e rilascia da solo.', label='LAMPEGGIO', live='Il relè scatta, si toglie la corrente da solo, rilascia e ricomincia: la lampadina lampeggia.'),
 'ponte': dict(name='Dall’alternata alla continua', text='Quattro diodi raddrizzano la corrente.', label='RADDRIZZATORE', live='La corrente arriva a onde, avanti e indietro, ma il LED resta acceso: i diodi la raddrizzano e il condensatore riempie i vuoti.'),
 'solare': dict(name='Lampada solare', text='Di giorno si carica, al buio resta accesa.', label='SOLE E BUIO', live='Tocca la cella per cambiare la luce: anche al buio il condensatore tiene acceso il LED ancora per un po’.'),
}
WHY = dict(touch='Tocca i comandi: funzionano come sul banco. ', flow='I puntini chiari sono la corrente: corre nelle piste e torna dal piano di massa. Capovolgi la scheda per vederlo.')
# Le lavorazioni. t: titolo; d: che cosa è appena successo e perché; go: il tasto che ci porta. {fori}, {ink} e {esito} li riempie la pagina.
FAB = [
 dict(t='Pronti a fabbricare', d='La tua scheda nasce come quelle vere: un foglio alla volta, poi luce, acido, vernice e stagno. Sono diciassette passaggi, e si comincia dal basso.', go=''),
 dict(t='Il piano di massa', d='Un foglio di rame più sottile di un capello: 35 millesimi di millimetro. Sarà la faccia di sotto, la strada larga da cui la corrente torna alla pila.', go='Stendi il piano di massa'),
 dict(t='L’isolante', d='Tessuto di vetro impregnato di resina: si chiama FR-4. Tiene separate le due facce di rame e dà robustezza alla scheda, che sarà spessa 1,6 millimetri.', go='Appoggia l’isolante'),
 dict(t='Il rame di sopra', d='Un altro foglio di rame, uguale al primo. Per ora copre tutto: le piste nasceranno togliendo quello che non serve.', go='Appoggia il rame'),
 dict(t='La pressa', d='A circa 180 gradi la resina si scioglie, riempie ogni vuoto e poi indurisce. I tre fogli diventano un pezzo solo: il laminato.', go='Premi e scalda'),
 dict(t='I fori', d='Una punta guidata dal computer fa {fori}. Gira a decine di migliaia di giri al minuto: se fosse lenta strapperebbe il vetro.', go='Fora'),
 dict(t='Il rame nei fori', d='La parete di un foro è isolante: sopra e sotto non si toccherebbero. Un bagno la riveste di rame, e ogni foro diventa un ponte tra le due facce.', go='Metti il rame nei fori'),
 dict(t='Il film sensibile alla luce', d='Un rullo stende sul rame una pellicola azzurra, il fotoresist. Dove la colpisce la luce ultravioletta, indurisce.', go='Stendi il film'),
 dict(t='Il disegno', d='Un laser ultravioletto ripassa le tue piste e le tue piazzole. Dove passa, il film indurisce e diventa blu scuro; il resto rimane morbido.', go='Disegna con la luce'),
 dict(t='Lo sviluppo', d='Un lavaggio porta via il film rimasto morbido. Quello indurito resta al suo posto, e copre il rame da salvare.', go='Lava il film morbido'),
 dict(t='L’incisione', d='L’acido scioglie tutto il rame scoperto. Sotto il film non arriva: lì restano le piste e, sulla faccia di sotto, il piano di massa.', go='Spruzza l’acido'),
 dict(t='Le tue piste', d='Il film ha finito il suo lavoro: un altro bagno lo toglie e il rame torna a vista. Questo è il tuo circuito.', go='Togli il film'),
 dict(t='La vernice', d='Copre le piste, le protegge dall’aria e impedisce allo stagno di unire due piazzole vicine. Dove si salda restano aperte delle finestre.', go='Stendi la vernice'),
 dict(t='Le scritte', d='Inchiostro {ink}: il contorno di ogni pezzo e la sua sigla, per chi monta e per chi ripara. Dai un nome alla tua scheda.', go='Stampa le scritte'),
 dict(t='Le piazzole', d='Il rame nudo si ossida, e poi si salda male. Un velo di stagno lo protegge. Con l’oro la piazzola è più piatta e dura di più, ma costa.', go='Copri le piazzole'),
 dict(t='Il taglio', d='Finora la scheda stava dentro un pannello più grande, che le macchine tengono ben fermo. Una fresa gira attorno al bordo e la libera.', go='Taglia la scheda'),
 dict(t='Il collaudo', d='Due sonde toccano le piazzole a coppie: ogni collegamento deve condurre, e nessuno deve toccarne un altro. {esito}', go='Collauda'),
 dict(t='Il montaggio', d='I piedini entrano nei fori, i pezzi più bassi per primi. Poi la scheda passa su un’onda di stagno fuso, che li salda tutti insieme.', go='Monta i pezzi'),
]
PCB_ROWS = (['BAT', 'LED', 'LAMP', 'BUZ', 'MOT', 'SOL', 'AC', 'EM', 'HEAT', 'RL', 'FUSE'], ['R', 'SW', 'PB', 'Q', 'C', 'D', 'POT', 'LDR', 'NTC', 'DV', 'X'])      # i pezzi della scheda vuota, su due file o, dove lo schermo è alto, su tre
PCB_ROWS3 = (['BAT', 'LED', 'LAMP', 'BUZ', 'MOT', 'SOL', 'AC', 'EM'], ['R', 'SW', 'PB', 'Q', 'C', 'D', 'POT', 'RL'], ['LDR', 'NTC', 'DV', 'FUSE', 'HEAT', 'X'])


# ---------------------------------------------------------------- la breadboard
BB_TOOLS = ['W', 'R', 'LED', 'PB', 'BUZ', 'C', 'D', 'LDR', 'Q', 'X']
BB_NAME = {'W': 'Cavetto'}
BB_HINT = {
    'W': 'Tocca il foro di partenza e poi quello d’arrivo, oppure trascina il dito dall’uno all’altro.',
    'R': 'Tocca il foro per la prima gamba, poi quello per la seconda: in due colonne diverse.',
    'LED': 'Tocca prima il foro per la gamba + (quella lunga, col segno rosso), poi quello per la gamba −.',
    'PB': 'Tocca una colonna: il pulsante si mette a cavallo del solco e prende anche la colonna due posti più in là.',
    'BUZ': 'Tocca prima il foro per la gamba +, poi quello per la gamba −.',
    'C': 'Tocca prima il foro per la gamba +, poi quello per la gamba − (dal lato della fascia chiara).',
    'D': 'Tocca il foro da cui la corrente entra, poi quello da cui esce.',
    'LDR': 'Tocca il foro per la prima gamba, poi quello per la seconda.',
    'Q': 'Tocca un foro: le tre zampe entrano in quella colonna e nelle due accanto.',
    'X': 'Tocca un pezzo o un cavetto per toglierlo.',
}
BB_GUIDE = [
    dict(k='strisce', name='Le colonne', xray=1,
         text='Sotto la plastica ogni mezza colonna di cinque fori è unita da una lamella di metallo: guarda, te la mostro in trasparenza. Tocca un foro qualsiasi delle colonne.',
         done='I cinque fori della lamella gialla sono un punto solo: due gambe infilate lì si toccano, come se le avessi attorcigliate.'),
    dict(k='binari', name='I binari', xray=1,
         text='Le file lunghe in alto e in basso sono i binari: portano la pila lungo tutta la basetta. Tocca un foro di un binario.',
         done='Tutta la fila è una sola lamella. I binari in alto sono già attaccati alla pila: filo rosso al +, filo nero al −. Quelli in basso no, finché non li unisci tu.'),
    dict(k='solco', name='Il solco', xray=1,
         text='Il solco al centro divide la basetta: la mezza colonna sopra non tocca quella sotto. Prendi il Cavetto e uniscile: tocca un foro sopra il solco, poi uno sotto.',
         done='Ora quelle due mezze colonne sono un punto solo. A cavallo del solco si mettono i pulsanti e i circuiti integrati, con le zampe metà di qua e metà di là.'),
    dict(k='piu', name='Porta il +',
         text='Adesso un circuito vero: un LED acceso. Con il Cavetto unisci il binario + in alto a una colonna qualsiasi.',
         done='In quella colonna adesso c’è il + della pila: l’alone arancione mostra fin dove arriva la tensione.'),
    dict(k='res', name='La resistenza',
         text='Il LED da solo si brucerebbe: prima ci vuole una resistenza. Infila una gamba nella colonna dove arriva il + e l’altra in una colonna libera.',
         done='La corrente dovrà passare dalla resistenza, che la tiene bassa. Le gambe stanno in due colonne diverse: nella stessa colonna la resistenza verrebbe saltata.'),
    dict(k='led', name='Il LED',
         text='Ora il LED: prima la gamba + (quella lunga, col segno rosso) nella colonna dove finisce la resistenza, poi l’altra in una colonna libera.',
         done='Il LED è al suo posto, ma resta spento: alla corrente manca ancora la strada per tornare alla pila.'),
    dict(k='meno', name='Chiudi il giro',
         text='Con un Cavetto unisci la colonna della gamba − del LED al binario − in alto.',
         done='Acceso! La corrente esce dal +, passa nel cavetto, nella resistenza, nel LED e torna al −. Su una breadboard ogni circuito nasce così: una colonna per ogni punto dove due pezzi si incontrano.'),
]


def breadboard():
    w = B.WORLD['mat']
    seat = lambda rows: {t: f'{r + 1}/{c + 1}' for r, row in enumerate(rows) for c, t in enumerate(row)}
    mid = BB_TOOLS[1:-1]
    two, three = seat([mid[:4], mid[4:]]), seat([mid[:3], mid[3:6], mid[6:]])
    fixed = (tile('W', 0) + tile('X', len(BB_TOOLS) - 1)).replace('aria-label="Filo"', 'aria-label="Cavetto"').replace('<span>Filo</span>', '<span>Cavetto</span>')
    bay = ''.join(tile(t, i + 1, f'--p:{two[t]};--q:{three[t]};') for i, t in enumerate(mid))
    html = f"""
<div class="bench bread" style="position:relative;width:390px;height:100%;overflow:hidden;background:{w['bg']};color:{HI};font-family:{FB}">
{STAGE.replace('@@VB@@px', 'calc(var(--sh) - 24px)')}
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;bottom:calc(var(--sh) - 24px);pointer-events:none;background:radial-gradient(80% 64% at 50% 50%,rgba(0,0,0,0) 56%,{w['edge']} 100%)"></div>
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;height:132px;pointer-events:none;background:linear-gradient(180deg,{w['edge']} 0%,{w['edge']} 60%,{B.rgba0(w['edge'])} 100%)"></div>
{bench_head(1, GROW.replace('@@INK@@', w['ink']), w['ink'])}
{UNDO}
<section class="glass" style="{B.SHEET};height:var(--sh)">
<sc-if value="{{{{ plain }}}}" hint-placeholder-val="{{{{ true }}}}">{B.METERS}</sc-if>
<div aria-live="polite" class="say" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:14px">
<h2 style="{B.H2};color:{{{{ titleColor }}}}">{{{{ title }}}}</h2>
<p style="{B.TXT}">{{{{ text }}}}</p>
<div style="margin-top:auto;padding-top:10px;display:flex;gap:8px;min-height:48px">{ACTS}</div>
</div>
<div role="group" aria-label="Pezzi da infilare" class="pal"><div class="fix">{fixed}</div><div class="bay scroll">{bay}</div></div>
</section>
</div>
"""
    names = {t: n for t, n, *_ in TOOLS}
    tools = [dict(t=t, name=BB_NAME.get(t, names[t]), hint=BB_HINT[t]) for t in BB_TOOLS]
    js = open(os.path.join(HERE, 'appsrc', 'breadboard.js')).read().replace('@@TOOLS@@', JS(tools)).replace('@@GUIDE@@', JS(BB_GUIDE))
    return block('screen', 'breadboard', html, title='Breadboard', edge=w['edge']), js


def pcb_libera():
    w = B.WORLD['cad']
    order = [t for col in zip(*PCB_ROWS) for t in col]
    seat = lambda rows: {t: f'{r + 1}/{c + 1}' for r, row in enumerate(rows) for c, t in enumerate(row)}
    two, three = seat(PCB_ROWS), seat(PCB_ROWS3)
    assert sorted(two) == sorted(three) == sorted(order), 'ogni pezzo ha un posto sia nelle due file sia nelle tre'
    bay = ''.join(tile(t, i, f'--p:{two[t]};--q:{three[t]};') for i, t in enumerate(order))
    flip = (f'<button type="button" onClick="{{{{ flip }}}}" aria-label="Capovolgi la scheda" class="key" style="{KEY};height:44px;padding:0 11px;flex:none;gap:6px;font:600 15px/20px {FB};color:{w["ink"]}">'
            '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9.5C5.500 6.300 8.500 4.500 12 4.500c4.500 0 8 3 8 7M20 14.500c-1.500 3.200-4.500 5-8 5-4.500 0-8-3-8-7M20 6.500v5h-5M4 17.500v-5h5"></path></svg><span class="wd">Capovolgi</span></button>')
    right = f'<sc-if value="{{{{ hasSize }}}}" hint-placeholder-val="{{{{ true }}}}">{GROW.replace("@@INK@@", w["ink"])}</sc-if><sc-if value="{{{{ hasFlip }}}}" hint-placeholder-val="{{{{ false }}}}">{flip}</sc-if>'
    tabs = (f'<nav class="fasi" aria-label="Le fasi della scheda"><sc-for list="{{{{ tabs }}}}" as="t" hint-placeholder-count="4"><button type="button" onClick="{{{{ t.pick }}}}" aria-current="{{{{ t.cur }}}}" class="key" '
            f'style="{KEY};position:relative;height:44px;min-width:0;border-radius:11px;font:600 16px/20px {FH};background:{{{{ t.bg }}}};box-shadow:{{{{ t.sh }}}};color:{{{{ t.fg }}}}">'
            f'<span aria-hidden="true" style="position:absolute;right:5px;top:5px;width:5px;height:5px;border-radius:50%;background:{{{{ t.led }}}};box-shadow:{{{{ t.glow }}}}"></span>{{{{ t.name }}}}</button></sc-for></nav>')
    kits = (f'<div class="scroll kits" role="group" aria-label="Circuiti da cui partire"><sc-for list="{{{{ kits }}}}" as="k" hint-placeholder-count="5"><button type="button" onClick="{{{{ k.pick }}}}" aria-pressed="{{{{ k.cur }}}}" class="key" '
            f'style="box-sizing:border-box;display:flex;align-items:center;gap:12px;width:100%;min-height:54px;padding:7px 12px;border:0;border-radius:12px;text-align:left;cursor:pointer;background:{{{{ k.bg }}}};box-shadow:{{{{ k.sh }}}}">'
            f'<span aria-hidden="true" style="flex:none;width:8px;height:8px;border-radius:50%;background:{{{{ k.led }}}};box-shadow:{{{{ k.glow }}}}"></span>'
            f'<span style="min-width:0"><span style="display:block;font:600 17px/21px {FH};color:{{{{ k.fg }}}}">{{{{ k.name }}}}</span><span style="display:block;font:400 14px/19px {FB};color:{MID}">{{{{ k.text }}}}</span></span></button></sc-for></div>')
    colors = (f'<sc-if value="{{{{ hasColors }}}}" hint-placeholder-val="{{{{ false }}}}"><div role="group" aria-label="Colore della vernice" class="scelte"><sc-for list="{{{{ colors }}}}" as="c" hint-placeholder-count="6"><button type="button" onClick="{{{{ c.pick }}}}" aria-pressed="{{{{ c.cur }}}}" aria-label="{{{{ c.aria }}}}" class="key" '
              f'style="box-sizing:border-box;flex:1 1 0;min-width:0;height:44px;padding:0;border-radius:12px;border:3px solid {{{{ c.ring }}}};background:{{{{ c.bg }}}};cursor:pointer"></button></sc-for></div></sc-if>')
    finish = (f'<sc-if value="{{{{ hasFinish }}}}" hint-placeholder-val="{{{{ false }}}}"><div role="group" aria-label="Che cosa copre le piazzole" class="scelte"><sc-for list="{{{{ finishes }}}}" as="c" hint-placeholder-count="2"><button type="button" onClick="{{{{ c.pick }}}}" aria-pressed="{{{{ c.cur }}}}" class="key" '
              f'style="{KEY};flex:1 1 0;min-width:0;height:44px;gap:9px;font:600 16px/20px {FH};background:{{{{ c.bg }}}};box-shadow:{{{{ c.sh }}}};color:{{{{ c.fg }}}}"><span aria-hidden="true" style="width:14px;height:14px;border-radius:50%;background:{{{{ c.dot }}}}"></span>{{{{ c.name }}}}</button></sc-for></div></sc-if>')
    name = (f'<sc-if value="{{{{ hasName }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scelte nome" data-keep="nome"><input type="text" maxlength="18" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="done" aria-label="Il nome da stampare sulla scheda" '
            f'style="box-sizing:border-box;width:100%;height:44px;padding:0 14px;border-radius:12px;border:1px solid rgba(255,255,255,.22);background:#17191D;box-shadow:inset 0 2px 3px rgba(0,0,0,.65);color:{HI};font:600 18px/24px {FH};-webkit-user-select:text;user-select:text"></div></sc-if>')
    html = f"""
<div class="bench pcb {{{{ cls }}}}" style="position:relative;width:390px;height:100%;overflow:hidden;--s0:{{{{ sh }}}}px;background:{w['bg']};color:{HI};font-family:{FB}">
{STAGE.replace('@@VB@@px', 'calc(var(--sh) - 24px)')}
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;bottom:calc(var(--sh) - 24px);pointer-events:none;background:radial-gradient(84% 70% at 50% 50%,rgba(0,0,0,0) 60%,{w['edge']} 100%)"></div>
<div aria-hidden="true" style="position:absolute;left:0;right:0;top:0;height:112px;pointer-events:none;background:linear-gradient(180deg,{w['edge']} 0%,{B.rgba0(w['edge'])} 100%)"></div>
{bench_head(2, right, w['ink'])}
<section class="glass" style="{B.SHEET};height:var(--sh)">
<sc-if value="{{{{ working }}}}" hint-placeholder-val="{{{{ true }}}}">{tabs}</sc-if>
<sc-if value="{{{{ testing }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="flex:none;padding-top:10px">{B.METERS}</div></sc-if>
<div aria-live="polite" class="say" style="flex:1;min-height:0;display:flex;flex-direction:column;padding-top:10px">
<div style="display:flex;align-items:center;gap:10px">
<h2 style="{B.H2};flex:1;min-width:0;font-size:24px;line-height:28px;color:{{{{ titleColor }}}}">{{{{ title }}}}</h2>
<sc-if value="{{{{ making }}}}" hint-placeholder-val="{{{{ false }}}}"><button type="button" onClick="{{{{ toggle }}}}" aria-label="{{{{ countAria }}}}" aria-expanded="{{{{ listing }}}}" class="key" style="{KEY};flex:none;height:36px;margin:-4px 0;padding:0 10px;gap:6px;border-radius:11px;font:600 15px/20px {FH}">{{{{ count }}}}<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"></path></svg></button></sc-if>
</div>
<sc-if value="{{{{ making }}}}" hint-placeholder-val="{{{{ false }}}}"><div aria-hidden="true" style="flex:none;height:4px;margin-top:7px;border-radius:2px;background:#0B0D10;overflow:hidden"><div style="height:100%;width:{{{{ fill }}}};border-radius:2px;background:#FFC918;transition:width .4s ease"></div></div></sc-if>
<sc-if value="{{{{ picking }}}}" hint-placeholder-val="{{{{ false }}}}">{kits}</sc-if>
<sc-if value="{{{{ working }}}}" hint-placeholder-val="{{{{ true }}}}"><sc-if value="{{{{ told }}}}" hint-placeholder-val="{{{{ true }}}}"><p style="{B.TXT};margin-top:5px">{{{{ text }}}}</p></sc-if></sc-if>
{colors}{finish}{name}
<sc-if value="{{{{ making }}}}" hint-placeholder-val="{{{{ false }}}}"><sc-if value="{{{{ told }}}}" hint-placeholder-val="{{{{ true }}}}"><div class="fetta" data-keep="fetta"></div></sc-if></sc-if>
<sc-if value="{{{{ listing }}}}" hint-placeholder-val="{{{{ false }}}}"><div class="scroll kits" role="group" aria-label="Tutti i passaggi della fabbrica"><sc-for list="{{{{ steps }}}}" as="s" hint-placeholder-count="6"><button type="button" onClick="{{{{ s.pick }}}}" aria-current="{{{{ s.cur }}}}" class="key" style="box-sizing:border-box;flex:none;display:flex;align-items:center;gap:12px;width:100%;height:44px;padding:0 12px;border:0;border-radius:11px;text-align:left;cursor:pointer;background:{{{{ s.bg }}}};box-shadow:{{{{ s.sh }}}};color:{{{{ s.fg }}}};font:600 17px/21px {FH}"><span style="flex:none;width:20px;text-align:right;color:{MID}">{{{{ s.n }}}}</span>{{{{ s.name }}}}</button></sc-for></div></sc-if>
<div style="margin-top:auto;padding-top:10px;display:flex;gap:8px;min-height:48px">{ACTS}</div>
</div>
<sc-if value="{{{{ bare }}}}" hint-placeholder-val="{{{{ false }}}}"><div role="group" aria-label="Pezzi da mettere sulla scheda" class="pal"><div class="bay scroll">{bay}</div></div></sc-if>
</section>
</div>
"""
    src = lambda n: open(os.path.join(HERE, 'appsrc', n)).read()
    nb = lambda t: re.sub(r'(\d) (kΩ|Ω|µF|mm|mA|A|V)(?!\w)', '\\1\u00a0\\2', t)
    js = (src('pcb_libera.js').replace('@@KITS@@', JS(KITS)).replace('@@FAB@@', JS([{k: nb(v) for k, v in f.items()} for f in FAB])).replace('@@WHY@@', JS(WHY)).replace('@@TOOLS@@', JS(order)))
    return block('screen', 'pcb-libera', html, title='La tua scheda', edge=w['edge']), src('pcb_model.js') + '\n' + src('pcb_scene.js') + '\n' + js


# ---------------------------------------------------------------------------
# ATLANTE E PERCORSO: due elenchi sul frontalino grafite
# ---------------------------------------------------------------------------
def listing(title, count_hole, content, cur):
    return f"""
<div style="position:relative;width:390px;height:100%;overflow:hidden;background:{GRAPH};color:{HI};font-family:{FB}">
<header style="position:absolute;left:0;right:0;top:0;height:70px;box-sizing:border-box;display:flex;align-items:baseline;justify-content:space-between;gap:12px;padding:20px 16px 0">
<h1 style="margin:0;font:700 30px/32px {FH}">{title}</h1>
<span style="font:500 15px/20px {FB};color:{MID}">{{{{ {count_hole} }}}}</span>
</header>
<div class="scroll" style="position:absolute;left:0;right:0;top:70px;bottom:67px;overflow-y:auto;padding:0 16px 24px">
{content}
</div>
<nav aria-label="Sezioni" style="position:absolute;left:0;right:0;bottom:0;height:67px;box-sizing:border-box;padding:6px 16px 12px;background:rgba(17,19,23,.92);border-top:1px solid rgba(255,255,255,.12);display:grid;grid-template-columns:repeat(4, minmax(0, 1fr))">{nav(cur)}</nav>
</div>
"""


GROUP_H = (f'<h2 style="margin:0 0 10px;display:flex;align-items:center;gap:10px;font:700 21px/26px {FH}"><span aria-hidden="true" style="width:10px;height:10px;flex:none;border-radius:50%;background:{{{{ g.ink }}}}"></span>'
           f'<span style="flex:1;min-width:0">{{{{ g.name }}}}</span><span style="font:500 14px/18px {FB};color:{LOW}">{{{{ g.count }}}}</span></h2>')
ROW = f"{KEY};justify-content:flex-start;gap:12px;text-align:left"
OFF = "box-sizing:border-box;display:flex;align-items:center;gap:12px;border-radius:13px;border:1px dashed rgba(255,255,255,.17)"


def atlante():
    content = f"""<p style="margin:2px 0 0;font:400 16px/22px {FB};color:{MID}">I pezzi che hai incontrato nelle lezioni. Toccane uno per rivederlo nel suo laboratorio.</p>
<sc-for list="{{{{ groups }}}}" as="g" hint-placeholder-count="3">
<section style="margin-top:22px">
{GROUP_H}
<div style="display:flex;flex-direction:column;gap:8px">
<sc-for list="{{{{ g.items }}}}" as="p" hint-placeholder-count="5">
<sc-if value="{{{{ p.open }}}}" hint-placeholder-val="{{{{ true }}}}"><a href="{{{{ p.href }}}}" class="key" style="{ROW};padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">{{{{ p.name }}}}</span><span style="font:400 15px/20px {FB};color:{MID}">{{{{ p.desc }}}}</span></span>{ICON_GO}</a></sc-if>
<sc-if value="{{{{ p.locked }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="{OFF};min-height:48px;padding:10px 14px;color:{LOW}">
<span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ p.name }}}}</span><span style="flex:none;font:500 14px/18px {FB}">{{{{ p.when }}}}</span></div></sc-if>
</sc-for>
</div>
</section>
</sc-for>"""
    js = """(function () {
class Component extends DCLogic {
renderVals() {
LOV.tint('""" + GEDGE + """');
let seen = 0, all = 0;
const groups = LOV.data.map((l) => {
const far = LOV.far(l.id);
let n = 0;
const items = l.pieces.map((p) => { const open = p.frm <= far; all++; if (open) { n++; seen++; }
return { name: p.name, desc: p.desc, open, locked: !open, when: 'Lezione ' + p.frm, href: '#/' + l.id + '?pezzo=' + p.id }; });
return { name: l.name, ink: l.ink, count: n + ' di ' + items.length, items };
});
return { groups, count: seen === 1 ? '1 pezzo su ' + all : seen + ' pezzi su ' + all };
}
}
LOV.logic['atlante'] = Component;
})();
"""
    return block('screen', 'atlante', listing('Atlante', 'count', content, 2), title='Atlante', edge=GEDGE), js


def percorso():
    num = f"flex:none;width:22px;font:600 16px/20px {FH};color:{LOW}"
    content = f"""<p style="margin:2px 0 0;font:400 16px/22px {FB};color:{MID}">Tutte le lezioni, in ordine. Quelle fatte si possono riaprire.</p>
<sc-for list="{{{{ groups }}}}" as="g" hint-placeholder-count="3">
<section style="margin-top:22px">
{GROUP_H}
<ol style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:6px">
<sc-for list="{{{{ g.items }}}}" as="l" hint-placeholder-count="10">
<sc-if value="{{{{ l.open }}}}" hint-placeholder-val="{{{{ true }}}}"><li><a href="{{{{ l.href }}}}" class="key" style="{ROW};min-height:50px;padding:6px 12px 6px 14px">
<span style="{num}">{{{{ l.n }}}}</span><span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ l.title }}}}</span>
<span style="flex:none;display:flex;align-items:center;gap:6px;font:500 14px/18px {FB};color:{{{{ l.fg }}}}"><sc-if value="{{{{ l.done }}}}" hint-placeholder-val="{{{{ true }}}}">{ICON_OK}</sc-if>{{{{ l.state }}}}</span></a></li></sc-if>
<sc-if value="{{{{ l.locked }}}}" hint-placeholder-val="{{{{ false }}}}"><li style="{OFF};min-height:50px;padding:6px 14px;color:{LOW}">
<span style="{num}">{{{{ l.n }}}}</span><span style="flex:1;min-width:0;font:600 17px/21px {FB}">{{{{ l.title }}}}</span><span style="flex:none;font:500 14px/18px {FB}">{{{{ l.state }}}}</span></li></sc-if>
</sc-for>
</ol>
</section>
</sc-for>
<section style="margin-top:28px">
<h2 style="margin:0 0 10px;font:700 21px/26px {FH}">Esperimenti liberi</h2>
<a href="#/banco" class="key" style="{ROW};padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">Banco libero</span>
<span style="font:400 15px/20px {FB};color:{MID}">Un ripiano vuoto e {len(TOOLS) - 1} pezzi da montare come vuoi: pile, lampadine, motorini, relè, strumenti di misura, una bobina col magnete.</span></span>{ICON_GO}</a>
<a href="#/banco/breadboard" class="key" style="{ROW};margin-top:6px;padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">Breadboard</span>
<span style="font:400 15px/20px {FB};color:{MID}">La basetta coi fori dove i pezzi si infilano senza saldare: impara a usarla passo passo, guardando le lamelle che ci sono sotto.</span></span>{ICON_GO}</a>
<a href="#/banco/pcb" class="key" style="{ROW};margin-top:6px;padding:11px 12px 12px 14px">
<span style="flex:1;min-width:0;display:flex;flex-direction:column;gap:3px"><span style="font:600 17px/21px {FB}">La tua scheda</span>
<span style="font:400 15px/20px {FB};color:{MID}">Progetta un PCB: disponi i pezzi, traccia le piste e fabbricalo in {len(FAB) - 1} passaggi, dal piano di massa al montaggio. Poi accendilo.</span></span>{ICON_GO}</a>
</section>
<section style="margin-top:28px">
<button type="button" onClick="{{{{ reset }}}}" class="key" style="{KEY};width:100%;min-height:48px;padding:0 14px;font:600 16px/20px {FB};color:{{{{ resetFg }}}}">{{{{ resetLabel }}}}</button>
<p style="margin:18px 0 0;text-align:center;font:400 14px/18px {FB};color:{LOW}">LearnOnVolt, versione {VERSION}</p>
</section>"""
    js = """(function () {
class Component extends DCLogic {
constructor(props) {
super(props);
this.state = { ask: false, n: 0 };
}
renderVals() {
LOV.tint('""" + GEDGE + """');
let all = 0, sum = 0;
const groups = LOV.data.map((l) => {
const far = LOV.far(l.id), done = LOV.done(l.id), avail = LOV.avail(l.id);
all += done; sum += l.total;
const items = l.titles.map((title, i) => { const n = i + 1, isDone = n <= done, cur = n === Math.max(far, 1) && !isDone, open = isDone || cur, soon = n > avail;
return { n, title, open, locked: !open, done: isDone, state: isDone ? 'fatta' : cur ? (far === 0 ? 'da iniziare' : 'in corso') : soon ? 'in arrivo' : 'più avanti', fg: isDone ? l.ink : '#F4F2EC',
href: l.id === 'elettricista' && n === 6 ? '#/elettricista/deviatore' : '#/' + l.id + '?lezione=' + n }; });
return { name: l.name, ink: l.ink, count: done + ' di ' + l.total + (done === 1 ? ' fatta' : ' fatte'), items };
});
const st = this.state;
return { groups, count: all === 1 ? '1 lezione su ' + sum : all + ' lezioni su ' + sum,
resetLabel: st.ask ? 'Tocca ancora per azzerare tutto' : 'Azzera i progressi', resetFg: st.ask ? '#FF9B85' : '#C6C8CC',
reset: () => { if (!st.ask) { const n = st.n + 1; this.setState({ ask: true, n }); setTimeout(() => { if (this.state.n === n) this.setState({ ask: false }); }, 4000); } else { LOV.reset(); this.setState({ ask: false, n: st.n + 1 }); } } };
}
}
LOV.logic['percorso'] = Component;
})();
"""
    return block('screen', 'percorso', listing('Percorso', 'count', content, 3), title='Percorso', edge=GEDGE), js


# ---------------------------------------------------------------------------
# LA PAGINA
# ---------------------------------------------------------------------------
CSS = """
html,body{height:100%;margin:0;background:#081F19;overflow:hidden;overscroll-behavior:none}
body{font-family:Barlow,Arial,sans-serif;color:#F4F2EC;-webkit-text-size-adjust:100%;text-size-adjust:100%;-webkit-tap-highlight-color:transparent;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
#frame{position:fixed;left:0;top:0;right:0;bottom:0;box-sizing:border-box;padding:env(safe-area-inset-top) env(safe-area-inset-right) env(safe-area-inset-bottom) env(safe-area-inset-left)}
#strip{position:fixed;left:0;right:0;bottom:0;height:env(safe-area-inset-bottom);background:rgba(17,19,23,.8)}
#area{position:relative;width:100%;height:100%;overflow:hidden}
#app{position:absolute;left:0;top:0;width:390px;height:844px;transform-origin:0 0;--k:1;--dy:0px}
.screen{position:absolute;left:0;top:0;width:100%;height:100%;outline:none;animation:in .22s ease both}
.screen>div{width:100%!important}
.listed>div>header,.listed .scroll,.listed>div>nav{padding-left:max(16px,calc(50% - 360px))!important;padding-right:max(16px,calc(50% - 360px))!important}
#app[data-mode=wide] .stage3d,#app[data-mode=wide] .pins,#app[data-mode=wide] .stage3d+div:not(.pins),#app[data-mode=wide] .pins+div{bottom:0!important}
#app[data-mode=wide] .staged section.glass{left:auto!important;right:16px!important;top:16px!important;bottom:16px!important;width:384px!important;height:auto!important;border-radius:22px!important;border:1px solid rgba(255,255,255,.16)!important;box-shadow:0 18px 50px rgba(0,0,0,.38)}
#app[data-mode=wide] .staged section.glass>nav{margin-top:auto!important}
#app[data-mode=wide] .staged section.glass>.go{margin-top:26px!important}
#app[data-mode=wide] .staged>div>header{right:416px!important}
#app[data-mode=wide] .staged>div>div[style*="left:16px;right:16px;top:68px"]{right:432px!important}
#app[data-mode=wide] .staged>div>[style*="right:14px;bottom:"]{right:430px!important;bottom:16px!important}
@keyframes in{from{opacity:0}}
a{color:#F4F2EC}
button{font:inherit;color:inherit}
a.key,button.key{cursor:pointer}
@media (hover:hover){a.key:hover,button.key:not([disabled]):hover{filter:brightness(1.12)}}
.key:active{transform:translateY(1px);filter:brightness(.9)}
.key[disabled]{cursor:default}
a:focus-visible,button:focus-visible{outline:3px solid #FFC918;outline-offset:2px}
.glass{-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}
.stage3d{touch-action:none;cursor:grab}
.stage3d:active{cursor:grabbing}
body[data-mode=wide] #strip{display:none}
.bench{--sh:394px}
.undo{position:absolute;left:16px;top:66px;display:flex;gap:8px}
#app[data-mode=wide] .undo{top:72px}
#app[data-rows="3"] .bench{--sh:447px}
.pal{flex:none;display:flex;gap:6px;margin-top:10px}
.pal .fix{flex:none;display:grid;grid-template-rows:48px 48px;gap:5px;width:56px}
.pal button>span{max-width:100%;overflow:hidden;white-space:nowrap}
.pal .f,#app[data-mode=wide] .pal .s{display:none}
#app[data-mode=wide] .pal .f{display:inline}
.pal .bay{flex:1;min-width:0;display:grid;grid-template-rows:48px 48px;grid-auto-columns:60px;gap:5px;overflow-x:auto;overflow-y:hidden;margin:0 -16px -2px 0;padding:0 16px 2px 6px;border-left:1px solid rgba(255,255,255,.14);touch-action:pan-x}
.pal .bay>button{grid-area:var(--p)}
#app[data-rows="3"] .pal .fix{grid-template-rows:1fr 1fr}
#app[data-rows="3"] .pal .bay{grid-template-rows:48px 48px 48px}
#app[data-rows="3"] .pal .bay>button{grid-area:var(--q)}
#app[data-mode=tall][data-rows="3"] .pal{--fs:clamp(10px,calc((var(--dw) - 136px) * .024),12px)}
#app[data-mode=tall][data-rows="3"] .pal .bay{grid-auto-columns:minmax(0,1fr)}
#app[data-mode=wide] .pal{flex:0 1 auto;min-height:0;flex-direction:column}
#app[data-mode=wide] .pal .fix{grid-template-rows:48px;grid-template-columns:1fr 1fr;width:auto}
#app[data-mode=wide] .pal .bay{flex:0 1 auto;min-height:48px;grid-template-rows:none;grid-auto-rows:48px;grid-template-columns:repeat(4,minmax(0,1fr));overflow-x:hidden;overflow-y:auto;margin:0;padding:0;border:0;touch-action:pan-y}
#app[data-mode=wide] .pal .bay>button{grid-area:auto}
#app[data-rows=lato] .pal{flex-direction:row}
#app[data-rows=lato] .pal .fix{grid-template-columns:none;grid-template-rows:repeat(2,minmax(48px,74px));width:56px}
#app[data-rows=lato] .pal .bay{flex:1 1 0;padding:0 0 0 6px;border-left:1px solid rgba(255,255,255,.14)}
#app[data-rows=lato] .pal .f{display:none}
#app[data-rows=lato] .pal .s{display:inline}
#app[data-mode=wide] .staged section.glass>.say{flex:1 0 188px!important}
#app[data-mode=phone] .bench h1{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);flex:none}
.duo{flex:none;display:flex;gap:3px}
.duo>a{flex:1 1 auto}
#app[data-mode=phone] .duo{flex:1;--tf:15px}
#app[data-mode=phone] .duo>a{padding:0 3px!important}
.bench header .wd:empty{display:none}
#app[data-mode=phone] .bench header .wd{display:none}
.fasi{flex:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px}
.kits{flex:1;min-height:0;overflow-y:auto;margin:6px -6px 0;display:flex;flex-direction:column;gap:2px}
.scelte{flex:none;display:flex;gap:8px;margin-top:10px}
.fetta{flex:none;margin-top:10px}
.pcb .pal .bay{margin-left:-16px;padding-left:16px;border-left:0}
#app .pcb{--sh:var(--s0)}
#app[data-rows="3"] .pcb.libera{--sh:calc(var(--s0) + 53px)}
.pins [data-at]{will-change:transform}
.scroll{-webkit-overflow-scrolling:touch;overscroll-behavior:contain;touch-action:pan-y;scrollbar-width:none}
.scroll::-webkit-scrollbar{display:none}
.flow{animation:flow 1.1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-21}}
[opacity="0"] .flow{animation:none}
.pop{animation:pop .7s cubic-bezier(.2,1.2,.3,1) both}
@keyframes pop{from{opacity:0;transform:translateY(-26px)}}
.pulse{animation:pulse 1.7s ease-out infinite}
@keyframes pulse{from{transform:scale(.6);opacity:.9}to{transform:scale(1.8);opacity:0}}
.fa{animation:fa .3s ease both}.fb{animation:fb .3s ease both}
@keyframes fa{from{opacity:0;transform:translateY(8px)}}
@keyframes fb{from{opacity:0;transform:translateY(8px)}}
.blink{animation:blink 1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion: reduce){.flow,.pop,.pulse,.fa,.fb,.blink,.screen{animation:none}.cam{transition:none!important}}
noscript p{position:fixed;left:0;right:0;top:40%;margin:0;padding:0 24px;text-align:center;font:500 18px/26px Barlow,Arial,sans-serif}
"""
DESC = 'Impara l’elettricità in tre laboratori 3D: i circuiti sul banco, l’impianto di casa e le schede elettroniche. Ogni lezione fa comparire un pezzo e te lo fa provare.'


def fonts_css():
    return brand.font_css(lambda pkg, w: f'fonts/{pkg}-{w}.woff2')


def page():
    lab_blocks, lab_logic, data = labs()
    dev_block, dev_logic = deviatore()
    home_block, home_logic = home()
    atl_block, atl_logic = atlante()
    per_block, per_logic = percorso()
    ban_block, ban_logic = banco_libero()
    pcb_block, pcb_logic = pcb_libera()
    bb_block, bb_logic = breadboard()
    runtime = open(os.path.join(HERE, 'appsrc', 'runtime.js')).read() + '\n' + open(os.path.join(HERE, 'appsrc', 'lov3d.js')).read() + '\n' + open(os.path.join(HERE, 'appsrc', 'parts3d.js')).read()
    import defs3d
    scenes3d = json.dumps(defs3d.defs(), ensure_ascii=False, separators=(',', ':'))
    boot = ("LOV.data = " + JS(data) + ";\nif (window.LOV3D) LOV3D.defs = " + scenes3d + ";\n" + NO3D + lab_logic + dev_logic + home_logic + atl_logic + per_logic + ban_logic + bb_logic + pcb_logic +
            "LOV.boot();\nif ('serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === '127.0.0.1' || location.hostname === 'localhost') && window.top === window) { window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); }); }\n")
    assert '</script' not in runtime + boot
    html = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="version" content="{VERSION}">
<title>LearnOnVolt</title>
<meta name="description" content="{DESC}">
<meta name="theme-color" content="#081F19">
<meta name="color-scheme" content="dark">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="icon" href="icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="LearnOnVolt">
<meta property="og:type" content="website">
<meta property="og:title" content="LearnOnVolt">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{SITE}">
<meta property="og:image" content="{SITE}anteprima.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="fonts/barlow-semi-condensed-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
<style>{fonts_css()}{CSS}</style>
</head>
<body>
<div id="strip"></div>
<div id="frame"><div id="area"><div id="app"></div></div></div>
<noscript><p>LearnOnVolt ha bisogno di JavaScript per funzionare: attivalo nel browser e ricarica la pagina.</p></noscript>
{lab_blocks}{dev_block}{home_block}{atl_block}{per_block}{ban_block}{bb_block}{pcb_block}<script src="vendor/three.min.js"></script>
<script>
{runtime}
{boot}</script>
</body>
</html>
"""
    return html


MANIFEST = {
    "name": "LearnOnVolt", "short_name": "LearnOnVolt", "description": DESC, "lang": "it", "dir": "ltr",
    "start_url": "./", "scope": "./", "id": "./", "display": "standalone", "orientation": "any",
    "background_color": "#081F19", "theme_color": "#081F19", "categories": ["education"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
SW = """// LearnOnVolt: prima la rete, così vedi sempre l'ultima versione; se manca la linea, l'ultima copia salvata.
const CACHE = 'learnonvolt';
const CORE = ['./', 'manifest.webmanifest', 'vendor/three.min.js', 'icons/icon-192.png', 'icons/icon.svg', @@FONTS@@];
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).catch(() => {})); });
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(req).then((res) => {
      if (res && res.ok && res.type === 'basic') { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {}); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || (req.mode === 'navigate' ? caches.match('./') : Response.error())))
  );
});
"""


def assets():
    os.makedirs(os.path.join(OUT, 'fonts'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'icons'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'vendor'), exist_ok=True)
    for f in ('three.min.js', 'three.LICENSE.txt'):      # dalla cartella dei sorgenti, se c'è; altrimenti resta quella già al suo posto
        if os.path.exists(os.path.join(HERE, 'vendor', f)) and os.path.abspath(os.path.join(HERE, 'vendor')) != os.path.abspath(os.path.join(OUT, 'vendor')):
            shutil.copyfile(os.path.join(HERE, 'vendor', f), os.path.join(OUT, 'vendor', f))
        assert os.path.exists(os.path.join(OUT, 'vendor', f)), 'manca ' + f
    for fam, pkg, w in brand.FACES:      # dai pacchetti, se ci sono; altrimenti restano quelli già nella cartella
        src = f'{brand.FD}{pkg}/files/{pkg}-latin-{w}-normal.woff2'
        dst = os.path.join(OUT, 'fonts', f'{pkg}-{w}.woff2')
        if os.path.exists(src):
            shutil.copyfile(src, dst)
        assert os.path.exists(dst), 'manca il carattere ' + dst
    if os.path.exists(f'{brand.FD}barlow/LICENSE'):
        shutil.copyfile(f'{brand.FD}barlow/LICENSE', os.path.join(OUT, 'fonts', 'LICENSE.txt'))
    brand.FONTS = os.path.join(OUT, 'fonts')
    open(os.path.join(OUT, 'icons', 'icon.svg'), 'w').write(LG.icon('round'))
    open(os.path.join(OUT, 'manifest.webmanifest'), 'w').write(json.dumps(MANIFEST, ensure_ascii=False, indent=2) + '\n')
    open(os.path.join(OUT, 'sw.js'), 'w').write(SW.replace('@@FONTS@@', ', '.join(f"'fonts/{pkg}-{w}.woff2'" for _, pkg, w in brand.FACES)))
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')


def preview_html():
    """L'immagine che accompagna il link dell'app: 1200 x 630."""
    scene_svg = B.still(S.banco, B.banco_vals(4), 1200, 630, 'pv', 'Il banco con pila, lampadina e LED accesi', (640, 60, 520, 510))
    w = B.WORLD['mat']
    chip = lambda t, ink: (f'<span style="display:inline-flex;align-items:center;gap:10px;height:54px;padding:0 20px 0 16px;border-radius:14px;border:1px solid rgba(255,255,255,.14);'
                           f'background:linear-gradient(180deg,#30343B,#23262C);box-shadow:inset 0 1px 0 rgba(255,255,255,.1),0 3px 0 rgba(0,0,0,.55);font:600 26px/30px {brand.FH};color:#F4F2EC">'
                           f'<span style="width:11px;height:11px;border-radius:50%;background:{ink};box-shadow:0 0 8px {ink}"></span>{t}</span>')
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><style>{brand.font_css()}body{{margin:0}}</style></head><body>
<div style="position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(70% 90% at 72% 46%,#17604F 0%,#0D362C 56%,#081F19 100%);font-family:{brand.FB};color:#F4F2EC">
<div style="position:absolute;left:0;top:0;width:1200px;height:630px">{scene_svg}</div>
<div style="position:absolute;left:0;top:0;right:0;bottom:0;background:radial-gradient(60% 80% at 75% 48%,rgba(8,31,25,0) 55%,rgba(8,31,25,.9) 100%),linear-gradient(90deg,#081F19 0%,rgba(8,31,25,.9) 38%,rgba(8,31,25,0) 62%)"></div>
<div style="position:absolute;left:72px;top:132px;width:600px;display:flex;flex-direction:column;gap:34px">
<div style="display:flex;align-items:center;gap:26px"><div style="width:132px;height:132px;flex:none;filter:drop-shadow(0 12px 16px rgba(0,0,0,.45))">{LG.icon('round', 'pv')}</div>
<div style="font-size:78px;line-height:1">{brand.wordmark()}</div></div>
<p style="margin:0;font:500 40px/48px {brand.FH};color:#F4F2EC">Impara l’elettricità<br>in tre laboratori 3D</p>
<div style="display:flex;gap:14px;flex-wrap:wrap">{chip('Circuiti', '#B9E86B')}{chip('Elettricista', '#A9D2FF')}{chip('Schede e PCB', '#CDB2FF')}</div>
</div></div></body></html>"""


def images():
    import asyncio
    ic = os.path.join(OUT, 'icons')
    page_of = lambda svg_txt: f'<!doctype html><html><head><style>html,body{{margin:0;background:transparent}}svg{{display:block;width:100vw;height:100vh}}</style></head><body>{svg_txt}</body></html>'
    jobs = [(page_of(LG.icon('round', 'a')), 'icon-192.png', 192, True), (page_of(LG.icon('round', 'b')), 'icon-512.png', 512, True),
            (page_of(LG.icon('maskable', 'c')), 'icon-maskable-512.png', 512, False), (page_of(LG.icon('square', 'd')), 'apple-touch-icon.png', 180, False),
            (page_of(LG.icon('round', 'e')), 'favicon-32.png', 32, True)]

    async def run():
        for html, name, size, clear in jobs:
            await brand.shoot(html, os.path.join(ic, name), size, size, omit_bg=clear)
        await brand.shoot(preview_html(), os.path.join(OUT, 'anteprima.jpg'), 1200, 630, jpeg=88)
    asyncio.run(run())


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    assets()
    if os.path.exists(os.path.join(OUT, 'banco.html')):      # la pagina della prima versione non fa più parte dell'app
        os.remove(os.path.join(OUT, 'banco.html'))
    if '--senza-immagini' not in sys.argv:
        images()
    html = page()
    open(os.path.join(OUT, 'index.html'), 'w').write(html)
    print('index.html', len(html))
