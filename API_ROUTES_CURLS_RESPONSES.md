# API Routes, cURL, and Response Reference

Auto-generated from `openapi.json` using `manage.py spectacular`.

- Base URL used in examples: `http://localhost:8000`
- Replace `YOUR_JWT_TOKEN` with a valid bearer token where required.

## `/api/v1/attendance/iot/checkin/`

### `POST` - attendance_iot_checkin_create

```bash
curl -X POST 'http://localhost:8000/api/v1/attendance/iot/checkin/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/attendance/iot/checkout/`

### `POST` - attendance_iot_checkout_create

```bash
curl -X POST 'http://localhost:8000/api/v1/attendance/iot/checkout/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/attendance/labs/{lab_id}/`

### `GET` - attendance_labs_list

```bash
curl -X GET 'http://localhost:8000/api/v1/attendance/labs/{lab_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "user": {},
      "lab_user": 0,
      "check_in_at": "2026-01-01T00:00:00Z",
      "check_out_at": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "approved_by": 0,
      "approved_at": "2026-01-01T00:00:00Z",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/attendance/labs/{lab_id}/{id}/approve/`

### `PATCH` - attendance_labs_approve_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/attendance/labs/{lab_id}/{id}/approve/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/attendance/me/`

### `GET` - attendance_me_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/attendance/me/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `POST` - attendance_me_create

```bash
curl -X POST 'http://localhost:8000/api/v1/attendance/me/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/attendance/me/{id}/`

### `PATCH` - attendance_me_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/attendance/me/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/billing/organisations/{org_id}/subscriptions/`

### `GET` - billing_organisations_subscriptions_list

```bash
curl -X GET 'http://localhost:8000/api/v1/billing/organisations/{org_id}/subscriptions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "plan": {},
      "status": {},
      "provider": "string",
      "provider_subscription_id": "string",
      "starts_at": "2026-01-01T00:00:00Z",
      "ends_at": "2026-01-01T00:00:00Z",
      "next_billing_at": "2026-01-01T00:00:00Z",
      "cancelled_at": "2026-01-01T00:00:00Z",
      "cancellation_reason": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/billing/plans/`

### `GET` - billing_plans_list

```bash
curl -X GET 'http://localhost:8000/api/v1/billing/plans/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
[
  {
    "id": 0,
    "name": "string",
    "description": "string",
    "amount": 0,
    "currency": "string",
    "billing_period": "string",
    "is_active": true,
    "is_public": true,
    "entitlements": [
      {
        "id": 0,
        "resource_type": "LAB",
        "quantity": 0
      }
    ]
  }
]
```

## `/api/v1/billing/subscriptions/{sub_id}/invoices/`

### `GET` - billing_subscriptions_invoices_list

```bash
curl -X GET 'http://localhost:8000/api/v1/billing/subscriptions/{sub_id}/invoices/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "provider_invoice_id": "string",
      "status": "string",
      "amount": 0,
      "currency": "string",
      "issued_at": "2026-01-01T00:00:00Z",
      "paid_at": "2026-01-01T00:00:00Z",
      "short_url": "string",
      "billing_start": "2026-01-01",
      "billing_end": "2026-01-01"
    }
  ]
}
```

## `/api/v1/iam/permissions/`

### `GET` - iam_permissions_list

```bash
curl -X GET 'http://localhost:8000/api/v1/iam/permissions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
[
  {
    "id": 0,
    "codename": "string",
    "name": "string",
    "module": "INVENTORY",
    "description": "string"
  }
]
```

## `/api/v1/iam/{org_id}/roles/`

### `GET` - iam_roles_list

```bash
curl -X GET 'http://localhost:8000/api/v1/iam/{org_id}/roles/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
[
  {
    "id": 0,
    "name": "string",
    "description": "string",
    "is_system": true,
    "permissions": "string",
    "created_at": "2026-01-01T00:00:00Z"
  }
]
```

