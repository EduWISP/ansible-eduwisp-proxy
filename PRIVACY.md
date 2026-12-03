# Privacy — ansible-eduwisp-proxy

Il proxy inoltra connessioni cifrate e **non può leggerne il contenuto**. Vede l'indirizzo IP di chi si collega e il nome del sito, ma **non li registra**.

| Dato | Dove | Finalità | Conservazione | Chi vi accede |
|---|---|---|---|---|
| Indirizzo IP e nome del sito | Memoria | Inoltro e limite di connessioni | Durata della connessione | Nessuno |
| Accessi SSH | journald | Sicurezza | 30 giorni | Amministratori di sistema |

🇬🇧 *Forwards encrypted connections without decrypting or logging them. SSH logs kept 30 days.*
