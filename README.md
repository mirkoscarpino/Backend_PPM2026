# Progetto Back-end PPM 2026 - API Sondaggi

**Studente:** Scarpino Mirko
**Tipo di progetto:** REST API
**Framework:** Django + Django REST Framework

## URL di Deploy
https://scarpinomirko.pythonanywhere.com/

## Descrizione
Ho scelto la traccia "Polling Application API" perché mi sembrava un buon compromesso tra complessità del modello dati e superficie di endpoint da esporre. L'idea di base è semplice: un utente crea un sondaggio con delle opzioni di risposta, altri utenti votano, e chiunque (anche senza account) può vedere i risultati con le percentuali calcolate.

Gli utenti non autenticati possono solo leggere: lista sondaggi e risultati. Chi si registra e fa login può creare sondaggi, votare e gestire il proprio profilo. Chi ha creato un sondaggio ha permessi in più su quel sondaggio specifico (modifica, cancellazione, aggiunta di nuove opzioni) — ma solo su quello, non su quelli degli altri.

## Ruoli e Permessi
* **Anonimo (non autenticato):** sola lettura — lista sondaggi e risultati.
* **Autenticato:** può creare sondaggi, votare (una volta sola per sondaggio) e modificare la propria bio nel profilo.
* **Autore del sondaggio:** oltre ai permessi base, può modificare il titolo, aggiungere nuove opzioni ed eliminare i sondaggi che ha creato lui. Se prova a farlo su un sondaggio di qualcun altro, l'API risponde con un 403.
* **Admin:** accesso completo a tutto tramite il pannello di amministrazione Django (`/admin/`).

Il controllo dei permessi è implementato nelle view, non solo scritto qui: `perform_update` e `perform_destroy` in `PollDetailView` bloccano chi non è l'autore, e `ChoiceCreateView` fa lo stesso controllo prima di aggiungere una scelta.

## Installazione locale
```
git clone https://github.com/mirkoscarpino/Backend_PPM2026.git
cd Backend_PPM2026
python -m venv .venv
.venv\Scripts\activate      # su Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Il repository include già un `db.sqlite3` popolato con dati demo, quindi non serve creare utenti o sondaggi da zero per provare l'API — basta avviare il server.

## Account Demo
* **Admin (Superuser):** `scarpmirko` / `Mirko2875`
* **Utente standard:** `user_demo` / `user1234`

## Tabella degli Endpoint

| Metodo | URL | Auth | Ruolo | Request Body | Esempio di risposta | Descrizione |
|---|---|---|---|---|---|---|
| GET | `/api/polls/` | No | Tutti | — | `{"count": 4, "results": [{"id": 1, "title": "...", "choices": [...]}]}` | Lista dei sondaggi (paginata, supporta `?search=`) |
| POST | `/api/polls/` | Sì | Autenticato | `{"title": "Miglior linguaggio?"}` | `{"id": 4, "title": "Miglior linguaggio?", "is_active": true}` | Crea un sondaggio; l'utente loggato diventa l'autore |
| GET | `/api/polls/<id>/` | No | Tutti | — | `{"id": 1, "title": "...", "choices": [...]}` | Dettaglio di un sondaggio |
| PUT / PATCH | `/api/polls/<id>/` | Sì | Autore | `{"title": "Titolo modificato"}` | `{"id": 1, "title": "Titolo modificato"}` | Modifica un sondaggio (solo l'autore) |
| DELETE | `/api/polls/<id>/` | Sì | Autore | — | `204 No Content` | Elimina un sondaggio (solo l'autore) |
| GET | `/api/polls/<id>/results/` | No | Tutti | — | `{"choices": [{"choice_text": "A", "votes": 10, "percentage": 100.0}]}` | Risultati con percentuali calcolate |
| POST | `/api/polls/<id>/choices/` | Sì | Autore | `{"choice_text": "Python"}` | `{"id": 5, "choice_text": "Python", "votes": 0}` | Aggiunge un'opzione (solo l'autore) |
| POST | `/api/polls/<id>/choices/<id_choice>/vote/` | Sì | Autenticato | — | `{"message": "Voto registrato con successo!"}` | Registra un voto; blocca doppio voto e sondaggi chiusi |
| GET / PUT | `/api/users/profile/me/` | Sì | Autenticato | `{"bio": "..."}` | `{"id": 1, "username": "...", "bio": "..."}` | Legge/modifica la propria bio |
| POST | `/api/token/` | No | Tutti | `{"username": "...", "password": "..."}` | `{"refresh": "...", "access": "..."}` | Ottiene il token JWT |
| POST | `/api/token/refresh/` | No | Tutti | `{"refresh": "..."}` | `{"access": "..."}` | Rinnova il token di accesso |

### Nota sul voto
L'endpoint di voto è avvolto in una transazione atomica (`transaction.atomic`): la registrazione del voto (`UserVote`, con un `UniqueConstraint` su utente+sondaggio) e l'incremento del contatore (con `F('votes') + 1`, non una semplice lettura+scrittura) avvengono insieme. Se due richieste arrivano nello stesso istante per lo stesso utente, la seconda fallisce sul vincolo di unicità e riceve un 403 invece di contare un voto doppio.

## Test Workflow (HTTPie)

Per i test uso [HTTPie](https://httpie.io/), accettato dal prof come client minimale per testare la REST API.

**Base URL locale:** `http://127.0.0.1:8000`
**Base URL di produzione:** `https://scarpinomirko.pythonanywhere.com`

