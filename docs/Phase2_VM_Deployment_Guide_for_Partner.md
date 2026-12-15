# CodeRush — Phase 2 VM Deployment Guide
**For Partner A (VM / networking work)**  
**Repo:** https://github.com/abdulhadibhutta/CodeRush----Hackthon-Hub  
**Branch with frontend:** `phase2-frontend` (merge to `main` if agreed)  
**Partner A roll number:** 25138 → lab subnet **192.168.38.0/24**

This guide covers the VM half of Phase 2. The Vue frontend + laptop integration is already implemented in the repo. Your job is: two Ubuntu VMs, host-only networking, Nginx on VM1, FastAPI + PostgreSQL on VM2, evidence screenshots, and the report questions.

---

## 0. Addressing table (fill MAC from `ip link`)

| Hostname | Lab IP / mask | Gateway | MAC | Role |
|----------|---------------|---------|-----|------|
| *(Mac/Windows host adapter)* | 192.168.38.1/24 | none | *(fill)* | Host on lab net |
| **25138-web** | 192.168.38.10/24 | **none** | *(fill)* | VM1: Nginx + frontend |
| **25138-api** | 192.168.38.20/24 | **none** | *(fill)* | VM2: FastAPI + PostgreSQL |

- Subnet: `192.168.38.0/24`
- Broadcast: `192.168.38.255`
- Host-only / private lab network: **DHCP off**, static IPs only
- Each VM also needs a **NAT** adapter for `apt` only (internet)
- Screenshots must show the **hostname in the shell prompt**

---

## 1. Pull the code (on your laptop first)

```bash
git clone https://github.com/abdulhadibhutta/CodeRush----Hackthon-Hub.git
cd CodeRush----Hackthon-Hub
git fetch origin
git checkout phase2-frontend
git pull origin phase2-frontend
```

Frontend is under `frontend/`. Backend is under `backend/`.  
Never commit `.env`, `.venv`, `node_modules`, or `dist`.

Optional laptop check (already done by teammate, but useful):

```bash
# backend (with your own .env + PostgreSQL)
cd CodeRush----Hackthon-Hub
source .venv/bin/activate   # or create with: uv sync
PYTHONPATH=backend python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# frontend
cd frontend
npm install
npm run build          # produces frontend/dist
```

---

## 2. Create two VMs (VirtualBox / VMware / UTM)

Create **two** Ubuntu Server 22.04 or 24.04 VMs (no desktop).

| Setting | VM1 | VM2 |
|---------|-----|-----|
| Name / hostname | `25138-web` | `25138-api` |
| RAM | 2 GB+ | 2 GB+ |
| Disk | 20 GB+ | 20 GB+ |
| NIC 1 | NAT (internet / apt) | NAT |
| NIC 2 | Host-Only (lab) | Host-Only (**same** host-only network) |

### Host-only network on the hypervisor
1. Create a host-only / private network for the lab.
2. Assign host adapter IP: **192.168.38.1/24**
3. **Disable DHCP** on that network (course requirement: static IPs).
4. Attach NIC 2 of both VMs to that same network.

### During Ubuntu install
- Hostname: `25138-web` or `25138-api`
- Install **OpenSSH server**
- Create a normal sudo user

Confirm hostname after login:

```bash
hostname
hostnamectl
```

---

## 3. Static IPs with netplan (both VMs)

Find interface names:

```bash
ip -br link
ip -br addr
```

Typical names: `enp0s3` = NAT, `enp0s8` = host-only (VirtualBox). Yours may differ — use the host-only NIC for `.10` / `.20`.

Edit netplan (example — **adjust interface names**):

```bash
sudo nano /etc/netplan/00-installer-config.yaml
```

### VM1 `25138-web` example

```yaml
network:
  version: 2
  ethernets:
    enp0s3:          # NAT — DHCP OK
      dhcp4: true
    enp0s8:          # Host-only lab
      dhcp4: false
      addresses: [192.168.38.10/24]
      # NO gateway on lab NIC
```

### VM2 `25138-api` example

```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true
    enp0s8:
      dhcp4: false
      addresses: [192.168.38.20/24]
```

Apply:

```bash
sudo netplan apply
ip addr
ip route
```

### Connectivity tests (evidence)

From each VM:

```bash
ping -c 3 192.168.38.1
ping -c 3 192.168.38.10
ping -c 3 192.168.38.20
ip neigh
```

Capture: `ip addr`, `ip route`, `ip neigh`, ping both ways.

---

## 4. Name resolution on VM1

On **VM1 only**:

```bash
sudo nano /etc/hosts
```

Add:

```
192.168.38.20   api.lab.local
```

Test:

```bash
ping -c 3 api.lab.local
getent hosts api.lab.local
```

---

## 5. VM2 — PostgreSQL + FastAPI

### 5.1 Install packages

```bash
sudo apt update
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx git
# nginx is only required on VM1; on VM2 you can skip nginx
```

(On VM2 you mainly need Python + PostgreSQL + git.)

### 5.2 PostgreSQL (localhost only)

