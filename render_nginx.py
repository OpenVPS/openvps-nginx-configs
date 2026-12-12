#!/usr/bin/env python3
"""openvps-nginx-configs: render an nginx server block from a template.

Pure Python 3, no dependencies. Every template is a plain nginx config with
{{PLACEHOLDER}} markers. This script fills them, refuses to write a config with
a placeholder still in it, and prints the result so you can review it before
you copy it into /etc/nginx.

Usage:
  python3 render_nginx.py --list
  python3 render_nginx.py proxy --domain example.com --upstream 127.0.0.1:3000
  python3 render_nginx.py static --domain example.com --root /var/www/example --out site.conf
  python3 render_nginx.py websocket --domain api.example.com --upstream 127.0.0.1:8080 --set CLIENT_MAX_BODY=50m
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(HERE, "templates")
PLACEHOLDER = re.compile(r"\{\{([A-Z0-9_]+)\}\}")

# Defaults keep the templates usable without passing every value.
DEFAULTS = {
    "CLIENT_MAX_BODY": "10m",
    "SSL_CERT": "/etc/letsencrypt/live/{{DOMAIN}}/fullchain.pem",
    "SSL_KEY": "/etc/letsencrypt/live/{{DOMAIN}}/privkey.pem",
    "PROXY_TIMEOUT": "60s",
    "PHP_SOCK": "unix:/run/php/php8.2-fpm.sock",
}


def list_templates():
    if not os.path.isdir(TEMPLATE_DIR):
        print("no templates directory next to this script")
        return 2
    names = sorted(f[:-5] for f in os.listdir(TEMPLATE_DIR) if f.endswith(".conf"))
    if not names:
        print("no templates found")
        return 2
    for name in names:
        path = os.path.join(TEMPLATE_DIR, name + ".conf")
        with open(path, "r", encoding="utf-8") as f:
            first = f.readline().strip()
        print("%-12s %s" % (name, first.lstrip("# ")))
    return 0


def render(text, values):
    """Fill placeholders; return (output, missing)."""
    missing = []

    def replace(match):
        key = match.group(1)
        if key in values and values[key] != "":
            return values[key]
        if key in DEFAULTS:
            # Defaults may themselves contain placeholders, so render them too.
            return render(DEFAULTS[key], values)[0]
        missing.append(key)
        return match.group(0)

    out = PLACEHOLDER.sub(replace, text)
    return out, sorted(set(missing))


def main():
    ap = argparse.ArgumentParser(description="Render an nginx server block from a template")
    ap.add_argument("template", nargs="?", help="template name, for example proxy")
    ap.add_argument("--list", action="store_true", help="list the available templates")
    ap.add_argument("--domain", help="server_name, for example example.com")
    ap.add_argument("--upstream", help="host:port of the app, for example 127.0.0.1:3000")
    ap.add_argument("--root", help="document root for static and php templates")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                    help="set any other placeholder, repeatable")
    ap.add_argument("--out", help="write the result to this file instead of stdout")
    a = ap.parse_args()

    if a.list or not a.template:
        return list_templates()

    path = os.path.join(TEMPLATE_DIR, a.template + ".conf")
    if not os.path.isfile(path):
        print("unknown template: %s (try --list)" % a.template)
        return 2

    values = {}
    if a.domain:
        values["DOMAIN"] = a.domain
    if a.upstream:
        values["UPSTREAM"] = a.upstream
    if a.root:
        values["ROOT"] = a.root
    for item in a.set:
        if "=" not in item:
            print("--set needs KEY=VALUE, got %r" % item)
            return 2
        key, _, value = item.partition("=")
        values[key.strip().upper()] = value.strip()

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    output, missing = render(text, values)
    if missing:
        print("missing values for: %s" % ", ".join(missing))
        print("pass them with --set KEY=VALUE")
        return 1

    if a.out:
        try:
            with open(a.out, "w", encoding="utf-8") as f:
                f.write(output)
        except OSError as e:
            print("cannot write %s: %s" % (a.out, e))
            return 2
        print("wrote %s (%d bytes)" % (a.out, len(output)))
        print("check it with: sudo nginx -t && sudo systemctl reload nginx")
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
