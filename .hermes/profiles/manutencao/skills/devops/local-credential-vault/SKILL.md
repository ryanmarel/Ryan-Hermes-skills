---
name: local-credential-vault
description: Local encrypted SSH vault with OpenSSL + CLI + GUI.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [ssh, vault, credentials, openssl, encryption, windows, powershell]
    related_skills: [password-vault-ops, ssh-access-management]
---

# Local Credential Vault (OpenSSL + sshpass)

## Trigger

Use this skill when:
- The user wants to store SSH server credentials (host, user, password) in a local encrypted file — no web service, no browser.
- The user needs both a CLI (`cofre` command) and a Windows GUI (PowerShell WinForms) to manage the vault.
- The environment is WSL + Windows, and you need bidirectional compatibility between the PowerShell GUI and the WSL CLI.
- The user wants `sshpass`-based SSH connections using stored passwords.

## Contrast with password-vault-ops

| Aspect | This skill | password-vault-ops |
|---|---|---|
| Architecture | File-based, OpenSSL AES-256-CBC | Web service (Bitwarden/Vaultwarden) |
| Encryption | `openssl enc -aes-256-cbc -pbkdf2` | Server-side + client sync |
| CLI | Bash `cofre` command | Bitwarden CLI (`bw`) |
| GUI | PowerShell WinForms native | Web vault |
| SSH auth | sshpass with password | Key-based or bw CLI |
| Dependencies | openssl, sshpass, pwsh.exe | Docker, Vaultwarden image |

Use this for personal/small-team use where a Docker service is overkill.

## Architecture

```
C:\Cofre\
  +-- key.bin            32-byte Base64 master key (chmod 600)
  +-- vault.enc          AES-256-CBC encrypted JSON (chmod 600)
  +-- helper.py          Python backend (decrypt/encrypt + CRUD)
  +-- CofreGUI.ps1       PowerShell WinForms GUI
  +-- CofreGUI.bat       Double-click launcher

~/.local/bin/cofre       CLI script
```

Data structure inside vault.enc:
```json
{
  "servidores": {
    "Servidor Technology": {
      "nome": "Servidor Technology",
      "ip": "192.168.148.43",
      "usuario": "technology",
      "senha": "T3ch@B$$ 148",
      "porta": 22
    }
  }
}
```

## Encryption details

- Algorithm: AES-256-CBC with PBKDF2 (10000 iterations, SHA-256)
- Salt: 8 random bytes (OpenSSL-compatible format)
- File format: `Salted__` (8 bytes) + salt (8 bytes) + ciphertext
- Compatible between OpenSSL CLI, Python (subprocess), and PowerShell (System.Security.Cryptography)
- Master key is Base64 in key.bin
- Round-trip verified: PowerShell encrypts -> Python/WSL decrypts

## CLI commands (cofre)

```
cofre add <nome> <ip> <usuario> <senha> [porta]   Add/update
cofre list                                          List servers
cofre show <nome>                                   Show details
cofre ssh <nome>                                    Interactive SSH
cofre run <nome> <comando>                          Run command
cofre del <nome>                                    Remove server
```

## Windows GUI

- Launch: double-click `C:\Cofre\CofreGUI.bat` or desktop shortcut
- Native WinForms: ListView (left) + form fields (right)
- Actions: Adicionar, Atualizar, Excluir, Atualizar lista
- Click a list item to edit — loads all fields
- Reads/writes same vault.enc as WSL CLI

## PowerShell crypto (WinForms compatibility)

```powershell
$pbkdf2 = [System.Security.Cryptography.Rfc2898DeriveBytes]::new(
    $password, $salt, 10000,
    [System.Security.Cryptography.HashAlgorithmName]::SHA256
)
$keyIV = $pbkdf2.GetBytes(48)   # 32 key + 16 IV
$aes.Key = $keyIV[0..31]
$aes.IV = $keyIV[32..47]
```

Key points:
- TransformFinalBlock for small JSON payloads
- Prepend "Salted__" header + 8-byte salt before writing
- 10000 iterations matches OpenSSL default

## Initial setup (WSL)

```bash
# 1. Install sshpass (compile from source to avoid sudo)
cd /tmp
curl -sL https://sourceforge.net/projects/sshpass/files/sshpass-1.10/sshpass-1.10.tar.gz/download -o sshpass.tar.gz
tar xzf sshpass.tar.gz && cd sshpass-1.10
./configure --prefix=$HOME/.local && make && make install

# 2. Create vault directory
mkdir -p /mnt/c/Cofre
openssl rand -base64 32 > /mnt/c/Cofre/key.bin && chmod 600 /mnt/c/Cofre/key.bin

# 3. Initialize empty vault
echo '{"servidores":{}}' | openssl enc -aes-256-cbc -pbkdf2 \
  -pass file:/mnt/c/Cofre/key.bin -out /mnt/c/Cofre/vault.enc
chmod 600 /mnt/c/Cofre/vault.enc

# 4. Add first server
cofre add "Servidor" 192.168.x.x usuario "senha"
```

## Pitfalls

1. **Windows PowerShell execution policy.** Always provide a `.bat` launcher with `-ExecutionPolicy Bypass`.
2. **AES padding mismatch.** PowerShell uses PKCS7 + CBC by default — same as OpenSSL. Wrong mode/mismatch gives `Padding is invalid and cannot be removed`.
3. **$ in passwords.** Bash interprets `$`. Always quote: `cofre add ... "T3ch@B$$ 148"`. PowerShell interprets `$` in double quotes; use single quotes or escape.
4. **sshpass without sudo.** On WSL Ubuntu, compile from source to `~/.local/bin` instead of system apt.
5. **NTFS permissions.** Windows does not enforce `chmod 600`. Vault is encrypted but key.bin is readable by any local Windows user.
6. **First SSH connection.** Use `-o StrictHostKeyChecking=accept-new` (safe for LAN).
7. **Password in process list.** Always use `export SSHPASS="$pass"` + `sshpass -e` — never `sshpass -p "$pass"`.

## Verification

```bash
cofre list
cofre show "Servidor"
cofre run "Servidor" "echo connected && hostname"
```

## Related

- `ssh-access-management` — key-based SSH access
- `password-vault-ops` — Bitwarden/Vaultwarden web vault