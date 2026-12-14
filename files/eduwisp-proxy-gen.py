#!/usr/bin/python3 -I
# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Michele Salerno
#
# Genera gli spezzoni di configurazione nginx del proxy a partire dalla fonte unica
# /etc/eduwisp-proxy/sites.json. Lo usano sia Ansible (all'installazione) sia il pannello
# di gestione (worker root), così la configurazione ha un solo generatore e non diverge.
#
# Fonte: elenco di siti, ciascuno {name, domains:[...], address, port}.
# Uscita (atomica):
#   /etc/nginx/eduwisp-proxy/stream-sites.conf  -> mappa SNI e upstream (contesto stream)
#   /etc/nginx/eduwisp-proxy/http-sites.conf    -> redirect 80->443 con i domini (contesto http)
import json
import os
import re
import sys

FONTE = "/etc/eduwisp-proxy/sites.json"
DIR = "/etc/nginx/eduwisp-proxy"
NOME = re.compile(r"\A[a-z0-9][a-z0-9_]{0,62}\Z")
DOMINIO = re.compile(r"\A[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)+\Z")
INDIRIZZO = re.compile(r"\A[a-z0-9.:_-]{1,253}\Z", re.IGNORECASE)


def valida(siti):
    """Controlla la fonte e restituisce la lista normalizzata. Solleva ValueError se è malformata."""
    if not isinstance(siti, list):
        raise ValueError("la fonte deve essere un elenco di siti")
    visti_nome, visti_dom, fuori = set(), set(), []
    for s in siti:
        if not isinstance(s, dict):
            raise ValueError("ogni sito deve essere un oggetto")
        name = str(s.get("name", ""))
        address = str(s.get("address", ""))
        domains = s.get("domains", [])
        try:
            port = int(s.get("port", 8443))
        except (TypeError, ValueError):
            raise ValueError(f"porta non valida per «{name}»")
        if not NOME.match(name):
            raise ValueError(f"nome del sito non valido: «{name}»")
        if name in visti_nome:
            raise ValueError(f"nome del sito ripetuto: «{name}»")
        visti_nome.add(name)
        if not INDIRIZZO.match(address):
            raise ValueError(f"indirizzo non valido per «{name}»")
        if not 1 <= port <= 65535:
            raise ValueError(f"porta fuori intervallo per «{name}»")
        if not isinstance(domains, list) or not domains:
            raise ValueError(f"il sito «{name}» non ha domini")
        norm = []
        for d in domains:
            d = str(d).strip().lower().rstrip(".")
            if not DOMINIO.match(d):
                raise ValueError(f"dominio non valido: «{d}»")
            if d in visti_dom:
                raise ValueError(f"dominio in più di un sito: «{d}»")
            visti_dom.add(d)
            norm.append(d)
        fuori.append({"name": name, "domains": norm, "address": address, "port": port})
    return fuori


def stream(siti):
    r = ["# Generato da eduwisp-proxy-gen: NON modificare a mano.",
         "map $ssl_preread_server_name $eduwisp_sito {"]
    for s in siti:
        for d in s["domains"]:
            r.append(f"    {d} {s['name']};")
    r += ['    # Nome sconosciuto o assente: la connessione si chiude.',
          '    default "";', "}", ""]
    for s in siti:
        r += [f"upstream {s['name']} {{", f"    server {s['address']}:{s['port']};", "}"]
    return "\n".join(r) + "\n"


def http(siti):
    domini = " ".join(d for s in siti for d in s["domains"])
    return ("# Generato da eduwisp-proxy-gen: NON modificare a mano.\n"
            "server {\n    listen 80;\n    listen [::]:80;\n"
            f"    server_name {domini};\n"
            "    return 301 https://$host$request_uri;\n}\n")


def scrivi_atomico(percorso, testo):
    tmp = percorso + ".nuovo"
    with open(tmp, "w") as f:
        f.write(testo)
    os.replace(tmp, percorso)


def main():
    fonte = sys.argv[1] if len(sys.argv) > 1 else FONTE
    dest = sys.argv[2] if len(sys.argv) > 2 else DIR
    with open(fonte) as f:
        siti = valida(json.load(f))
    os.makedirs(dest, exist_ok=True)
    scrivi_atomico(os.path.join(dest, "stream-sites.conf"), stream(siti))
    scrivi_atomico(os.path.join(dest, "http-sites.conf"), http(siti))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, json.JSONDecodeError) as err:
        print(f"errore: {err}", file=sys.stderr)
        sys.exit(1)