```bash
sudo systemctl enable --now postgresql
sudo -u postgres psql
```

In `psql`:

```sql
CREATE USER coderush_user WITH PASSWORD 'choose-a-strong-password';
CREATE DATABASE coderush_db OWNER coderush_user;
\q
```

Restrict listener to localhost (Phase 2 requirement):

```bash
# find config
sudo -u postgres psql -c "SHOW config_file;"
sudo -u postgres psql -c "SHOW hba_file;"
```

In `postgresql.conf`:

```
listen_addresses = 'localhost'
```

In `pg_hba.conf`, app user only from loopback with scram-sha-256, for example:

```
local   all             postgres                                peer
host    all             coderush_user   127.0.0.1/32            scram-sha-256
host    all             coderush_user   ::1/128                 scram-sha-256
```

```bash
sudo systemctl restart postgresql
sudo ss -tulnp | grep 5432
```

Expected: PostgreSQL on **127.0.0.1:5432** only.

### 5.3 Deploy backend code

```bash
cd ~
git clone https://github.com/abdulhadibhutta/CodeRush----Hackthon-Hub.git
cd CodeRush----Hackthon-Hub
git checkout phase2-frontend

python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
# If -e fails, install from pyproject deps:
# pip install "fastapi" "uvicorn[standard]" "sqlalchemy" "psycopg2-binary" "pydantic-settings" "pyjwt" "bcrypt" "cryptography" "python-dotenv" "email-validator"
```

Create `.env` in the project root (**do not commit**):

```
APP_NAME=CodeRush
APP_ENV=production
DEBUG=false
SERVER_IP=192.168.38.20
DATABASE_URL=postgresql+psycopg2://coderush_user:YOUR_PASSWORD@127.0.0.1:5432/coderush_db
JWT_SECRET_KEY=GENERATE_A_LONG_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=20
COOKIE_SECURE=false
FERNET_SECRET_KEY=GENERATE_WITH_FERNET
```

Generate Fernet key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 5.4 Run under systemd (gunicorn + uvicorn workers)

```bash
source .venv/bin/activate
pip install gunicorn
```

Create `/etc/systemd/system/coderush-api.service`:

```ini
[Unit]
Description=CodeRush FastAPI
After=network.target postgresql.service

[Service]
User=YOUR_LINUX_USER
Group=YOUR_LINUX_USER
WorkingDirectory=/home/YOUR_LINUX_USER/CodeRush----Hackthon-Hub
Environment=PYTHONPATH=backend
EnvironmentFile=/home/YOUR_LINUX_USER/CodeRush----Hackthon-Hub/.env
ExecStart=/home/YOUR_LINUX_USER/CodeRush----Hackthon-Hub/.venv/bin/gunicorn app.main:app \
  -k uvicorn.workers.UvicornWorker \
  -b 192.168.38.20:8000 \
  --workers 2
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now coderush-api
sudo systemctl status coderush-api
sudo ss -tulnp | grep 8000
```

Expected: backend listening on **192.168.38.20:8000** (not only 127.0.0.1).

Test from VM2:

```bash
curl http://192.168.38.20:8000/api/v1/health
```

Reboot VM2 once and confirm the service + DB come back alone (`systemctl status`).

---

## 6. VM1 — frontend build + Nginx

### 6.1 Build frontend (on laptop or on VM1)

On a machine with Node.js:

```bash
cd CodeRush----Hackthon-Hub/frontend
npm install
npm run build
```

Copy `frontend/dist` to VM1:

```bash
scp -r dist YOUR_USER@192.168.38.10:/tmp/coderush-dist
```

On VM1:

```bash
sudo mkdir -p /var/www/app
sudo rsync -a /tmp/coderush-dist/ /var/www/app/
sudo chown -R www-data:www-data /var/www/app
```

### 6.2 Nginx site (plain HTTP)

```bash
sudo apt update
sudo apt install -y nginx
sudo nano /etc/nginx/sites-available/lab
```

Paste exactly (Phase 2 style):

```nginx
server {
    listen 80 default_server;
    root /var/www/app;

    location / {
        try_files $uri /index.html;
    }

    location /api/ {
        proxy_pass http://api.lab.local:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable and reload:

```bash
sudo rm -f /etc/nginx/sites-enabled/default
sudo ln -s /etc/nginx/sites-available/lab /etc/nginx/sites-enabled/lab
sudo nginx -t
sudo systemctl enable --now nginx
sudo systemctl reload nginx
sudo ss -tulnp | grep ':80'
```

### 6.3 Integration tests from the host browser

Open: **http://192.168.38.10/**

- Login / register
- Submit form (3+ fields)
- View records list
- Health through Nginx:

```bash
curl http://192.168.38.10/api/v1/health
```

Expect VM2 hostname and `database_connected: true` (or `database: true` depending on JSON field — project uses `database_connected`).

### 6.4 Client IP through the proxy (evidence)

```bash
curl http://192.168.38.10/api/v1/whoami
```

On VM2, check backend logs: TCP client should be **192.168.38.10**; real laptop IP appears in **X-Real-IP** / **X-Forwarded-For**.

---

## 7. Evidence checklist (report)

- [ ] Addressing table with MACs (`ip link`) + default route (`ip route`)
- [ ] Connectivity: `ip addr`, `ip route`, `ip neigh`, ping both ways
- [ ] Name resolution: `/etc/hosts` on VM1 + `ping api.lab.local`
- [ ] Services: `sudo ss -tulnp` on both VMs (8000 on `.20`, 5432 on `127.0.0.1`)
- [ ] Browser on `http://192.168.38.10`: login, form, records
- [ ] `curl http://192.168.38.10/api/v1/health` shows VM2 + DB true
- [ ] `/whoami` via VM1 + log/header evidence for X-Real-IP
- [ ] After reboot, backend + PostgreSQL auto-start
- [ ] Every screenshot shows hostname in the prompt

