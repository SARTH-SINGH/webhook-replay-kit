# Examples

Synthetic fixtures (fake data, signed with the demo secret
`demo-test-secret` — never use it for anything real):

- `shopify-order-created.json` — Shopify `orders/create`
- `github-push.json` — GitHub `push`

Try them:

```bash
export DEMO_SECRET="demo-test-secret"
webhook-replay inspect examples/shopify-order-created.json
webhook-replay verify examples/shopify-order-created.json --secret-env DEMO_SECRET
```
