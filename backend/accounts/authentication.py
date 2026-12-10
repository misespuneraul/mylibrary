import jwt
from django.conf import settings
from django.contrib.auth.hashers import make_password
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from accounts.models import User

_jwks_client = None


def get_jwks_client():
    # Created once per process; PyJWKClient caches Keycloak's public keys
    # and re-fetches them when it sees an unknown "kid" (key rotation).
    global _jwks_client
    if _jwks_client is None:
        _jwks_client = jwt.PyJWKClient(settings.KEYCLOAK_JWKS_URL)
    return _jwks_client

class KeycloakJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None  # anonymous; permission classes decide (-> 401)
        token = header.removeprefix("Bearer ").strip()

        try:
            signing_key = get_jwks_client().get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],  # never trust the token's own "alg"
                audience=settings.KEYCLOAK_AUDIENCE,
                issuer=settings.KEYCLOAK_ISSUER,
            )
        except jwt.PyJWTError as exc:  # also covers PyJWKClientError
            raise AuthenticationFailed(f"Invalid token: {exc}")

        user = sync_user(claims)
        if not user.is_active:
            raise AuthenticationFailed("User is disabled.")
        return (user, claims)

    def authenticate_header(self, request):
        # Makes DRF answer 401 (not 403) when credentials are missing/invalid.
        return 'Bearer realm="mylibrary"'


ROLE_PRIORITY = [User.Role.ADMIN, User.Role.LIB, User.Role.USER]


def role_from_claims(claims):
    roles = claims.get("realm_access", {}).get("roles", [])
    for role in ROLE_PRIORITY:  # strongest role wins
        if role in roles:
            return role
    return User.Role.USER


def sync_user(claims):
    fields = {
        "username": claims.get("preferred_username", claims["sub"]),
        "email": claims.get("email", ""),
        "first_name": claims.get("given_name", ""),
        "last_name": claims.get("family_name", ""),
        "role": role_from_claims(claims),
    }
    # Looks the user up by keycloak_sub: updates on every login, creates on the first.
    # If two replicas create the same new user at once, the UNIQUE constraint makes
    # one INSERT fail and update_or_create retries as an update.
    user, _created = User.objects.update_or_create(
        keycloak_sub=claims["sub"],
        defaults=fields,
        create_defaults={**fields, "password": make_password(None)},
    )
    return user