## `/api/v1/iam/{org_id}/roles/{id}/`

### `GET` - iam_roles_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/iam/{org_id}/roles/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "name": "string",
  "description": "string",
  "is_system": true,
  "permissions": "string",
  "created_at": "2026-01-01T00:00:00Z"
}
```

## `/api/v1/iam/{org_id}/roles/{id}/permissions/`

### `DELETE` - iam_roles_permissions_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/iam/{org_id}/roles/{id}/permissions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `POST` - iam_roles_permissions_create

```bash
curl -X POST 'http://localhost:8000/api/v1/iam/{org_id}/roles/{id}/permissions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/inventory/labs/{lab_id}/cart/`

### `GET` - inventory_labs_cart_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/cart/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `POST` - inventory_labs_cart_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/cart/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `PUT` - inventory_labs_cart_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/cart/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/inventory/labs/{lab_id}/cart/checkout/`

### `POST` - inventory_labs_cart_checkout_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/cart/checkout/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/inventory/labs/{lab_id}/cart/{id}/`

### `DELETE` - inventory_labs_cart_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/cart/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/inventory/labs/{lab_id}/categories/`

### `GET` - inventory_labs_categories_list

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "parent": 0,
      "name": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - inventory_labs_categories_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "parent": 0,
  "name": "string"
}'
```

- Example response status: `201`

```json
{
  "parent": 0,
  "name": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/categories/{id}/`

### `DELETE` - inventory_labs_categories_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - inventory_labs_categories_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "parent": 0,
  "name": "string",
  "created_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - inventory_labs_categories_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "parent": 0,
  "name": "string"
}'
```

- Example response status: `200`

```json
{
  "parent": 0,
  "name": "string"
}
```

### `PUT` - inventory_labs_categories_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/categories/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "parent": 0,
  "name": "string"
}'
```

- Example response status: `200`

```json
{
  "parent": 0,
  "name": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/items/`

### `GET` - inventory_labs_items_list

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "category": 0,
      "unit": 0,
      "name": "string",
      "sku": "string",
      "description": "string",
      "type": "REUSABLE",
      "quantity": "string",
      "threshold": "string",
      "image_url": "string",
      "is_active": true,
      "attributes": [
        {
          "id": 0,
          "key": "string",
          "value": "string",
          "created_at": "2026-01-01T00:00:00Z"
        }
      ],
      "is_below_threshold": true,
      "unit_symbol": "string",
      "unit_name": "string",
      "pending_reserved": "string",
      "available_quantity": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - inventory_labs_items_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}'
```

- Example response status: `201`

```json
{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/items/{id}/`

### `DELETE` - inventory_labs_items_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - inventory_labs_items_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "quantity": "string",
  "threshold": "string",
  "image_url": "string",
  "is_active": true,
  "attributes": [
    {
      "id": 0,
      "key": "string",
      "value": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ],
  "is_below_threshold": true,
  "unit_symbol": "string",
  "unit_name": "string",
  "pending_reserved": "string",
  "available_quantity": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - inventory_labs_items_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}
```

### `PUT` - inventory_labs_items_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "category": 0,
  "unit": 0,
  "name": "string",
  "sku": "string",
  "description": "string",
  "type": "REUSABLE",
  "threshold": "string",
  "image_url": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/items/{id}/adjust/`

### `POST` - inventory_labs_items_adjust_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/adjust/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/inventory/labs/{lab_id}/items/{id}/movements/`

### `GET` - inventory_labs_items_movements_list

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/items/{id}/movements/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "item": 0,
      "type": "IN",
      "quantity": "string",
      "note": "string",
      "reference": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "created_by": 0
    }
  ]
}
```

## `/api/v1/inventory/labs/{lab_id}/unit-conversions/`

### `GET` - inventory_labs_unit_conversions_list

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "from_unit": 0,
      "to_unit": 0,
      "from_unit_symbol": "string",
      "to_unit_symbol": "string",
      "factor": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - inventory_labs_unit_conversions_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}'
```

