# mylibrary

A library management app (SCD project 2026-2027).

## Services (Docker Swarm stack)

| Service                                        | Role                                                                 |
| ---------------------------------------------- | -------------------------------------------------------------------- |
| `gateway` (Nginx)                            | single entry point on port 80, forwards `/api/` to library-service |
| `library-service` (Django + DRF, 3 replicas) | REST API                                                             |
| `keycloak`                                   | SSO / token issuer, port 8080                                        |
| `postgres`                                   | databases `library_db` and `keycloak_db`                         |
| `migrate`                                    | one-shot job that applies Django migrations                          |

## Run

```bash
cp .env.example .env    # then fill in real values
docker build -t mylibrary/library-service:dev backend
set -a; source .env; set +a
docker stack deploy -c docker-stack.yml mylibrary
docker service ls
```

## Demo accounts (Keycloak realm `mylibrary`)

| User  | Password | Role                |
| ----- | -------- | ------------------- |
| user1 | user1    | `base` (reader)   |
| user2 | user2    | `lib` (librarian) |
| user3 | user3    | `admin`          |

## API

| Endpoint            | Access                 |
| ------------------- | ---------------------- |
| `GET /api/me/`    | any authenticated user |
| `GET /api/users/` | `admin` only         |

## Tests

Helper that prints an access token for a demo user (password = username):

```bash
tok() { curl -s -X POST http://localhost:8080/realms/mylibrary/protocol/openid-connect/token -d grant_type=password -d client_id=mylibrary-web -d username=$1 -d password=$1 | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])"; }
```

| # | Test | Expected |
| - | ---- | -------- |
| 1 | no token | `401` + `WWW-Authenticate: Bearer realm="mylibrary"` |
| 2 | user1 → `/api/me/` | `200`, `"role":"base"` |
| 3 | user1 → `/api/users/` | `403` |
| 4 | user3 (admin) → `/api/users/` | `200`, list of users |

```bash
curl -i http://localhost/api/me/
curl -s -H "Authorization: Bearer $(tok user1)" http://localhost/api/me/
curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $(tok user1)" http://localhost/api/users/
curl -s -H "Authorization: Bearer $(tok user3)" http://localhost/api/users/
```

## AI assistance

Written with AI assistance (Claude) and reviewed by me:

- `backend/accounts/authentication.py`
- `nginx/nginx.conf`
- the `psql` block in `postgres/init/01-keycloak.sh`
- this README
