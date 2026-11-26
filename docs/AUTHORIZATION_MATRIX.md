# Authorization matrix

This matrix records the V1 access contract. `Web mutation` means a valid
HttpOnly session cookie plus its session-bound `X-CSRF-Token`. `Native` means an
explicit bearer token; an `Authorization` header never falls back to cookies.
Resource lookup failures use the same calm not-found response for absent and
unowned records.

| Operation | Anonymous Web | Anonymous native | Authenticated Web | Authenticated native | Ownership rule |
|---|---:|---:|---:|---:|---|
| Bootstrap anonymous session | create/rotate | create | create/rotate | create | rate-limited; response never exposes Web cookie |
| Analyze URL, QR, or message | Web mutation | bearer | Web mutation | bearer | retained only for resolved session |
| Investigator / Knowledge Check / Today You Learned | own session | own session | own session or saved user row | own session or saved user row | exact analysis ID plus session/user predicate |
| Submit Knowledge Check answer | Web mutation | bearer | Web mutation | bearer | own analysis; progress stored only for authenticated user |
| Register | public, rate-limited | public, rate-limited | public, rate-limited | public, rate-limited | generic response prevents enumeration |
| Login | cookie issued | bearer issued | cookie rotated | bearer issued | generic invalid-credential response |
| Current user | no | no | cookie | bearer | active, unexpired, non-revoked authenticated session |
| Logout | no | no | Web mutation | bearer | revokes only resolved session |
| Save analysis | no | no | Web mutation | bearer | exact authenticated-session owner, then user-owned |
| History list/detail | no | no | cookie | bearer | `saved_user_id` equals authenticated user |
| Progress | no | no | cookie | bearer | user ID from resolved session only |
| Transfer preview | after login via retained anonymous cookie | after login via separate anonymous bearer | cookie + anonymous cookie | bearer + separate anonymous bearer | exact anonymous session; selected list defaults empty |
| Transfer selected analyses | no | no | Web mutation + idempotency key | bearer + anonymous bearer + idempotency key | all selected rows must belong to the anonymous session |
| Password-reset request/complete | public, rate-limited | public, rate-limited | public, rate-limited | public, rate-limited | generic request response; one-time digest-bound code |
| Dormant email verification request/complete (not in V1 UI) | public code flow | public code flow | public code flow | public code flow | optional one-time digest-bound code; never gates normal account access |
| Account deletion | no | no | Web mutation + password | bearer + password | resolved user only; sessions and owned personal data removed |

Primary implementation: `accounts/api.py`, `accounts/service.py`,
`ownership/access.py`, `ownership/api.py`, `ownership/service.py`, and
`persistence/repositories.py`. Primary automated evidence is in
`backend/tests/integration/test_account_api.py` and
`backend/tests/integration/test_ownership_api.py`. The release gate adds
cross-user, expired-session, full deletion-cascade, and concurrent-deletion
coverage in `backend/tests/integration/test_security_regressions.py`.