- Example response status: `201`

```json
{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/unit-conversions/{id}/`

### `DELETE` - inventory_labs_unit_conversions_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - inventory_labs_unit_conversions_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "from_unit": 0,
  "to_unit": 0,
  "from_unit_symbol": "string",
  "to_unit_symbol": "string",
  "factor": "string",
  "created_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - inventory_labs_unit_conversions_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}'
```

- Example response status: `200`

```json
{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}
```

### `PUT` - inventory_labs_unit_conversions_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/unit-conversions/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}'
```

- Example response status: `200`

```json
{
  "from_unit": 0,
  "to_unit": 0,
  "factor": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/units/`

### `GET` - inventory_labs_units_list

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "name": "string",
      "symbol": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - inventory_labs_units_create

```bash
curl -X POST 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "symbol": "string"
}'
```

- Example response status: `201`

```json
{
  "name": "string",
  "symbol": "string"
}
```

## `/api/v1/inventory/labs/{lab_id}/units/{id}/`

### `DELETE` - inventory_labs_units_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - inventory_labs_units_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "name": "string",
  "symbol": "string",
  "created_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - inventory_labs_units_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "symbol": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "symbol": "string"
}
```

### `PUT` - inventory_labs_units_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/inventory/labs/{lab_id}/units/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "symbol": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "symbol": "string"
}
```

## `/api/v1/labs/available/`

### `GET` - labs_available_list

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/available/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "organisation": 0,
      "name": "string",
      "description": "string",
      "phone": "string",
      "address": {},
      "is_active": true,
      "image_url": "string",
      "booking_enabled": true,
      "slot_duration_minutes": 0,
      "no_show_grace_minutes": 0,
      "booking_window_start": "string",
      "booking_window_end": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/labs/organisations/{org_id}/labs/`

### `GET` - labs_organisations_labs_list

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "organisation": 0,
      "name": "string",
      "description": "string",
      "phone": "string",
      "address": {},
      "is_active": true,
      "image_url": "string",
      "booking_enabled": true,
      "slot_duration_minutes": 0,
      "no_show_grace_minutes": 0,
      "booking_window_start": "string",
      "booking_window_end": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - labs_organisations_labs_create

```bash
curl -X POST 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}'
```

- Example response status: `201`

```json
{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/`

### `DELETE` - labs_organisations_labs_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - labs_organisations_labs_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "organisation": 0,
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "is_active": true,
  "image_url": "string",
  "booking_enabled": true,
  "slot_duration_minutes": 0,
  "no_show_grace_minutes": 0,
  "booking_window_start": "string",
  "booking_window_end": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - labs_organisations_labs_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}
```

### `PUT` - labs_organisations_labs_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "description": "string",
  "phone": "string",
  "address": {},
  "image_url": "string"
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/booking-policy/`

### `GET` - labs_organisations_labs_booking_policy_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/booking-policy/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `PATCH` - labs_organisations_labs_booking_policy_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/booking-policy/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/`

### `GET` - labs_organisations_labs_members_list

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "user": {},
      "role": {},
      "can_manage_inventory": true,
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/add/`

### `POST` - labs_organisations_labs_members_add_create

```bash
curl -X POST 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/add/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/{lab_user_id}/remove/`

### `DELETE` - labs_organisations_labs_members_remove_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/members/{lab_user_id}/remove/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/labs/organisations/{org_id}/labs/{lab_id}/my-permissions/`

### `GET` - labs_organisations_labs_my_permissions_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/organisations/{org_id}/labs/{lab_id}/my-permissions/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/labs/{lab_id}/join-request/`

### `POST` - labs_join_request_create

```bash
curl -X POST 'http://localhost:8000/api/v1/labs/{lab_id}/join-request/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/labs/{lab_id}/users/{lab_user_id}/rfids/`

### `GET` - labs_users_rfids_list

```bash
curl -X GET 'http://localhost:8000/api/v1/labs/{lab_id}/users/{lab_user_id}/rfids/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "rfid_uid": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - labs_users_rfids_create

```bash
curl -X POST 'http://localhost:8000/api/v1/labs/{lab_id}/users/{lab_user_id}/rfids/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "rfid_uid": "string"
}'
```

- Example response status: `201`

```json
{
  "rfid_uid": "string"
}
```

## `/api/v1/labs/{lab_id}/users/{lab_user_id}/rfids/{id}/`

### `DELETE` - labs_users_rfids_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/labs/{lab_id}/users/{lab_user_id}/rfids/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/iot/consume/`

