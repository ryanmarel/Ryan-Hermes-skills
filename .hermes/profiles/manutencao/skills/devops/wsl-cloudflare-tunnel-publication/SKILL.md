---
name: wsl-cloudflare-tunnel-publication
description: "Use for WSL Docker apps via Cloudflare Tunnel."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [wsl, cloudflare, tunnel, docker, dns, registro.br, https]
---

# Publicação de aplicações WSL via Cloudflare Tunnel

## When to Use

Use quando uma aplicação Docker local em WSL precisa ser publicada por domínio próprio, mas o usuário não tem acesso ao roteador, não pode fazer port-forwarding ou pode estar atrás de CGNAT.

## Princípio

Preferir um túnel de saída autenticado a abrir portas de entrada. O túnel deve encaminhar somente para o frontend/reverse proxy interno; nunca expor PostgreSQL, API administrativa ou portas Docker diretamente.

## Fluxo comprovado

1. Descobrir a topologia antes de alterar: containers, portas publicadas, rede Compose, endpoint HTTP local e serviço interno que deve receber o tráfego.
2. Confirmar que a aplicação responde localmente (por exemplo, `localhost:8636`) e que o serviço interno responde pelo alias da rede Compose (por exemplo, `frontend:3000`).
3. Baixar uma imagem oficial do `cloudflare/cloudflared`; preferir tag/digest fixado em ambientes estáveis.
4. Criar armazenamento persistente e privado para `cert.pem` e o JSON de credenciais. Em imagens que usam HOME `/root`, montar o volume em `/root/.cloudflared`; montar em `/home/nonroot/.cloudflared` pode não funcionar se o processo efetivo procurar/gravar em `/root/.cloudflared`.
5. Executar `cloudflared tunnel login` em container interativo e fazer o usuário autenticar no navegador. Nunca pedir ou digitar senha, MFA ou token do usuário.
6. Criar o túnel nomeado informando explicitamente `--origincert /root/.cloudflared/cert.pem` quando a imagem não localizar o certificado automaticamente; guardar apenas o UUID/nome e caminhos de arquivo, nunca o conteúdo dos certificados.
7. Criar o registro DNS do hostname com `cloudflared tunnel --origincert /root/.cloudflared/cert.pem route dns <tunnel> <hostname>`.
8. Configurar ingress com o hostname público apontando para o alias interno da rede Docker e uma regra final `http_status:404`; adicione também `www` se o usuário puder acessá-lo por esse alias.
9. Executar o container com `--restart unless-stopped` ou Compose equivalente, na rede Compose da aplicação, usando as credenciais como volume somente leitura.
10. Verificar o container, as conexões registradas, o acesso à origem HTTP e o HTTPS público. Não considerar o trabalho concluído somente porque o túnel foi criado.

## Registro.br e nameservers

O CNAME criado na Cloudflare só será público se a zona estiver autoritativa na Cloudflare. Se a consulta NS ainda retornar `a.auto.dns.br`/`b.auto.dns.br`, a zona continua delegada ao Registro.br:

1. Abrir a zona do domínio no painel Cloudflare.
2. Copiar os dois nameservers atribuídos pela Cloudflare.
3. No Registro.br, substituir os servidores DNS atuais por esses dois nameservers.
4. Aguardar propagação e consultar DNS público novamente.
5. Só depois validar `https://dominio` e o certificado.

Não alterar nameservers sem confirmar que a zona e os registros necessários existem na Cloudflare.

## Segurança

- Manter o certificado e o JSON de credenciais em volume privado, modo restrito e nunca em Git.
- Não imprimir tokens, certificados, comunidades, senhas ou conteúdo de arquivos de credenciais.
- Não publicar a porta da aplicação, banco ou backend diretamente na internet.
- Usar HTTPS fornecido pela Cloudflare e manter autenticação da própria aplicação.
- Preferir um container dedicado com rede mínima e `restart: unless-stopped`.

## Verificação obrigatória

