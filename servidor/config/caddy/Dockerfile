# Caddy com o módulo do Cloudflare: gera certificados para *.cajubyte.com.br sem abrir portas na internet.
FROM caddy:2-builder AS builder
RUN xcaddy build --with github.com/caddy-dns/cloudflare
FROM caddy:2
COPY --from=builder /usr/bin/caddy /usr/bin/caddy