### `POST` - machines_iot_consume_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/iot/consume/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/iot/provision/`

### `POST` - machines_iot_provision_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/iot/provision/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/iot/status/`

### `GET` - machines_iot_status_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/iot/status/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/`

### `GET` - machines_labs_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "name": "string",
      "description": "string",
      "status": "ACTIVE",
      "image_url": "string",
      "model_number": "string",
      "serial_number": "string",
      "purchased_at": "2026-01-01",
      "api_key": "string",
      "attributes": [
        {
          "id": 0,
          "key": "string",
          "value": "string",
          "created_at": "2026-01-01T00:00:00Z"
        }
      ],
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - machines_labs_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/labs/{lab_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}'
```

- Example response status: `201`

```json
{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}
```

## `/api/v1/machines/labs/{lab_id}/reservations/`

### `GET` - machines_labs_reservations_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/reservations/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "machine": 0,
      "project": 0,
      "booked_from": "2026-01-01T00:00:00Z",
      "booked_till": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "machine_name": "string",
      "project_title": "string",
      "machine_detail": {},
      "materials": [
        {}
      ],
      "material_details": "string",
      "requested_by_name": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/`

### `DELETE` - machines_labs_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - machines_labs_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "name": "string",
  "description": "string",
  "status": "ACTIVE",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01",
  "api_key": "string",
  "attributes": [
    {
      "id": 0,
      "key": "string",
      "value": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ],
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - machines_labs_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}
```

### `PUT` - machines_labs_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "description": "string",
  "image_url": "string",
  "model_number": "string",
  "serial_number": "string",
  "purchased_at": "2026-01-01"
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/api-key/`

### `GET` - machines_labs_api_key_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/api-key/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `POST` - machines_labs_api_key_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/api-key/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/attributes/`

### `POST` - machines_labs_attributes_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/attributes/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/iot-config/`

### `GET` - machines_labs_iot_config_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/iot-config/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/iot-device/`

### `GET` - machines_labs_iot_device_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/iot-device/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/iot-install/`

### `GET` - machines_labs_iot_install_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/iot-install/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/logs/`

### `GET` - machines_labs_logs_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/logs/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "previous_status": {},
      "new_status": {},
      "notes": "string",
      "reference": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "created_by": 0
    }
  ]
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/reservations/`

### `GET` - machines_labs_reservations_list_2

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/reservations/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "machine": 0,
      "project": 0,
      "booked_from": "2026-01-01T00:00:00Z",
      "booked_till": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "machine_name": "string",
      "project_title": "string",
      "machine_detail": {},
      "materials": [
        {}
      ],
      "material_details": "string",
      "requested_by_name": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - machines_labs_reservations_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/reservations/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "id": 0,
  "machine": 0,
  "project": 0,
  "booked_from": "2026-01-01T00:00:00Z",
  "booked_till": "2026-01-01T00:00:00Z",
  "status": {},
  "notes": "string",
  "machine_name": "string",
  "project_title": "string",
  "machine_detail": {},
  "materials": [
    {}
  ],
  "material_details": "string",
  "requested_by_name": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}'
```

- Example response status: `201`

