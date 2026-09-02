---
name: deploy-persight-manutencao
description: "Publicar o frontend de produção no persight.com.br."
version: 1.0.0
---

# Deploy persight.com.br (Manutenção Oficina)

Publica o frontend de produção do sistema Manutenção no domínio `persight.com.br`, servido via Cloudflare Tunnel, com backup e rollback seguros.

## Quando usar

- Ryan pede para publicar/atualizar o persight.com.br
- Após alterações no frontend que precisam ir para produção
- Quando o site publicado está desatualizado em relação ao local

## Topologia

```
persight.com.br / www.persight.com.br
  └─ Cloudflare Tunnel (persight-cloudflared)
       └─ ingress → http://persight-frontend-prod:3000
            └─ Next.js standalone · volume .next prod separado
                 └─ rewrite /api → http://backend:8000 (manutencao-oficina-backend)
                      └─ PostgreSQL (manutencao-oficina-db)
```

Todos na rede Docker `manutencao-oficina-system_default`.

## Componentes

| Container | Imagem | Papel |
|---|---|---|
| `persight-cloudflared` | `cloudflare/cloudflared:latest` | Túnel (config `/home/jm/.cloudflared/config.yml`) |
| `persight-frontend-prod` | `manutencao-oficina-system-frontend` | Frontend prod (Next standalone, `npm run start`) |
| `manutencao-oficina-backend` | `manutencao-oficina-system-backend` | Backend prod (bind-mount, migração automática) |
| `manutencao-oficina-db` | `postgres:16-alpine` | Banco |

### Volume `.next` de produção

- Volume: `persight_frontend_next_prod_20260831_095313`
- Montado em `/app/.next` no `persight-frontend-prod`
- **Separado** do volume de dev (`manutencao-oficina-frontend`, porta 8636). Não confundir.

## Deploy (script)

```bash
cd /home/jm/github/manutencao-oficina-system
./scripts/deploy-persight.sh
```

O script faz (6 etapas): pré-checagens → backup do volume `.next` prod → `npm run build` → copia para o volume → `docker restart` → valida HTTP local + público. Se a validação falhar, **reverte automaticamente** para o backup.

Saída esperada: `DEPLOY OK. Backup do .next anterior em: persight_next_backup_<timestamp>`

## Rollback manual

```bash
docker run --rm \
  -v persight_next_backup_<timestamp>:/src \
  -v persight_frontend_next_prod_20260831_095313:/dst \
  alpine sh -c 'rm -rf /dst/* && cp -a /src/. /dst/'
docker restart persight-frontend-prod
```

## Backend e migrações

- Backend prod faz **bind-mount** do código local (`backend/` → `/app/backend`) → **não precisa rebuild** para refletir código novo; reiniciar basta.
- `start.sh` roda `alembic upgrade head` no startup (migração automática).
- Head atual: `0024_backlog_numero_sequence`.

## Validação pós-deploy

```bash
# Local (rede do compose)
docker run --rm --network manutencao-oficina-system_default \
  curlimages/curl -s -o /dev/null -w '%{http_code}' http://persight-frontend-prod:3000/
# Público
curl -s -o /dev/null -w '%{http_code}' https://persight.com.br/
```

Ambos devem retornar `200`.

## Armadilhas

- **Commit não publica.** O repo não tem remote; commit só salva local. Publicar = rodar o script.
- **Backend já atualizado** (bind-mount) — o deploy do frontend é o passo que falta para o site refletir o trabalho.
- **Não usar `next start` com volume errado** — o container prod usa o volume `.next` prod, o dev usa outro.
- **Core dumps do Chromium** (`frontend/core.*`) são lixo de testes de browser; remover periodicamente (ignorados no `.gitignore`).
- **Túnel expõe só o frontend** — nunca expor banco/backend/portas Docker.

## Referência

- Doc completo: `docs/rotina_deploy_persight.md`
- Skill genérica de túnel: `wsl-cloudflare-tunnel-publication`
