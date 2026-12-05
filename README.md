# Offerte Tech & Maker

Canale Telegram + sito statico di offerte (hardware, giochi PC/Xbox, programmazione, elettronica, fai da te, domotica, NAS).
Gira gratis su GitHub Actions e il sito è su GitHub Pages.

## Come funziona
- **Radar:** ogni giorno legge i feed di HDblog, SpazioGames e Tom's Hardware, tiene solo i titoli che parlano di offerte nelle tue nicchie e li pubblica con link alla fonte (nessun guadagno, ma tiene vivo il canale).
- **Prodotti Amazon:** aggiungi una riga a `deals.csv` (ASIN, nicchia, titolo, nota). Il link affiliato con il tuo tag viene creato da solo e pubblicato subito. **Qui nasce il guadagno.**
- Ogni offerta pubblicata finisce anche nel sito (`docs/index.html`).

## Configurazione (una volta sola)
1. Crea un repository GitHub e carica questa cartella.
2. **Telegram:** su @BotFather crea un bot (`/newbot`) e copia il token. Crea un canale pubblico e aggiungi il bot come amministratore.
3. Su GitHub: Settings → Secrets and variables → Actions → aggiungi:
   - `TELEGRAM_TOKEN` (token del bot)
   - `TELEGRAM_CHAT` (es. `@nomecanale`)
   - `AMAZON_TAG` (il tuo tag, es. `nome-21`)
4. Settings → Pages → Deploy from a branch → `main` / cartella `/docs`.
5. In `config.json` sostituisci `telegram_channel_url` con il link del tuo canale.
6. Scheda Actions → "Offerte giornaliere" → Run workflow per il primo test.

## Aggiungere un prodotto Amazon
Apri `deals.csv` da GitHub (anche da telefono) e aggiungi una riga:

    asin,niche,title,note
    B0XXXXXXXX,nas,SSD esterno 1TB,Minimo storico del mese

L'ASIN è il codice di 10 caratteri nell'indirizzo Amazon (`/dp/B0XXXXXXXX`).
Niche valide: hardware, gaming, programmazione, fai-da-te, maker, domotica, nas.
Non scrivere prezzi nella nota: le regole Amazon permettono di mostrarli solo se presi dalla loro API.

## Regole Amazon da ricordare
- Servono 3 vendite idonee entro 180 giorni dall'iscrizione, altrimenti l'account viene chiuso.
- Il sito e i post devono dichiarare l'affiliazione (già inserito).
- Dopo le prime 3 vendite si potrà chiedere l'accesso all'API Amazon e automatizzare anche i prodotti.