```json
{
  "id": 0,
  "machine": 0,
  "project": 0,
  "booked_from": "2026-01-01T00:00:00Z",
  "booked_till": "2026-01-01T00:00:00Z",
  "status": {},
  "notes": "string",
  "machine_name": "string",
  "project_title": "string",
  "machine_detail": {},
  "materials": [
    {}
  ],
  "material_details": "string",
  "requested_by_name": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/reservations/current/`

### `GET` - machines_labs_reservations_current_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/reservations/current/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "machine": 0,
      "project": 0,
      "booked_from": "2026-01-01T00:00:00Z",
      "booked_till": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "machine_name": "string",
      "project_title": "string",
      "machine_detail": {},
      "materials": [
        {}
      ],
      "material_details": "string",
      "requested_by_name": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/machines/labs/{lab_id}/{machine_id}/status/`

### `PATCH` - machines_labs_status_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/machines/labs/{lab_id}/{machine_id}/status/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/reservations/me/`

### `GET` - machines_reservations_me_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/reservations/me/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "machine": 0,
      "project": 0,
      "booked_from": "2026-01-01T00:00:00Z",
      "booked_till": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "machine_name": "string",
      "project_title": "string",
      "machine_detail": {},
      "materials": [
        {}
      ],
      "material_details": "string",
      "requested_by_name": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/machines/reservations/pending/`

### `GET` - machines_reservations_pending_list

```bash
curl -X GET 'http://localhost:8000/api/v1/machines/reservations/pending/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "machine": 0,
      "project": 0,
      "booked_from": "2026-01-01T00:00:00Z",
      "booked_till": "2026-01-01T00:00:00Z",
      "status": {},
      "notes": "string",
      "machine_name": "string",
      "project_title": "string",
      "machine_detail": {},
      "materials": [
        {}
      ],
      "material_details": "string",
      "requested_by_name": "string",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/machines/reservations/{id}/action/`

### `PATCH` - machines_reservations_action_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/machines/reservations/{id}/action/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/machines/reservations/{id}/consume/`

### `POST` - machines_reservations_consume_create

```bash
curl -X POST 'http://localhost:8000/api/v1/machines/reservations/{id}/consume/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/organisations/`

### `GET` - organisations_list

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "name": "string",
      "slug": "string",
      "description": "string",
      "phone": "string",
      "website": "string",
      "address": {},
      "is_active": true,
      "logo_url": "string",
      "is_admin": true,
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - organisations_create

```bash
curl -X POST 'http://localhost:8000/api/v1/organisations/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}'
```

- Example response status: `201`

```json
{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}
```

## `/api/v1/organisations/invites/{token}/accept/`

### `POST` - organisations_invites_accept_create

```bash
curl -X POST 'http://localhost:8000/api/v1/organisations/invites/{token}/accept/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/organisations/{org_id}/`

### `DELETE` - organisations_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/organisations/{org_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - organisations_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/{org_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "is_active": true,
  "logo_url": "string",
  "is_admin": true,
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - organisations_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/organisations/{org_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}
```

### `PUT` - organisations_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/organisations/{org_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}'
```

- Example response status: `200`

```json
{
  "name": "string",
  "slug": "string",
  "description": "string",
  "phone": "string",
  "website": "string",
  "address": {},
  "logo_url": "string"
}
```

## `/api/v1/organisations/{org_id}/bulk-users/import/`

### `POST` - organisations_bulk_users_import_create

```bash
curl -X POST 'http://localhost:8000/api/v1/organisations/{org_id}/bulk-users/import/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/organisations/{org_id}/invites/`

### `GET` - organisations_invites_list

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/{org_id}/invites/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "email": "user@example.com",
      "status": {},
      "token": "string",
      "lab": 0,
      "role": 0,
      "can_manage_inventory": true,
      "expires_at": "2026-01-01T00:00:00Z",
      "accepted_at": "2026-01-01T00:00:00Z",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - organisations_invites_create

