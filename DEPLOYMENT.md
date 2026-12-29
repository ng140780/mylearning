# MyLearning deployment preparation

This guide prepares a standard Linux deployment using PostgreSQL, Django,
Gunicorn, Nginx, and the existing Vite-built React frontend. **Nothing in this
guide means the application has been deployed or verified on a production
host.** Replace every example hostname and credential before use.

## Deployment shape

```text
Browser -- HTTPS --> Nginx
                       |-- /             -> frontend/dist
                       |-- /api/, /admin -> Gunicorn -> Django REST Framework
                       |-- /static/      -> Django collectstatic output
                       `-- /media/       -> public learning-resource uploads
                                                    |
                                                    `-> PostgreSQL
```

Learner submission files are stored under `PRIVATE_MEDIA_ROOT` and must never
be exposed as an Nginx alias. They are downloaded through the authenticated
`/api/activities/submission-files/{id}/` endpoint, which checks ownership or
staff access. The Nginx example intentionally serves only `MEDIA_ROOT`.

## Prepare the server

1. Install a supported Python runtime, Node.js/npm, PostgreSQL, and Nginx.
   Use the Python version validated for this checkout, or run the full tests
   and dependency compatibility checks for the server's chosen version.
2. Create a dedicated Linux service user and an isolated PostgreSQL role and
   database. Enter a unique database password at the interactive prompt:

   ```bash
   sudo -u postgres createuser --pwprompt mylearning
   sudo -u postgres createdb --owner=mylearning mylearning
   ```

3. Check out the reviewed release under `/srv/mylearning`. Create the backend
   virtual environment and install the pinned Python dependencies:

   ```bash
   cd /srv/mylearning/backend
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   ```

4. Install frontend dependencies from the lockfile and create the static
   production bundle:

   ```bash
   cd /srv/mylearning/frontend
   npm ci
   npm run build
   ```

5. Create protected writable directories for public media, private
   submissions, and static output. Keep private submissions inaccessible to
   the Nginx user:

   ```text
   /srv/mylearning/backend/media
   /srv/mylearning/backend/staticfiles
   /srv/mylearning/private-media
   ```

The service account needs write permission to all three application data
directories. Nginx needs read permission for the frontend bundle, static
output, and public media only. It must not be able to serve the private-media
directory.

## Configure production environment

Copy [`backend/production.env.example`](./backend/production.env.example) to a
root-owned, mode-0600 file such as
`/etc/mylearning/mylearning.env`. Do not put live values in the repository or
in a shell command that will be saved in history.

Generate a unique Django secret key on the server and store it in that
protected environment file:

```bash
cd /srv/mylearning/backend
.venv/bin/python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
```

Replace the example database password, hostname, allowed host, and CSRF origin.
Set `DEBUG=false`. When frontend and API are served from one origin, leave
`CORS_ALLOWED_ORIGINS` empty; if they are split across origins, list only the
exact trusted HTTPS origins. Wildcard CORS and wildcard allowed hosts are
rejected.

The production settings enable HTTPS redirects and secure session/CSRF
cookies by default. `TRUST_PROXY_SSL_HEADER=true` is appropriate only when
Nginx is the trusted TLS-terminating proxy and overwrites
`X-Forwarded-Proto` as shown in the example. Keep HSTS disabled until HTTPS is
verified for the final host. Enable HSTS (and subdomain/preload options only
when every affected host is HTTPS-only) as a deliberate, separately reviewed
change.

## Apply database and static files

Run management commands as the application service user with the production
environment loaded by systemd or the deployment secret manager:

```bash
cd /srv/mylearning/backend
.venv/bin/python manage.py check
.venv/bin/python manage.py migrate --noinput
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/python manage.py load_demo_data
```

`load_demo_data` idempotently loads the sample course, pathways, and programme
structures. It creates no learner account, password, or sample activity.
Create staff accounts through a controlled administrative procedure; never
ship a default credential.

## Configure Gunicorn and Nginx

