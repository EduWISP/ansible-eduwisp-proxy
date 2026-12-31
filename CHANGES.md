# Changelog — ansible-eduwisp-proxy

## Non rilasciato / Unreleased

- Dashboard: azioni «riavvia» e «registri» (agente versione 2). / *Dashboard: reboot and logs actions.*
- Irrobustimento (Lynis): assemblatore solo per root (HRDN-7222), maschera 027 (AUTH-9328), AIDE con impronte SHA-512 (FINT-4350/4402). Il driver delle chiavette USB resta attivo, come richiesto. / *Hardening for Lynis; USB storage stays enabled.*

- Dashboard, scheda «Gestione»: agente `eduwisp-gestione` e chiavi `gestione-proxy` (proxy) e `gestione-certificato` (scuola e famiglia), legate al solo comando della loro funzione. / *Dashboard “Management” tab: new agent and keys.*
- Irrobustimento come sui server applicativi (Lynis): moduli del kernel non usati spenti, parametri del kernel, pacchetti di controllo (debsums, rkhunter, acct, sysstat, passwdqc), password più costose, permessi di cron, avviso legale, SSH più stretto (MaxSessions 2, LogLevel VERBOSE), audit. / *Hardening aligned with the application servers.*

- **La console diventa la «dashboard dei server»**, anche nei nomi tecnici: variabili `eduwisp_dashboard_*`, file `dashboard_agente.yml`, cartella degli agenti `/var/lib/eduwisp-dashboard`. / *The console becomes the server dashboard, technical names included.*

- Console: tolte dai server tutte le chiavi della console che non sono quelle attuali, anche dopo una reinstallazione allo stesso indirizzo.

- Console (ADR-0044): quando la console cambia indirizzo, le sue vecchie chiavi vengono tolte dai server.

- Console, passo 3: agente `eduwisp-reinstalla`, chiave pubblica dei rilasci e chiave «reinstalla». / *Console step 3.*
- Console dei server, passo 2 (ADR-0044): agente `eduwisp-azione`, unità `eduwisp-console-aggiorna.service` e chiavi delle azioni (`eduwisp_console_chiavi_azioni`), ognuna legata alla sua sola azione e installata solo se l'azione ha senso su questo server. / *Console step 2: per-action forced-command keys.*
- Agente di stato per la console dei server (ADR-0044): `/usr/local/sbin/eduwisp-stato`, e, se impostate `eduwisp_console_chiave_stato` e `eduwisp_console_indirizzo`, la chiave della console in `authorized_keys` di root legata al solo comando di stato e al solo indirizzo della console. / *Console status agent with a forced-command key.*
- Collezioni Ansible prese dai repository git ufficiali con la versione fissata, non più da Ansible Galaxy (che a volte non risponde). / *Collections from their git repositories, pinned.*

- **IPv6 statico** facoltativo (`eduwisp_rp_ipv6`): scrive indirizzo e gateway in `/etc/network/interfaces` e toglie l'IPv6 automatico dalle altre schede. Non aggiunge doppioni se c'è già e non riavvia la rete (vale dal prossimo avvio). Di default la rete non si tocca. / *Optional static IPv6; never restarts the network.*
- Firewall: il file nftables ricrea solo la propria tabella (`inet filter`) invece di `flush ruleset`, che a ogni ricarica cancellava anche le tabelle dei bouncer CrowdSec e di fail2ban, lasciandoli senza regole fino al loro riavvio. Il firewall notificava ancora l'handler del bouncer col vecchio nome (errore a ogni cambio di regole): corretto. Le chiavi dei bouncer non compaiono più nei cicli (in caso di errore Ansible stampa la voce intera). Controllo dei nomi delle LAPI (unici, `[a-z0-9-]`) e metriche Prometheus dei bouncer spente (stessa porta in ogni istanza). / *Firewall: reload only replaces its own table, so CrowdSec and fail2ban tables survive; LAPI names validated; bouncer metrics off.*
- CrowdSec (ADR-0037): il bouncer di bordo applica le decisioni di **più LAPI** — una istanza di `crowdsec-firewall-bouncer` per app server, ciascuna con la propria tabella nftables — così il blocco al bordo è l'unione delle minacce viste da tutti. Nuova variabile `eduwisp_rp_crowdsec_lapis` (retrocompatibile con le vecchie `_lapi_url`/`_bouncer_key`). / *CrowdSec (ADR-0037): the edge bouncer now enforces decisions from multiple LAPIs — one bouncer instance per app server, each with its own nftables table.*
- CrowdSec: il bouncer si configura e parte solo quando l'indirizzo della LAPI e la chiave sono noti; altrimenti resta installato ma fermo e disabilitato, con un avviso. Prima partiva con `api_url` vuoto e andava in crash-loop. Emerso dal reset da ISO v1.0.10. / *CrowdSec: the bouncer starts only when the LAPI URL and key are set; otherwise installed but stopped, avoiding a crash-loop.*
- Fonte unica dei siti in `/etc/eduwisp-proxy/sites.json` e un solo generatore (`eduwisp-proxy-gen`) che produce gli spezzoni nginx (mappa SNI, upstream, redirect). Lo usano sia Ansible sia il pannello di gestione, così la configurazione non diverge. / *Single source of truth for sites + one generator shared by Ansible and the panel.*
- Prototipo (ADR-0030): nginx con TLS passante e smistamento per nome, protocollo PROXY, nessun registro degli accessi, nftables, SSH, fail2ban, Monit. / *Prototype: TLS passthrough by SNI, PROXY protocol, no access log.*
- Niente Tang sul proxy, che è esposto a Internet: il ruolo lo toglie, con le sue chiavi, dove era stato installato. / *No Tang on the Internet-facing proxy; removed where previously installed.*
