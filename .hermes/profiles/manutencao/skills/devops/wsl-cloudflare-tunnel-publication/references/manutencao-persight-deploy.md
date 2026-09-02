# Deploy da Manutenção Oficina em persight.com.br (topologia mapeada 2026-09-02)

Topologia de **produção** do sistema Manutenção Oficina publicada em `persight.com.br` via **Cloudflare Tunnel**. Mapeada em 02/set/2026 por inspeção de `docker inspect` — NÃO há registro no repo (sem remote Git, sem config wrangler, sem `.env.production` na raiz, README só cobre deploy por SSH a servidor Linux).

## Como descobrir (receita reutilizável quando o deploy não está documentado)

1. `curl -sI https://persight.com.br/` → ver c-cache/`x-powered-by: Next.js`/Cloudflare. `web_extract` mostra só "Verificando acesso" (app que não renderiza sem login).
2. DNS via MCP Cloudflare: zone `persight.com.br` ativa; registros CNAME `persight.com.br` e `www` → `<uuid>.cfargotunnel.com` (proxy). Isso É um Cloudflare Tunnel, não Pages/Worker (os endpoints `/accounts/{id}/pages/projects` e `/workers/scripts` retornam vazios).
3. `docker ps / docker inspect` local → containers reais da produção.

Conta Cloudflare usada no MCP: `Ryandkboy@gmail.com` (account id `bdfc4bbf34e640d30d0a6d1367149353`), zone `persight.com.br` id `c5ea767df9fc9c8d269eaa2bfb58f145`.

## Topologia confirmada (via docker inspect)

Rede única `manutencao-oficina-system_default` contém todos:

```
https://persight.com.br
  └─ persight-cloudflared  (cloudflare/cloudflared)
       ingress: persight.com.br + www → http://persight-frontend-prod:3000
       bind /home/jm/.cloudflared/config.yml -> /etc/cloudflared/config.yml
       volume cloudflared_credentials -> /root/.cloudflared
  └─ persight-frontend-prod  (manutencao-oficina-system-frontend)
       Next.js v16.3.2, cmd: docker-entrypoint.sh npm run start
       bind /repo/frontend -> /app
       volume frontend_node_modules -> /app/node_modules
       volume persight_frontend_next_prod_* -> /app/.next   (build prod SEPARADO
       do build dev, para não conflitar)
       rewrite next.config: /api,/health,/docs,/openapi.json -> http://backend:8000
  └─ manutencao-oficina-backend  (imagem manutencao-oficina-system-backend) port 8000
  └─ manutencao-oficina-db  (postgres:16-alpine)  db+api de produção
  └─ manutencao-oficina-frontend  (dev, 0.0.0.0:8636)  ?? AMBIENTE LOCAL, não PRD
```

O frontend em `8636` é o ambiente de desenvolvimento do usuário, **não** é o que o túnel serve. Não confundir ao comparar "local vs persight".

## Atualizar o persight (procedimento — validado parcialmente em 02/set/2026)

commit/`git push` **não** publica: o repo **não tem remote** configurado (`git remote -v` vazio). Atualizar persight = manual.

**Backend NÃO precisa de rebuild** (confirmado 02/set/2026): `manutencao-oficina-backend` faz bind-mount de `backend/` → `/app/backend`, então já serve o código novo (auth, peças, 20 rotas de backlog) e o banco já está na migration `0024`. O `start.sh` roda `alembic upgrade head` automaticamente no startup — migração é automática, não manual.

**Frontend prod é o que precisa ser atualizado** (rebuild do `.next` standalone no volume `persight_frontend_next_prod_*` + restart). Script pronto: `scripts/deploy-persight.sh` (commit `c740cdb`), que faz:

1. Pré-checagens (container `persight-frontend-prod` e volume `.next` prod presentes).
2. Backup do volume `.next` prod atual em volume `persight_next_backup_<ts>`.
3. Build do novo `.next` standalone no host (`NEXT_TELEMETRY_DISABLED=1 npm run build`).
4. Copia o build novo para o volume prod (limpa antes).
5. `docker restart persight-frontend-prod`.
6. Valida HTTP local (`persight-frontend-prod:3000`) e público (`https://persight.com.br`); se falhar, **reverte** o volume do backup e reinicia.

> STATUS (atualizado 02/set/2026): o script **foi executado com sucesso em produção** — build compilou (23 rotas), volume `.next` prod atualizado, container reiniciado, HTTP local e público ambos `200`. Backup do `.next` anterior preservado em `persight_next_backup_20260901_230154` (rollback disponível). O fluxo está **validado de ponta a ponta**; reexecutar `./scripts/deploy-persight.sh` a cada alteração de frontend que se queira publicar. Requer OK explícito do usuário (é produção) e envolve breve indisponibilidade durante o restart.

## Substituição segura do build prod (do SKILL princiário)

Construir um container frontend de produção separado com volume `.next` separado para não interromper o ambiente local; o frontend dev pode sobrescrever o build compartilhado ao reiniciar. Em `output: standalone`, o comando é `node .next/standalone/server.js`.

## Armadilha específica

`persight-frontend-prod` roda `npm run start` (imagem `manutencao-oficina-system-frontend`), não é gerenciado pelo `docker-compose.prod.yml` atual nem pelo `deploy-to-server.sh` — foi criado manualmente (created 2026-08-31). Não presumir que os scripts do repo controlam a produção publicada.
