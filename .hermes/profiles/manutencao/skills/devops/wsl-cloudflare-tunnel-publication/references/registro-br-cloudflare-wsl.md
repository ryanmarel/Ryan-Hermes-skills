# Cloudflare Tunnel + Registro.br em WSL

Procedimento curto para publicar uma aplicação Docker local sem port-forwarding.

## Topologia mínima

- Aplicação: `frontend:3000` na rede Compose ou `localhost:8636` validado.
- Tunnel: container dedicado na mesma rede Compose.
- Credenciais: volume Docker privado, montado no HOME efetivo do processo.
- Internet: somente conexão de saída do `cloudflared`; nenhuma porta de entrada é necessária.

## Sequência

1. Confirmar HTTP 200 na aplicação e no alias interno.
2. Baixar imagem oficial do `cloudflare/cloudflared`.
3. Executar login interativo e deixar o usuário concluir a autorização no navegador.
4. Criar túnel nomeado e rota DNS para o hostname.
5. Configurar ingress para o alias interno e fallback 404.
6. Aplicar `restart: unless-stopped`.
7. Verificar logs de conexões registradas e origem 200.
8. Consultar NS em DNS público. Se ainda aparecer `a.auto.dns.br`/`b.auto.dns.br`, trocar no Registro.br pelos dois nameservers atribuídos à zona Cloudflare.
9. Após propagação, validar `curl -I https://dominio` e login pelo domínio.

## Matriz de validação

| Camada | Evidência esperada |
|---|---|
| Origem | HTTP 200 no frontend interno |
| Container | `running`, `unless-stopped` |
| Tunnel | conexão registrada sem erro de origem |
| Delegação | NS público aponta para Cloudflare |
| DNS | hostname resolve para CNAME do tunnel |
| TLS | HTTPS válido |
| Aplicação | login e healthcheck funcionam |

## Cuidados

- Não imprimir `cert.pem`, JSON de credenciais, tokens ou senhas.
- Não usar Quick Tunnel para produção.
- Não declarar concluído antes da validação DNS pública; CNAME criado dentro da Cloudflare não basta enquanto o Registro.br for autoritativo.
- Se a imagem grava em `/root/.cloudflared`, montar o volume nesse caminho; conferir existência por nome/tamanho/permissão, sem ler o conteúdo.