---

## 8. Answers to Phase 2 questions (Q1–Q5)

Use these as report answers. Replace XX with **38** for your group.

### Q1. Network address, broadcast, usable hosts; how VM1 decides direct vs gateway?

- **Network address:** `192.168.38.0`
- **Broadcast address:** `192.168.38.255`
- **Usable hosts:** \(2^8 - 2 = 254\) (addresses `.1`–`.254`; `.0` network, `.255` broadcast)
- **Direct vs gateway:** Linux compares the destination IP to each interface’s subnet (IP AND netmask). If the destination is **on-link** (same subnet as an interface), VM1 sends **directly** (ARP then frame to the destination MAC). If not on-link, it would use the **default gateway**. On the lab NIC we configure **no gateway**, so lab traffic is only delivered on-link within `192.168.38.0/24`. Internet traffic (if needed) goes out the **NAT** interface, which typically has a hypervisor-provided gateway.

### Q2. Name lookup order (`nsswitch`); what changes with DNS?

Typical `/etc/nsswitch.conf` hosts line:

```
hosts:          files dns
```

Order: consult **`/etc/hosts` (files)** first, then **DNS**.  
With a DNS server configured (e.g. in netplan/`resolv.conf`), names **not** found in `/etc/hosts` are queried from DNS. In Phase 2, `api.lab.local` is resolved via **files** on VM1, so it works without a lab DNS server. Adding DNS would let many machines resolve names centrally, but would also introduce dependency on that DNS service and possible different results if hosts and DNS disagree (files still win if listed first).

### Q3. Listen on 127.0.0.1 vs 0.0.0.0 vs a specific IP?

| Bind address | Meaning |
|--------------|---------|
| `127.0.0.1` | Only local processes on that machine can connect |
| `0.0.0.0` | Listen on **all** IPv4 interfaces |
| Specific IP (e.g. `192.168.38.20`) | Listen only on that interface address |

**Our choices (per Phase 2):**
- **PostgreSQL:** `127.0.0.1:5432` — DB must not be exposed on the lab network; only the local FastAPI process connects.
- **FastAPI/gunicorn:** `192.168.38.20:8000` — reachable from VM1’s Nginx over the lab net, but not bound more broadly than needed. (Binding `0.0.0.0:8000` would also work on a dual-NIC VM but is wider than the specific lab IP.)

### Q4. Why does the backend see 192.168.38.10? Which header has the real client IP?

There are **two TCP connections**:
1. Laptop → Nginx on VM1 (`192.168.38.10`)
2. Nginx → FastAPI on VM2 (`192.168.38.20`)

For connection 2, the TCP source IP is **VM1** (`192.168.38.10`), so FastAPI’s `request.client.host` is VM1, not the laptop.  
Nginx forwards the original client with headers, especially:

- **`X-Real-IP`** — set to `$remote_addr` (laptop’s lab IP, e.g. `192.168.38.1`)
- **`X-Forwarded-For`** — chain of forwarding proxies / client IPs

### Q5. Why does the browser never talk to VM2 directly?

Architecture: the browser only talks to **VM1:80**. Nginx serves the Vue files and **proxies** `/api/` to `api.lab.local:8000` (VM2). Benefits / reasons:
- **Same origin** — frontend uses relative `/api/...` URLs; no CORS; cookie `SameSite` works cleanly.
- **Frontend never hard-codes VM2’s IP** — deployable without changing JS when backend location changes.
- **Single entry point** — host firewall / exposure limited to VM1’s HTTP; DB stays on VM2 localhost.
- Matches the course figure: laptop → VM1 → VM2.

---

## 9. Done when

- [ ] Frontend works through `http://192.168.38.10`
- [ ] VMs ping each other; static IPs + hostnames correct
- [ ] Health via VM1 shows DB connected on VM2
- [ ] Backend + PostgreSQL survive reboot via systemd
- [ ] Evidence screenshots collected
- [ ] Q1–Q5 answered in the report

---

## 10. Contact / code ownership notes

- Frontend + form `email` field + laptop Vite proxy: implemented on branch `phase2-frontend`
- Do not invent extra Phase 2 features beyond the PDF
- Phase 3 will add security / Docker — keep Phase 2 on **plain HTTP** (`COOKIE_SECURE=false`)
