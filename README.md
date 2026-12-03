<p align="center"><img src="https://raw.githubusercontent.com/EduWISP/.github/main/branding/eduwisp-mark.svg" alt="EduWISP" height="72"></p>

# ansible-eduwisp-proxy

**Reverse proxy** · *Reverse proxy*

Ruolo Ansible per un container o una VM con **Debian 13** che pubblica più server EduWISP (scuola, famiglia) dietro **un solo indirizzo IP pubblico** (ADR-0030).

> 🧪 **Stato: prototipo.** In funzione davanti alla demo e al server famiglia di prova (**solo dati fittizi**), in un container Proxmox non privilegiato. Non è pronto per la produzione.

🇬🇧 *Ansible role for a Debian 13 container or VM publishing several EduWISP servers behind one public IP address. TLS passthrough by server name (SNI): the proxy never decrypts traffic and keeps no access log. **Status: prototype**, running in front of the demo and the test family server (**fictitious data only**). Not production-ready.*

## Cosa fa / What it does

| Area | Dettagli |
|---|---|
| HTTPS | nginx legge solo il **nome del sito** e inoltra la connessione cifrata al server giusto. **Nessun certificato sul proxy**, che non può leggere i dati |
| Indirizzo vero | Passato al server con il protocollo PROXY, per i limiti sui tentativi |
| Nomi sconosciuti | Connessione chiusa |
| Porta 80 | Solo rinvio a HTTPS |
| Registri | Nessun registro degli accessi: IP e orari direbbero dove sono i figli (ADR-0024) |
| Firewall | 80 e 443 da tutti; SSH solo dalle reti di amministrazione; nessun instradamento verso la rete interna |
| Sblocco dei dischi | Facoltativo (`eduwisp_rp_tang_port`): servizio [Tang](https://github.com/latchset/tang) per avviare da soli i server con il disco cifrato, solo dalle reti di amministrazione |
| Altro | SSH solo con chiavi, fail2ban, aggiornamenti di sicurezza automatici, Monit con avvisi facoltativi |

**Il server di backup non va mai messo tra i siti:** resta solo sulla rete interna.

## Uso / Usage

```bash
ansible-galaxy collection install -r requirements.yml
cp examples/inventory.example.yml ~/proxy-inventory.yml   # e adattalo
ANSIBLE_ROLES_PATH=.. ansible-playbook -i ~/proxy-inventory.yml examples/playbook.yml
```

Prima, su ogni server EduWISP ([`ansible-eduwisp`](https://github.com/EduWISP/ansible-eduwisp)):

```yaml
eduwisp_proxy_addresses: [192.0.2.20]   # indirizzo interno del proxy
eduwisp_proxy_only: false               # true solo a passaggio finito
```

## Limiti / Limits

- fail2ban sul server vede l'indirizzo vero nei registri di nginx, ma il firewall vede solo il proxy: i blocchi per le richieste web non hanno effetto. Restano i limiti di nginx sui tentativi.
- Se il proxy si ferma, si fermano tutti i siti.
- In un container i parametri del kernel, auditd e il firewall dell'host spettano a Proxmox.

## Licenza / License

**AGPL-3.0-or-later**, con termini aggiuntivi (sezione 7): vedi [LICENSE](LICENSE) e [NOTICE.md](NOTICE.md). I contributi richiedono il DCO (`git commit -s`).