```bash
curl -X POST 'http://localhost:8000/api/v1/organisations/{org_id}/invites/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "email": "user@example.com",
  "lab": 0,
  "role": 0,
  "can_manage_inventory": true
}'
```

- Example response status: `201`

```json
{
  "email": "user@example.com",
  "lab": 0,
  "role": 0,
  "can_manage_inventory": true
}
```

## `/api/v1/organisations/{org_id}/invites/{id}/`

### `DELETE` - organisations_invites_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/organisations/{org_id}/invites/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - organisations_invites_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/{org_id}/invites/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "email": "user@example.com",
  "status": {},
  "token": "string",
  "lab": 0,
  "role": 0,
  "can_manage_inventory": true,
  "expires_at": "2026-01-01T00:00:00Z",
  "accepted_at": "2026-01-01T00:00:00Z",
  "created_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - organisations_invites_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/organisations/{org_id}/invites/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "lab": 0,
  "role": 0
}'
```

- Example response status: `200`

```json
{
  "lab": 0,
  "role": 0
}
```

### `PUT` - organisations_invites_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/organisations/{org_id}/invites/{id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "lab": 0,
  "role": 0
}'
```

- Example response status: `200`

```json
{
  "lab": 0,
  "role": 0
}
```

## `/api/v1/organisations/{org_id}/join-requests/`

### `GET` - organisations_join_requests_list

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/{org_id}/join-requests/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "user": {},
      "lab": 0,
      "status": {},
      "message": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - organisations_join_requests_create

```bash
curl -X POST 'http://localhost:8000/api/v1/organisations/{org_id}/join-requests/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "id": 0,
  "user": {},
  "lab": 0,
  "status": {},
  "message": "string",
  "created_at": "2026-01-01T00:00:00Z"
}'
```

- Example response status: `201`

```json
{
  "id": 0,
  "user": {},
  "lab": 0,
  "status": {},
  "message": "string",
  "created_at": "2026-01-01T00:00:00Z"
}
```

## `/api/v1/organisations/{org_id}/join-requests/{id}/`

### `PATCH` - organisations_join_requests_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/organisations/{org_id}/join-requests/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/organisations/{org_id}/members/`

### `GET` - organisations_members_list

```bash
curl -X GET 'http://localhost:8000/api/v1/organisations/{org_id}/members/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "user": {},
      "is_admin": true,
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/organisations/{org_id}/members/{id}/`

### `DELETE` - organisations_members_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/organisations/{org_id}/members/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/projects/labs/{lab_id}/`

### `GET` - projects_labs_list

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/labs/{lab_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "lab": 0,
      "title": "string",
      "description": "string",
      "priority": "low",
      "status": "ACTIVE",
      "start_date": "2026-01-01",
      "end_date": "2026-01-01",
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - projects_labs_create

```bash
curl -X POST 'http://localhost:8000/api/v1/projects/labs/{lab_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}'
```

- Example response status: `201`

```json
{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}
```

## `/api/v1/projects/labs/{lab_id}/{project_id}/`

### `DELETE` - projects_labs_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - projects_labs_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "lab": 0,
  "title": "string",
  "description": "string",
  "priority": "low",
  "status": "ACTIVE",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - projects_labs_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}'
```

- Example response status: `200`

```json
{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}
```

### `PUT` - projects_labs_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}'
```

- Example response status: `200`

```json
{
  "title": "string",
  "description": "string",
  "start_date": "2026-01-01",
  "end_date": "2026-01-01"
}
```

## `/api/v1/projects/labs/{lab_id}/{project_id}/members/`

