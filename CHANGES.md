# Changelog — ansible-eduwisp-proxy

## Non rilasciato / Unreleased

- Fonte unica dei siti in `/etc/eduwisp-proxy/sites.json` e un solo generatore (`eduwisp-proxy-gen`) che produce gli spezzoni nginx (mappa SNI, upstream, redirect). Lo usano sia Ansible sia il pannello di gestione, così la configurazione non diverge. / *Single source of truth for sites + one generator shared by Ansible and the panel.*
- Prototipo (ADR-0030): nginx con TLS passante e smistamento per nome, protocollo PROXY, nessun registro degli accessi, nftables, SSH, fail2ban, Monit. / *Prototype: TLS passthrough by SNI, PROXY protocol, no access log.*
- Niente Tang sul proxy, che è esposto a Internet: il ruolo lo toglie, con le sue chiavi, dove era stato installato. / *No Tang on the Internet-facing proxy; removed where previously installed.*
