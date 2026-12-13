# T9 · Cloud and a VPS

**Live session (Session 8), 60 minutes, hands-on on your own server** · **Milestone: the reference app served over HTTPS from your server**

This prepares [Project 3](../projects/P3_Industry_RAG.md). The server kit is in [starters/deploy_vps/](starters/deploy_vps/README.md).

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

## Before the session (30 minutes)

1. **Make an SSH key** if you have none (`ssh-keygen -t ed25519`). You did this in T0 if GitHub uses SSH.
2. **Rent the smallest Ubuntu LTS server with 2 GB of memory**, adding your public key (`cat ~/.ssh/id_ed25519.pub`) while creating it. About 5 to 10 USD a month; check current prices. Write down its IP address.
3. **Get a name for it**: a domain you buy, or a free subdomain service. Create an `A` record pointing to the IP. Check with `ping <your-name>`; DNS can take an hour.
4. **Add the kit to your app repository** (your copy of the reference app): copy `deploy_vps/` into it as `deploy/`, then commit, tag and push.
   ```bash
   cp -r <course>/prereq/starters/deploy_vps deploy
   git add deploy && git commit -m "Add server deploy kit"      # through a reviewed PR
   git switch main && git pull
   git tag v0.1.0 && git push origin v0.1.0
   ```

## 1. Secure the server (15 minutes)

Do this before anything else runs on it.

```bash
ssh root@<ip>
adduser deploy                                  # choose a strong password: sudo will ask for it
usermod -aG sudo deploy
rsync --archive --chown=deploy:deploy ~/.ssh /home/deploy      # give the new user your key
```

**Stop. Open a second terminal and check `ssh deploy@<ip>` works, and `sudo whoami` prints `root`.** Keep the first one open until it does, or you can lock yourself out.

Then, as `deploy`, turn off password and root logins:

```bash
printf 'PermitRootLogin no\nPasswordAuthentication no\n' | sudo tee /etc/ssh/sshd_config.d/00-hardening.conf
sudo sshd -t && sudo systemctl restart ssh      # -t: check the file before restarting
sudo sshd -T | grep -E '^(permitrootlogin|passwordauthentication)'     # both must say no
```

The `00-` matters: SSH uses the **first** value it reads, and some providers ship a file that allows passwords.

Firewall and automatic security updates:

```bash
sudo ufw allow OpenSSH && sudo ufw allow 80 && sudo ufw allow 443 && sudo ufw enable
sudo apt update && sudo apt upgrade -y && sudo apt install -y unattended-upgrades git
sudo dpkg-reconfigure -plow unattended-upgrades       # answer Yes
```

## 2. Install Docker (10 minutes)

These are the steps from [Docker's Ubuntu page](https://docs.docker.com/engine/install/ubuntu/); if it differs, follow the page.

```bash
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
sudo tee /etc/apt/sources.list.d/docker.sources <<END
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
END
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker deploy && exit          # log in again for the group to apply
```

Know what you just did: **anyone in the `docker` group is effectively root.**

**The firewall trap:** a port that Docker publishes is open to the internet **even if `ufw` says it is closed**. So publish only what must be public. In the kit, only the proxy has `ports:`.

## 3. Deploy (15 minutes)

```bash
ssh deploy@<ip>
git clone <your repository> app && cd app
```

A private repository needs a **deploy key**: run `ssh-keygen -t ed25519` on the server, add the public half under the repository's **Settings > Deploy keys** (leave write access off), and clone with the SSH address.

Create the two secret files **on the server**. They are never committed.

```bash
cd deploy
cp .env.example .env && cp caddy.env.example caddy.env
docker run --rm -it caddy:2.11-alpine caddy hash-password     # type an API password, copy the hash
nano .env          # OPENAI_API_KEY, APP_PASSWORD
nano caddy.env     # DOMAIN, API_USER, and the hash inside single quotes
chmod 600 .env caddy.env
./deploy.sh v0.1.0
```

## 4. Check it (10 minutes)

| Check | Expect |
|---|---|
| Open `https://<your-name>` | a padlock, then the app's password box |
| `curl -i https://<your-name>/api/health` | `401`: the API is locked |
| `curl -u me https://<your-name>/api/health` | `{"status":"ok",...}` |
| `curl -m 5 http://<ip>:8000` from your laptop | no answer: only 80 and 443 are open |
| `sudo reboot`, wait, reload the page | it comes back by itself |

Read the logs:

```bash
docker compose -f compose.prod.yaml logs -f --tail 50      # Ctrl+C to stop following
docker compose -f compose.prod.yaml ps                     # healthy?
df -h /                                                    # disk left
```

## 5. Release and roll back (10 minutes)

Change something visible, merge it, tag `v0.1.1` and push the tag. Then on the server:

```bash
cd ~/app && git pull && ./deploy/deploy.sh v0.1.1
./deploy/rollback.sh                                       # and you are on v0.1.0 again
```

`deploy.sh` builds exactly the tagged code, waits for the health checks, and puts the old version back if they fail.

## When something goes wrong

| Symptom | Look at |
|---|---|
| Browser warns about the certificate, or the page never loads | does the name resolve to your IP? Are 80 and 443 open, also in the provider's own firewall? `logs caddy` |
| `502 Bad Gateway` | the app container: `ps`, then `logs api ui` |
| The build stops with `Killed` | out of memory: use a 2 GB server, or add swap |
| Deploy fails on the health check | your app does not answer `/health` on port 8000, or a `command:` line is wrong |
| Locked out of SSH | use the provider's web console, then fix the file in `/etc/ssh/sshd_config.d/` |
| Disk full | `docker image ls`, then remove old `app:` versions |

## Money and shutting down

Compare one month of this server with one month of OpenAI calls from your C2 call log. Keep the server for Projects 3 and 4. When the course ends, **delete it** (a stopped server is often still billed), remove the DNS record, delete the deploy key, and revoke the API key you put on it.

## Optional exercise: a custom domain for your site

1. Buy a domain (about 10 to 15 USD a year from any registrar).
2. **Settings > Pages > Custom domain**, enter it, then create the DNS records GitHub shows (an `A`/`AAAA` set for an apex domain, or a `CNAME` to `<username>.github.io` for `www`).
3. Tick **Enforce HTTPS** once the certificate is issued.
4. Verify the domain in your GitHub account settings, to stop anyone else claiming it for their Pages site.

## Security note

A public server is scanned by bots within minutes of booting. SSH keys only, no root login, a firewall, automatic updates, secrets only in files on the server with `chmod 600`, and delete what you no longer use.

## Done when

- [ ] Your reference app answers over HTTPS, and `/api` asks for a password.
- [ ] Ports 8000 and 8501 are not reachable from your laptop.
- [ ] You have deployed a new tag and rolled it back.

## Be ready to answer

1. When would you move Fridge Chef from Streamlit Cloud to a VPS?
2. What are the first four things you do on a new server, and why?
3. `ufw` says port 8000 is closed, yet you can reach it. How?