### `GET` - projects_labs_members_list

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/members/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "user": {},
      "is_owner": true,
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/projects/labs/{lab_id}/{project_id}/orders/`

### `GET` - projects_labs_orders_list

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "project": 0,
      "number": "string",
      "status": "NEW",
      "notes": "string",
      "lines": [
        {
          "id": 0,
          "inventory_item": 0,
          "item_name": "string",
          "unit_symbol": "string",
          "quantity": "string",
          "fulfilled_qty": "string",
          "unit_price": "string",
          "created_at": "2026-01-01T00:00:00Z"
        }
      ],
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `POST` - projects_labs_orders_create

```bash
curl -X POST 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}'
```

- Example response status: `201`

```json
{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/projects/labs/{lab_id}/{project_id}/orders/{order_id}/`

### `DELETE` - projects_labs_orders_destroy

```bash
curl -X DELETE 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/{order_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `204`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `GET` - projects_labs_orders_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/{order_id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "project": 0,
  "number": "string",
  "status": "NEW",
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ],
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - projects_labs_orders_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/{order_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}'
```

- Example response status: `200`

```json
{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

### `PUT` - projects_labs_orders_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/projects/labs/{lab_id}/{project_id}/orders/{order_id}/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}'
```

- Example response status: `200`

```json
{
  "notes": "string",
  "lines": [
    {
      "id": 0,
      "inventory_item": 0,
      "item_name": "string",
      "unit_symbol": "string",
      "quantity": "string",
      "fulfilled_qty": "string",
      "unit_price": "string",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/projects/orders/lines/{id}/returns/`

### `POST` - projects_orders_lines_returns_create

```bash
curl -X POST 'http://localhost:8000/api/v1/projects/orders/lines/{id}/returns/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "id": 0,
  "project_order_line": 0,
  "returned_quantity": "string",
  "returned_at": "2026-01-01T00:00:00Z",
  "returned_by": 0,
  "notes": "string"
}'
```

- Example response status: `201`

```json
{
  "id": 0,
  "project_order_line": 0,
  "returned_quantity": "string",
  "returned_at": "2026-01-01T00:00:00Z",
  "returned_by": 0,
  "notes": "string"
}
```

## `/api/v1/projects/orders/me/`

### `GET` - projects_orders_me_list

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/orders/me/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "project": 0,
      "number": "string",
      "status": "NEW",
      "notes": "string",
      "lines": [
        {
          "id": 0,
          "inventory_item": 0,
          "item_name": "string",
          "unit_symbol": "string",
          "quantity": "string",
          "fulfilled_qty": "string",
          "unit_price": "string",
          "created_at": "2026-01-01T00:00:00Z"
        }
      ],
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/projects/orders/pending/`

### `GET` - projects_orders_pending_list

```bash
curl -X GET 'http://localhost:8000/api/v1/projects/orders/pending/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "project": 0,
      "number": "string",
      "status": "NEW",
      "notes": "string",
      "lines": [
        {
          "id": 0,
          "inventory_item": 0,
          "item_name": "string",
          "unit_symbol": "string",
          "quantity": "string",
          "fulfilled_qty": "string",
          "unit_price": "string",
          "created_at": "2026-01-01T00:00:00Z"
        }
      ],
      "created_at": "2026-01-01T00:00:00Z",
      "updated_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/projects/orders/{id}/action/`

### `PATCH` - projects_orders_action_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/projects/orders/{id}/action/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/users/auth/login/`

### `POST` - users_auth_login_create

```bash
curl -X POST 'http://localhost:8000/api/v1/users/auth/login/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "email": "string",
  "password": "string"
}'
```

- Example response status: `200`

```json
{
  "email": "string",
  "password": "string"
}
```

## `/api/v1/users/auth/refresh/`

### `POST` - users_auth_refresh_create

```bash
curl -X POST 'http://localhost:8000/api/v1/users/auth/refresh/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "access": "string",
  "refresh": "string"
}'
```

- Example response status: `200`

```json
{
  "access": "string",
  "refresh": "string"
}
```

## `/api/v1/users/me/`

### `GET` - users_me_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/users/me/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "email": "user@example.com",
  "first_name": "string",
  "last_name": "string",
  "full_name": "string",
  "phone_number": "string",
  "image_url": "string",
  "is_verified": true,
  "is_active": true,
  "last_login_at": "2026-01-01T00:00:00Z",
  "account_type": "string",
  "can_create_organisation": "string",
  "lab_roles": "string",
  "ui_context": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### `PATCH` - users_me_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/users/me/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "image_url": "string"
}
```

### `PUT` - users_me_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/users/me/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "image_url": "string"
}'
```

- Example response status: `200`

```json
{
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "image_url": "string"
}
```

## `/api/v1/users/me/invitations/`

### `GET` - users_me_invitations_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/users/me/invitations/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/users/me/invitations/{id}/`

### `PATCH` - users_me_invitations_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/users/me/invitations/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

### `PUT` - users_me_invitations_update

```bash
curl -X PUT 'http://localhost:8000/api/v1/users/me/invitations/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/users/notifications/`

### `GET` - users_notifications_list

```bash
curl -X GET 'http://localhost:8000/api/v1/users/notifications/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "next": "http://api.example.org/accounts/?cursor=cD00ODY%3D\"",
  "previous": "http://api.example.org/accounts/?cursor=cj0xJnA9NDg3",
  "results": [
    {
      "id": 0,
      "title": "string",
      "message": "string",
      "type": "BOOKING_REQUEST",
      "action_url": "string",
      "metadata": {},
      "is_read": true,
      "read_at": "2026-01-01T00:00:00Z",
      "created_at": "2026-01-01T00:00:00Z"
    }
  ]
}
```

## `/api/v1/users/notifications/stream/`

### `GET` - users_notifications_stream_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/users/notifications/stream/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/users/notifications/{id}/read/`

### `PATCH` - users_notifications_read_partial_update

```bash
curl -X PATCH 'http://localhost:8000/api/v1/users/notifications/{id}/read/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

## `/api/v1/users/register/`

### `POST` - users_register_create

```bash
curl -X POST 'http://localhost:8000/api/v1/users/register/' 
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
  -d '{
  "email": "user@example.com",
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "identity_provider_id": "string",
  "password": "string",
  "signup_type": {},
  "organisation_name": "string",
  "organisation_slug": "string",
  "organisation_description": "string",
  "organisation_phone": "string",
  "organisation_website": "string",
  "organisation_address": {},
  "organisation_logo_url": "string"
}'
```

- Example response status: `201`

```json
{
  "email": "user@example.com",
  "first_name": "string",
  "last_name": "string",
  "phone_number": "string",
  "identity_provider_id": "string",
  "password": "string",
  "signup_type": {},
  "organisation_name": "string",
  "organisation_slug": "string",
  "organisation_description": "string",
  "organisation_phone": "string",
  "organisation_website": "string",
  "organisation_address": {},
  "organisation_logo_url": "string"
}
```

## `/api/v1/users/{id}/`

### `GET` - users_retrieve

```bash
curl -X GET 'http://localhost:8000/api/v1/users/{id}/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "id": 0,
  "email": "user@example.com",
  "first_name": "string",
  "last_name": "string",
  "full_name": "string",
  "phone_number": "string",
  "image_url": "string",
  "is_verified": true,
  "is_active": true,
  "last_login_at": "2026-01-01T00:00:00Z",
  "account_type": "string",
  "can_create_organisation": "string",
  "lab_roles": "string",
  "ui_context": "string",
  "created_at": "2026-01-01T00:00:00Z",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

## `/api/v1/webhooks/razorpay/`

### `POST` - webhooks_razorpay_create

```bash
curl -X POST 'http://localhost:8000/api/v1/webhooks/razorpay/' 
  -H 'Accept: application/json' 
  -H 'Authorization: Bearer YOUR_JWT_TOKEN'
```

- Example response status: `200`

```json
{
  "detail": "No JSON response schema documented for this operation."
}
```

