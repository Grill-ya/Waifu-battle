# Amami.net — Waifu Battle Platform

Amami.net è una piattaforma web dedicata agli appassionati di anime e cultura giapponese, dove gli utenti possono registrarsi, votare le proprie waifu preferite e decretare la migliore waifu della stagione o di una categoria attraverso tornei a eliminazione diretta.

---

## Cosa puoi fare

- Registrarti con email e password, con verifica via codice a 6 cifre
- Votare nelle battle attive tra due waifu
- Commentare sotto ogni battle, condividendo le tue opinioni con la community
- Visualizzare il bracket del torneo in tempo reale
- Personalizzare il tuo profilo con avatar e nickname

---

## Sicurezza e affidabilità

La piattaforma è costruita con un approccio security-first su più livelli:

**Autenticazione**
- Le password sono hashate con `bcrypt` prima di essere salvate — nessuna password in chiaro nel database
- La verifica dell'account avviene tramite codice OTP inviato via email, impedendo registrazioni false
- Le sessioni sono gestite con token HMAC-SHA256 firmati, memorizzati in cookie sicuri
- Timeout automatico della sessione per inattività (escluso admin)

**Gestione utenti**
- Separazione netta tra client Supabase pubblico e `service_role` admin — le operazioni privilegiate usano solo il client admin lato server
- Validazione email e password con requisiti minimi (lunghezza, numeri, simboli) prima di qualsiasi operazione
- Consenso esplicito alla privacy (GDPR) richiesto in fase di registrazione
- Possibilità di eliminare il proprio account con conferma password

**Dati e storage**
- Immagini normalizzate e convertite in WebP prima dell'upload per ridurre superficie d'attacco e ottimizzare le performance
- Accesso al database protetto da Row Level Security (RLS) di Supabase
- Chiavi sensibili gestite tramite `st.secrets` e variabili d'ambiente, mai hardcoded nel codice

---

## Funzionalità Admin

Gli amministratori hanno accesso a un pannello dedicato per:

- Creare nuove waifu con scheda completa (nome, serie, altezza, peso, misure, doppiatrice, personalità, curiosità, birthday, immagine)
- Creare e avviare tornei selezionando le waifu partecipanti
- Terminare manualmente una battaglia in corso
- Modificare ed eliminare waifu esistenti

Il sistema di torneo è gestito da un engine dedicato (`tournament_engine.py`) che gestisce automaticamente i round, i bye e l'avanzamento del bracket.

---

## Commenti alle Battle

Ogni battle attiva ha una sezione commenti dove gli utenti possono esprimere le proprie opinioni sulle waifu in gara. I commenti mostrano il profilo dell'autore (avatar e nickname). Sono permanenti per tutta la durata della battle e vengono eliminati automaticamente al termine dello scontro.

---

## Stack tecnico

| Layer | Tecnologia |
|---|---|
| Frontend / App | [Streamlit](https://streamlit.io/) |
| Database & Auth | [Supabase](https://supabase.com/) (PostgreSQL + Storage) |
| Hashing password | `bcrypt` |
| Sessioni | HMAC-SHA256 + cookie |
| Email OTP | SMTP via `smtplib` |
| Immagini | `Pillow` (resize + WebP) |

---

## Avvio locale

```bash
# 1. Installa le dipendenze
pip install -r requirements.txt

# 2. Configura i secrets in .streamlit/secrets.toml
# (vedi .streamlit/secrets.toml per la struttura)

# 3. Avvia l'app
streamlit run app.py
```

Oppure usa `avvia_app.bat` su Windows.

---

## Schema database

Lo schema completo è in `supabase_waifu_tables.sql`. Le tabelle principali sono:

- `utenti` — account utenti con hash password e stato verifica
- `waifus` — schede delle waifu
- `tournaments` — tornei con stato e round corrente
- `battles` — scontri singoli con timer e vincitore
- `votes` — voti per battaglia (uno per utente, aggiornabile)
- `battle_comments` — commenti per battaglia, eliminati al termine dello scontro
