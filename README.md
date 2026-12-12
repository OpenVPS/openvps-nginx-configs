# openvps-nginx-configs

قوالب server blocks جاهزة لـ nginx، مع سكريبت صغير بيملا القيم ويطلعلك الكونفيج. القوالب: reverse proxy، websockets، موقع ستاتيك، PHP عبر php-fpm، وتحويل HTTP لـ HTTPS. بايثون 3 بدون مكتبات.

Ready-made nginx server blocks with a small renderer that fills in your values. Templates: reverse proxy, websockets, static site, PHP through php-fpm, and an HTTP to HTTPS redirect. Pure Python 3, no dependencies.

## التثبيت / Install

```bash
git clone https://github.com/OpenVPS/openvps-nginx-configs.git
cd openvps-nginx-configs
```

## القوالب / Templates

```bash
python3 render_nginx.py --list
```

- `proxy`: reverse proxy لتطبيق على بورت محلي، مع HTTPS وتحويل من 80 / reverse proxy to a local port.
- `websocket`: نفس الحاجة بس بيهيّئ Upgrade headers / proxy for websockets.
- `static`: موقع ملفات ستاتيك مع كاش طويل للأصول و gzip / static site with asset caching.
- `php`: موقع PHP عبر php-fpm / PHP site through php-fpm.
- `redirect`: تحويل كل HTTP لـ HTTPS / redirect HTTP to HTTPS.

## الاستخدام / Usage

```bash
# reverse proxy لدومين على تطبيق محلي
python3 render_nginx.py proxy --domain example.com --upstream 127.0.0.1:3000

# موقع ستاتيك
python3 render_nginx.py static --domain example.com --root /var/www/example --out example.conf

# websockets مع رفع حجم أكبر
python3 render_nginx.py websocket --domain api.example.com --upstream 127.0.0.1:8080 --set CLIENT_MAX_BODY=50m
```

- `--domain`: الـ server_name / server name.
- `--upstream`: host:port للتطبيق / app address.
- `--root`: مجلد الموقع للستاتيك و PHP / document root.
- `--set KEY=VALUE`: أي قيمة تانية زي `CLIENT_MAX_BODY` أو `SSL_CERT` أو `PROXY_TIMEOUT` أو `PHP_SOCK` / any other placeholder.
- `--out`: يكتب الملف بدل ما يطبع على الشاشة / write to a file.

القيم الافتراضية موجودة: مسارات شهادات Let's Encrypt، و`CLIENT_MAX_BODY` 10m، و`PROXY_TIMEOUT` 60s، وسوكيت php-fpm.

Sensible defaults ship with the script: Let's Encrypt certificate paths, 10m uploads, a 60s proxy timeout and the php-fpm socket.

السكريبت بيرفض يطلّع كونفيج فيه `{{PLACEHOLDER}}` لسه موجود، وبيرجع كود خروج 1 ويقول لك القيم الناقصة.

The renderer refuses to output a config that still contains a placeholder: it exits 1 and names the missing values.

## التركيب على السيرفر / Install on the server

```bash
python3 render_nginx.py proxy --domain example.com --upstream 127.0.0.1:3000 --out example.conf
sudo mv example.conf /etc/nginx/sites-available/example.conf
sudo ln -s /etc/nginx/sites-available/example.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

## ملحوظة / Note

القوالب نقطة بداية مش إعداد نهائي: راجع الـ headers والـ timeouts ومسارات اللوج قبل ما تحطها على سيرفر شغال. وشهادات Let's Encrypt محتاجة تتعمل الأول (certbot) عشان `nginx -t` تنجح.

These templates are a starting point, not a final config: review headers, timeouts and log paths before using them on a live server. Let's Encrypt certificates have to exist first (certbot) or `nginx -t` will fail.

## الترخيص / License

MIT