- `docker inspect`: container `running` e política `unless-stopped`.
- Logs: pelo menos uma conexão Cloudflare registrada e ausência de erros de origem.
- Origem: requisição HTTP 200 do container do túnel ao alias interno.
- DNS: CNAME/NS consultáveis por resolvedor público; não confiar apenas no cache local.
- Público: valide por resolvedor/cliente externo; um `403` ou falha de certificado no `curl` local pode ser causado por filtro/CA corporativo e não prova que o domínio está fora do ar. Use uma segunda origem externa quando possível.
- Aplicação: login e healthcheck funcionam pelo domínio, sem expor serviços auxiliares.
- Desenvolvimento: erros de WebSocket `/_next/hmr` podem aparecer quando o frontend Next.js está em modo dev; não trate isso como falha da página HTML, mas prefira imagem/servidor de produção antes de uso contínuo.
- Para migrar sem interromper o ambiente local, construa um container frontend de produção separado e use um volume `.next` separado; o frontend dev pode sobrescrever o build compartilhado ao reiniciar.
- Em `output: standalone`, o comando recomendado é `node .next/standalone/server.js`; `next start` pode emitir aviso ou não encontrar o build em um volume montado incorretamente.
- Se a autenticação possui uma regra “ROOT somente local”, um proxy/túnel pode fazer o backend enxergar o IP do cliente público e bloquear o login. Validar o fluxo de login pelo hostname público; não corrigir isso expondo o banco ou removendo RBAC de forma ampla. Preferir uma política explícita de acesso público/Cloudflare Access e registrar qualquer exceção.
- Quando um relay externo confirma a página mas o cliente local recebe 403, HTML de filtro ou erro de CA, separar o diagnóstico de rede local do estado real do domínio. Um teste público precisa validar HTML/API e, quando aplicável, login sem exibir cookies ou tokens.

## Diagnóstico de 502 com origem saudável (QUIC drop)

Sintoma: `https://dominio` retorna `502` (Cloudflare) mesmo com a origem local respondendo 200 e o túnel `running`. Antes de mexer em ingress/DNS, decodifique o 502: ele significa que o edge não achou stream viva para o host. NÃO é o mesmo que origem fora do ar.

Sequência de diagnóstico:
1. Confirmar origem no caminho do túnel, NA MESMA rede do container cloudflared (usar imagem externa, ex. `curlimages/curl`):
   `docker run --rm --network <rede-compose> curlimages/curl -s http://<servico>:<porta>/` → esperar 200 e o `<title>` correto.
   Testar em outra rede (bridge nova) NÃO resolve o nome do serviço — o resolvido só existe na rede do túnel.
2. Validar o config do túnel: `docker cp <cloudflared>:/etc/cloudflared/config.yml -` e conferir se `service:` aponta para o alias que existe na mesma rede (ex. `http://persight-frontend-prod:3000`).
3. Conferir `docker logs <cloudflared>`: se aparecer recorrente `failed to accept incoming stream requests error="timeout: no recent network activity"`, `failed to run the datagram handler error="timeout:..."` e `failed to dial a quic connection`, a conexão edge está instável porque QUIC (UDP) está sendo derrubado pela rede (CGNAT/firewall/NAT).
4. Correção: forçar HTTP/2 (TCP) no config:
   ```
   tunnel: <uuid>
   credentials-file: ...
   origincert: ...
   protocol: http2   # força TCP em vez de QUIC/UDP
   ingress: ...
   ```
   e reiniciar o túnel. É a correção padrão para timeouts "no recent network activity" em rede instável.

Cuidado: o container cloudflared é imagem mínima (não tem `sh`, `curl`, `python`, `getent`, `nslookup`) — não dá para `docker exec` nele para diagnóstico; use um container `curlimages/curl` na mesma rede.

## Armadilhas

- Resolver o domínio localmente não prova que a internet o resolve; valide com DNS público.
- Ter uma zona criada na Cloudflare não significa que o Registro.br já delegou os nameservers para ela.
- O path do volume de credenciais precisa coincidir com o HOME efetivo da imagem; verificar a existência dos arquivos por tamanho/permissão, sem ler o conteúdo.
- A rede Docker deve ser a mesma da aplicação ou o destino deve ser um endpoint de host explicitamente validado.
- Não usar Quick Tunnel para produção: a URL é efêmera e não representa o domínio próprio.

## Referência

Veja `references/registro-br-cloudflare-wsl.md` para um procedimento operacional curto e uma matriz de validação. Para os detalhes comprovados de volume, `origincert`, aliases Docker e validação externa, veja `references/verified-wsl-cloudflare-runbook.md`. Para a topologia real e o procedimento de atualização do site **Manutenção Oficina (persight.com.br)** — publicada via Cross-country Tunnel, sem remote Git, ``commit ≠ publish`` — veja `references/manutencao-persight-deploy.md`.
