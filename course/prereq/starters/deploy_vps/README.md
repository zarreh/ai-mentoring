# Deploy to your own server

Copy this folder into your app repository as `deploy/`, commit it, and follow
[T9](../../T9_Cloud_and_VPS.md) to prepare the server.

| File | Job |
|---|---|
| `compose.prod.yaml` | the API, the UI and the proxy; only the proxy is public |
| `Caddyfile` | HTTPS, the API password, the request size limit |
| `.env.example`, `caddy.env.example` | secrets, filled in **on the server only** |
| `deploy.sh v1.0.0` | build that tag, start it, wait for health checks, go back if they fail |
| `rollback.sh` | the previous version again |

It fits the reference app as it is. For your own app, change the `command:` and health check lines in
`compose.prod.yaml`. If your API file or route names differ, `/health` must still answer.

**The API password is not a call limit.** Also limit input length in your code, and set a monthly usage
limit on your OpenAI key.