*(Comandi scritti con l'indirizzo locale; per testare online basta sostituire l'host.)*

**1. Endpoint pubblico**
```
http GET http://127.0.0.1:8000/api/polls/?search=Serie
```

**2. Login**
```
http POST http://127.0.0.1:8000/api/token/ username=user_demo password=user1234
```
Il campo `access` della risposta va usato come `<TOKEN>` nei comandi successivi.

**3. Creazione ed aggiornamento dati (autenticato)**
```
http POST http://127.0.0.1:8000/api/polls/ title="Sondaggio di prova" "Authorization: Bearer <TOKEN>"
```
Nel db demo ci sono già 4 sondaggi, quindi il nuovo esce con `id=5` (l'ho verificato io stesso lanciando il comando). Uso quell'id nei comandi successivi.

```
http PUT http://127.0.0.1:8000/api/polls/5/ title="Sondaggio aggiornato" "Authorization: Bearer <TOKEN>"

http POST http://127.0.0.1:8000/api/polls/5/choices/ choice_text="Opzione di prova" "Authorization: Bearer <TOKEN>"
```
Stesso discorso per la choice: nel db ce n'erano già 13, quindi la nuova ha `id=14`.

```
http POST http://127.0.0.1:8000/api/polls/5/choices/14/vote/ "Authorization: Bearer <TOKEN>"
```
Rilanciando lo stesso comando una seconda volta ottengo un `403 Forbidden` con `"Hai già votato in questo sondaggio."` — provato di persona.

**4. Cancellazione dei propri dati**
```
http DELETE http://127.0.0.1:8000/api/polls/5/ "Authorization: Bearer <TOKEN>"
```
`user_demo` cancella il sondaggio che ha creato lui stesso al passo 3: `204 No Content`, tutto ok.

**5. Azione vietata (permessi a livello di oggetto)**
```
http DELETE http://127.0.0.1:8000/api/polls/1/ "Authorization: Bearer <TOKEN>"
```
Il sondaggio con `id=1` appartiene all'admin, quindi `user_demo` prende un `403 Forbidden` — provato dal vivo, i permessi funzionano davvero e non solo nella documentazione.

## Struttura del progetto
Il progetto è diviso in due app Django separate:
- `polls/` — modelli `Poll`, `Choice`, `UserVote` e tutta la logica di sondaggi/voti
- `users/` — modello `Profile`  e relativo endpoint

Le migrazioni di entrambe le app sono incluse nel repository, così il database è ricostruibile da zero con `python manage.py migrate`.