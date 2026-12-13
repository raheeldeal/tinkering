# API docs
GET /api/stock?sku=house-blend  returns JSON {"sku","in_stock","price_usd"}
Without payment the server answers 402 with a price. Pay, then retry with header X-Payment.
