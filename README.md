# Progetto Back-end PPM 2026 - API Sondaggi

**Studente:** Scarpino Mirko

## URL di Deploy
Il progetto è online e testabile a questo indirizzo: [INSERISCI LINK PYTHONANYWHERE]

## Descrizione
Progetto per l'esame di Back-end PPM (scelta: REST API). L'applicazione permette di gestire dei sondaggi. Gli utenti non autenticati possono leggere la lista dei sondaggi e i risultati. Gli utenti registrati possono creare nuovi sondaggi, modificarli o eliminarli (solo se ne sono gli autori) e votare le varie opzioni.

## Ruoli e Permessi
* **Utente Non Autenticato (Anonimo):** Può visualizzare la lista dei sondaggi e i risultati (sola lettura).
* **Utente Autenticato:** Può creare nuovi sondaggi, votare e leggere/modificare la propria bio nel profilo.
* **Autore del Sondaggio:** Oltre ai permessi base, può modificare il titolo, aggiungere nuove opzioni (choices) ed eliminare esclusivamente i sondaggi che ha creato.
* **Admin:** Ha accesso completo a tutte le risorse tramite il pannello di amministrazione Django.

## Account Demo
Come richiesto dalle specifiche, il database SQLite è già popolato. Ecco gli account per i test:
* **Admin (Superuser):** username: `scarpmirko` | password: `Mirko2875`
* **Utente standard:** username: `user_demo` | password: `user1234`

## Tabella degli Endpoint 

| Metodo | URL | Auth | Ruolo | Request Body | Response Example | Descrizione |
|---|---|---|---|---|---|---|
| **GET** | `/api/polls/` | Nessuna | Tutti | N/A | `[{"id": 1, "title": "...", "choices": [...]}]` | Restituisce la lista di tutti i sondaggi. |
| **POST** | `/api/polls/` | Sì | Autenticato | `{"title": "Miglior linguaggio?"}` | `{"id": 4, "title": "Miglior linguaggio?", "is_active": true}` | Crea un nuovo sondaggio. |
| **GET** | `/api/polls/<id>/` | Nessuna | Tutti | N/A | `{"id": 1, "title": "...", "choices": [...]}` | Dettaglio di un singolo sondaggio. |
| **PUT** | `/api/polls/<id>/` | Sì | Autore | `{"title": "Titolo modificato"}` | `{"id": 1, "title": "Titolo modificato"}` | Modifica un sondaggio esistente. |
| **DELETE**| `/api/polls/<id>/` | Sì | Autore | N/A | `204 No Content` | Elimina un sondaggio. |
| **GET** | `/api/polls/<id>/results/`| Nessuna | Tutti | N/A | `[{"choice_text": "A", "votes": 10, "percentage": 100.0}]` | Visualizza i risultati calcolati. |
| **POST** | `/api/polls/<id>/choices/`| Sì | Autore | `{"choice_text": "Python"}` | `{"id": 5, "choice_text": "Python", "votes": 0}` | Aggiunge un'opzione al sondaggio. |
| **POST** | `/api/polls/<id>/choices/<id_choice>/vote/`| Sì | Autenticato | N/A | `{"message": "Voto registrato con successo!"}` | Registra un voto atomico. |
| **POST** | `/api/token/` | Nessuna | Tutti | `{"username": "...", "password": "..."}` | `{"refresh": "...", "access": "..."}` | Ottiene il token JWT. |

---

## Test Workflow (HTTPie)

Per testare l'API da terminale è necessario installare **HTTPie**.
**Link di installazione:** [https://httpie.io/](https://httpie.io/)

**Base URL locale:** `http://127.0.0.1:8000`
**Base URL di produzione:** `https://[INSERISCI-TUO-USERNAME].pythonanywhere.com`

*(Nei seguenti comandi viene utilizzato l'indirizzo locale. Per testare in produzione, sostituire l'URL di base).*

**1. Call public endpoint**
Lettura della lista dei sondaggi:
`http GET http://127.0.0.1:8000/api/polls/?search=Serie`

**2. Login Command**
Richiesta del token JWT per l'utente demo:
`http POST http://127.0.0.1:8000/api/token/ username=user_demo password=user1234`

*(Nei comandi successivi, sostituire `<TOKEN>` con il valore "access" restituito da questa chiamata per l'utilizzo del token).*

**3. Call authenticated endpoint (create & update data)**
Creazione di un nuovo sondaggio protetto da token:
`http POST http://127.0.0.1:8000/api/polls/ title="Sondaggio di prova" "Authorization: Bearer <TOKEN>"`

Aggiunta di un'opzione al sondaggio appena creato:
`http POST http://127.0.0.1:8000/api/polls/4/choices/ choice_text="Opzione di prova" "Authorization: Bearer <TOKEN>"`

Votazione per l'opzione creata:
`http POST http://127.0.0.1:8000/api/polls/4/choices/1/vote/ "Authorization: Bearer <TOKEN>"`

**4. Test forbidden action**
Test dei permessi a livello di oggetto (solo l'autore può cancellare):
`http DELETE http://127.0.0.1:8000/api/polls/1/ "Authorization: Bearer <TOKEN>"`