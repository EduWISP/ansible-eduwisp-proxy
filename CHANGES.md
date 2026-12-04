# Changelog — ansible-eduwisp-proxy

## Non rilasciato / Unreleased

- Prototipo (ADR-0030): nginx con TLS passante e smistamento per nome, protocollo PROXY, nessun registro degli accessi, nftables, SSH, fail2ban, Monit. / *Prototype: TLS passthrough by SNI, PROXY protocol, no access log.*
- Niente Tang sul proxy, che è esposto a Internet: il ruolo lo toglie, con le sue chiavi, dove era stato installato. / *No Tang on the Internet-facing proxy; removed where previously installed.*
