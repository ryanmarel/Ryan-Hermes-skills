# Runbook: WSL Docker + Cloudflare Tunnel + Registro.br

## Quando usar

Aplicação Docker local em WSL, domínio próprio no Registro.br e ausência de acesso ao roteador.

## Sequência validada

1. Confirmar que o frontend responde localmente e pelo alias da rede Compose.
2. Criar um volume Docker privado para o certificado e o JSON do túnel.
3. Executar o login interativo com a imagem oficial. O usuário aprova a conta no navegador; nunca manipular senha/MFA.
4. Se a imagem procurar o arquivo em `/root/.cloudflared`, montar o volume exatamente nesse caminho. Em imagens que não localizam o certificado automaticamente, informar `--origincert /root/.cloudflared/cert.pem` nos comandos de criação/rota DNS.
5. Criar túnel nomeado e rota DNS para o domínio e, se necessário, para `www`.
6. Configurar ingress para o alias Docker (`http://frontend:3000`) e regra final `http_status:404`.
7. Executar o container do túnel na mesma rede Compose, com credenciais somente leitura e `restart=unless-stopped`.
8. Verificar estado/conexões do túnel, HTTP 200 da origem pelo alias e DNS público.

## Registro.br

A rota DNS criada na Cloudflare só funciona publicamente depois que a delegação NS do domínio deixa de apontar para `a.auto.dns.br`/`b.auto.dns.br`. Copiar os dois nameservers da zona Cloudflare para o campo de servidores DNS do Registro.br e confirmar por RDAP/DNS público.

## Validação externa

- Consultar NS e A/CNAME com resolvedor público, não somente o cache local.
- Validar a página usando uma origem externa quando a rede local tiver proxy/filtro corporativo.
- `403` com título `Web Filter Violation` no teste local indica bloqueio do FortiGuard/CA da rede, não necessariamente falha do túnel.
- Erros de WebSocket `/_next/hmr` podem ser apenas o HMR do Next.js em modo desenvolvimento; para operação contínua, usar build/servidor de produção.

## Segurança

Não publicar porta 8636, backend ou PostgreSQL diretamente. Não colocar `cert.pem`, JSON de credenciais ou tokens em Git, chat ou saída de diagnóstico.