- Review [`deployment/mylearning.service.example`](./deployment/mylearning.service.example),
  adjust paths/user/group, install it under `/etc/systemd/system/`, then run
  `systemctl daemon-reload` and enable/start the service.
- Obtain and validate TLS certificates for the real hostname before enabling
  the HTTPS server block.
- Review [`deployment/nginx.conf.example`](./deployment/nginx.conf.example),
  replace the hostname and certificate paths, install it in the server's
  Nginx configuration directory, and run `nginx -t` before reloading Nginx.
- Ensure the reverse proxy forwards the original host and sets
  `X-Forwarded-Proto` itself. Do not trust a client-supplied forwarding header.
- Do not add a location or alias for `PRIVATE_MEDIA_ROOT`.

The API and React frontend should use the same public origin so session
cookies and CSRF protection remain same-site. The Vite proxy in
`frontend/vite.config.ts` is development-only; production API requests use
same-origin `/api/` paths.

## Health checks and logs

- `GET /api/health/live/` reports whether Django can answer a request.
- `GET /api/health/ready/` also executes a database query and returns HTTP 503
  if PostgreSQL is unavailable.
- Monitor the systemd service, Nginx, PostgreSQL, disk space, backup age, and
  repeated 4xx/5xx responses. Configure alerting with the chosen hosting
  platform; this repository does not provision monitoring.
- Inspect application logs with `journalctl -u mylearning.service` and Nginx
  access/error logs. Avoid recording passwords, CSRF/session cookies,
  submitted file contents, or other sensitive learner data.

## Backup and restore

Back up the PostgreSQL database and both public and private media. Store
encrypted copies off the application host, restrict access, set retention
periods, and perform restore drills. The application does not currently
automate backup scheduling or encryption.

Use a protected PostgreSQL password file or an approved secret manager rather
than putting a password directly in the command line. For example, with
`PGPASSFILE` configured:

```bash
pg_dump --format=custom --host=127.0.0.1 --username=mylearning \
  --dbname=mylearning --file=/secure-backups/mylearning.dump
tar --create --gzip --file=/secure-backups/mylearning-public-media.tar.gz \
  -C /srv/mylearning/backend media
tar --create --gzip --file=/secure-backups/mylearning-private-media.tar.gz \
  -C /srv/mylearning private-media
```

To restore, create a separate empty database and restore there first:

```bash
createdb --owner=mylearning mylearning_restore_check
pg_restore --no-owner --role=mylearning \
  --dbname=mylearning_restore_check /secure-backups/mylearning.dump
```

Restore the public and private media archives to their configured paths with
the expected service-user permissions, then verify the restored application
against that separate database. Do not test restore commands against the live
database.

## Pre-deployment checklist

- [ ] Reviewed source and a specific release commit; no unreviewed local edits.
- [ ] Secret key and database credentials generated and stored outside Git.
- [ ] `DEBUG=false`; host list is exact and contains no wildcard.
- [ ] HTTPS certificate, redirect, trusted proxy, CSRF origin, and secure
      cookies verified on the real host.
- [ ] HSTS remains disabled until its host/subdomain policy is confirmed.
- [ ] PostgreSQL least-privilege role, migration, backup, and restore drill
      verified.
- [ ] Static files collected; public media paths reviewed.
- [ ] Private submission storage permissions checked; no Nginx alias exists.
- [ ] Staff accounts secured; no default credentials or sample learner
      accounts exist.
- [ ] `/api/health/live/` and `/api/health/ready/` monitored.
- [ ] Logs, disk monitoring, backup retention, incident response, and
      dependency-update ownership agreed.
- [ ] Full backend/frontend tests, lint, migration checks, and production
      build rerun on the release.

## Current deployment limitations

No hosting provider, DNS, production TLS endpoint, production PostgreSQL
instance, backup schedule, or monitoring service has been configured or tested.
The deployment examples are templates; host-specific permissions, TLS,
restore operations, load, and operational procedures must be validated before
claiming production readiness.
