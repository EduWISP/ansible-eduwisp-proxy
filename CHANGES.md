# Changelog — ansible-eduwisp-proxy

## Non rilasciato / Unreleased

- CrowdSec (ADR-0037): il bouncer di bordo applica le decisioni di **più LAPI** — una istanza di `crowdsec-firewall-bouncer` per app server, ciascuna con la propria tabella nftables — così il blocco al bordo è l'unione delle minacce viste da tutti. Nuova variabile `eduwisp_rp_crowdsec_lapis` (retrocompatibile con le vecchie `_lapi_url`/`_bouncer_key`). / *CrowdSec (ADR-0037): the edge bouncer now enforces decisions from multiple LAPIs — one bouncer instance per app server, each with its own nftables table.*
- CrowdSec: il bouncer si configura e parte solo quando l'indirizzo della LAPI e la chiave sono noti; altrimenti resta installato ma fermo e disabilitato, con un avviso. Prima partiva con `api_url` vuoto e andava in crash-loop. Emerso dal reset da ISO v1.0.10. / *CrowdSec: the bouncer starts only when the LAPI URL and key are set; otherwise installed but stopped, avoiding a crash-loop.*
- Fonte unica dei siti in `/etc/eduwisp-proxy/sites.json` e un solo generatore (`eduwisp-proxy-gen`) che produce gli spezzoni nginx (mappa SNI, upstream, redirect). Lo usano sia Ansible sia il pannello di gestione, così la configurazione non diverge. / *Single source of truth for sites + one generator shared by Ansible and the panel.*
- Prototipo (ADR-0030): nginx con TLS passante e smistamento per nome, protocollo PROXY, nessun registro degli accessi, nftables, SSH, fail2ban, Monit. / *Prototype: TLS passthrough by SNI, PROXY protocol, no access log.*
- Niente Tang sul proxy, che è esposto a Internet: il ruolo lo toglie, con le sue chiavi, dove era stato installato. / *No Tang on the Internet-facing proxy; removed where previously installed.*
