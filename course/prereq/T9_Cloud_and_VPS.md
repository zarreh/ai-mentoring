# T9 · Cloud and a VPS (optional)

**Mentor demo, about 30 minutes, after C7** · **Optional milestone: a custom domain for your site**

## Goal

See what is underneath the platforms you have used (GitHub Pages, Streamlit Community Cloud): a Linux server you rent, run containers on and must secure yourself. Know when that is worth it.

## Platform or server?

| | Managed platform (Pages, Streamlit Cloud, Render, Fly.io, Hugging Face Spaces, Cloud Run) | Your own VPS (Hetzner, DigitalOcean, Lightsail, ...) |
|---|---|---|
| Effort | Push and it runs | You install, patch, secure and monitor |
| Cost | Often free for small apps; can grow with usage | A few dollars a month, flat |
| Control | Their limits (sleeping apps, memory, no Ollama) | Anything: your own models, databases, cron jobs |
| Learn | Fast shipping | How the internet actually serves your app |

Rule of thumb: use a platform until it stops you; then a server or a full cloud provider.

## The demo (mentor, on screen)

1. Create the smallest Ubuntu VPS with an **SSH key only** (no password login).
2. First five minutes on any server:
   ```bash
   ssh root@<ip>
   adduser deploy && usermod -aG sudo deploy        # stop using root
   # copy your key to the new user, then in /etc/ssh/sshd_config: PermitRootLogin no, PasswordAuthentication no
   ufw allow OpenSSH && ufw allow 80 && ufw allow 443 && ufw enable     # firewall: only these ports
   apt update && apt upgrade -y && apt install -y unattended-upgrades    # automatic security patches
   ```
3. Install Docker, `git clone` the reference app, create `.env` on the server (copied over SSH, never through Git), `docker compose up -d`.
4. Put a reverse proxy (Caddy) in front for HTTPS on a domain name.
5. Logs: `docker compose logs -f`. Cost: one month of this server vs. one month of OpenAI calls from the C2 call log.
6. Delete the server at the end, so it costs nothing more.

## Optional exercise: a custom domain for your site

1. Buy a domain (about 10 to 15 USD a year from any registrar).
2. **Settings > Pages > Custom domain**, enter it, then create the DNS records GitHub shows (an `A`/`AAAA` set for an apex domain, or a `CNAME` to `<username>.github.io` for `www`).
3. Tick **Enforce HTTPS** once the certificate is issued.
4. Verify the domain in your GitHub account settings, to stop anyone else claiming it for their Pages site.

## Security note

A public server is scanned by bots within minutes of booting. SSH keys only, no root login, a firewall, automatic updates, secrets only in files on the server with `chmod 600`, and delete what you no longer use.

## Be ready to answer

1. When would you move your P2 app from Streamlit Cloud to a VPS?
2. What are the first four things you do on a new server, and why?
