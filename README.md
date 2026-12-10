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

Get a token, then call the API:

```bash
curl -s -X POST http://localhost:8080/realms/mylibrary/protocol/openid-connect/token \
  -d grant_type=password -d client_id=mylibrary-web -d username=user1 -d password=user1
curl -H "Authorization: Bearer <access_token>" http://localhost/api/me/
```

## AI assistance

Written with AI assistance (Claude) and reviewed by me:

- `backend/accounts/authentication.py`
- `nginx/nginx.conf`
- the `psql` block in `postgres/init/01-keycloak.sh`
- this README
