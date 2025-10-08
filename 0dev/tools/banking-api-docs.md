# EAM API v7.0 Documentation

The **Enterprise Architecture Management (EAM) API** provides secure, programmatic access to Uniper's Business Applications, Robots, APIs, and related entities managed in ServiceNow. This API is designed for integration, reporting, and automation use cases in enterprise environments.

---

## Table of Contents

- [Overview](#overview)
- [Authentication & Security](#authentication--security)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [CORS & Security Headers](#cors--security-headers)
- [Endpoint Reference](#endpoint-reference)
  - [Get Business Entity by EAM ID](#get-business-entity-by-eam-id)
- [Schemas](#schemas)
- [Code Examples](#code-examples)
- [Contact & Support](#contact--support)

---

## Overview

The EAM API allows you to:

- Retrieve information about Business Applications, Robots, APIs, and Microservices.
- Integrate ServiceNow data into your internal tools and workflows.
- Maintain compliance with security and audit requirements.

**Intended Audience:**  
Developers, architects, and system integrators who need to access enterprise architecture data securely and reliably.

---

## Authentication & Security

All endpoints require both **API Key** and **OAuth2** authentication.

### API Key

- **Header:** `Ocp-Apim-Subscription-Key: <your-api-key>`
- **Obtain:** Contact your API administrator for key provisioning.

### OAuth2

- **Flows Supported:** `client_credentials`, `authorization_code`
- **Token URL:** `https://gateway-dev.apis.uniper.energy/oauth2/token`
- **Scopes:**
  - `eam.read` – Read access (required for most endpoints)
  - `eam.write` – Write access
  - `eam.admin` – Administrative access

**Example:**

```http
GET /api/eam/v7.0/BaseEAMEntities/123456 HTTP/1.1
Host: gateway-dev.apis.uniper.energy
Ocp-Apim-Subscription-Key: <your-api-key>
Authorization: Bearer <your-oauth2-token>
```

**Note:**  
- All endpoints are HTTPS only.
- All write and sensitive read operations are logged for audit purposes.

---

## Error Handling

All error responses use a consistent JSON structure:

```json
{
  "statusCode": 400,
  "message": "Invalid EAM ID format."
}
```

Or, for detailed errors:

```json
{
  "type": "https://gateway-dev.apis.uniper.energy/api/eam/v7.0/errors/400",
  "title": "Bad Request",
  "status": 400,
  "detail": "EAM ID must match required pattern.",
  "instance": "/BaseEAMEntities/123"
}
```

See [Schemas](#schemas) for full error object definitions.

---

## Rate Limiting

- **Default Limit:** 1000 requests/minute per API key
- **Exceeding Limit:** Returns HTTP 429 with `Retry-After` header
- **Example:**

```json
{
  "statusCode": 429,
  "message": "Rate limit exceeded. Please retry later."
}
```

---

## CORS & Security Headers

- **CORS:** Enabled for trusted origins.
- **Security Headers:** All responses include:
  - `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `X-XSS-Protection: 1; mode=block`
  - `Content-Security-Policy: default-src 'none'`
  - `Referrer-Policy: no-referrer`

---

## Endpoint Reference

### Get Business Entity by EAM ID

Retrieve basic information about a Business Application, Business Service, or Service Product by its EAM ID.

#### GET `/BaseEAMEntities/{eamId}`

- **Security:** API Key + OAuth2 (`eam.read`)
- **Audit:** All access is logged
- **Path Parameter:**
  - `eamId` (string, required): EAM ID (format: 3-6 digits or `BSN` followed by 7 digits, e.g., `123456` or `BSN1234567`)

#### Request Example

```http
GET /api/eam/v7.0/BaseEAMEntities/123456 HTTP/1.1
Host: gateway-dev.apis.uniper.energy
Ocp-Apim-Subscription-Key: <your-api-key>
Authorization: Bearer <your-oauth2-token>
Accept: application/json
```

#### Successful Response

- **Status:** `200 OK`
- **Content-Type:** `application/json`
- **Body:**

```json
{
  "id": "123456",
  "name": "Super Web Application",
  "dataType": "BusinessApplication",
  "lineOfBusiness": "Corporate IT",
  "businessUnitID": "6543",
  "status": "In Production",
  "l2": "Corporate IT",
  "applicationManager": {
    "name": "Max Mustermann",
    "email": "max.mustermann@uniper.energy",
    "kid": "m12345"
  }
}
```

#### Error Responses

| Status | Description                                 | Example Message                                      |
|--------|---------------------------------------------|------------------------------------------------------|
| 400    | Bad Request (invalid EAM ID)                | `Invalid EAM ID format.`                             |
| 401    | Unauthorized (missing/invalid credentials)  | `Authentication credentials are missing or invalid.` |
| 403    | Forbidden (insufficient scope)              | `Insufficient permissions to access this resource.`  |
| 404    | Not Found                                   | `Resource not found.`                                |
| 405    | Method Not Allowed                          | `Method not allowed.`                                |
| 406    | Not Acceptable (unsupported content type)   | `Not acceptable.`                                    |
| 429    | Too Many Requests (rate limit exceeded)     | `Rate limit exceeded. Please retry later.`           |
| 500    | Internal Server Error                       | `Internal server error.`                             |

See [Schemas](#schemas) for error object details.

---

## Schemas

### BusinessAppService

```json
{
  "id": "string",
  "name": "string",
  "dataType": "BusinessApplication | BusinessService | ServiceProduct",
  "lineOfBusiness": "string",
  "businessUnitID": "string",
  "status": "string",
  "l2": "string",
  "applicationManager": {
    "name": "string",
    "email": "string",
    "kid": "string"
  }
}
```

#### Properties

| Name                | Type   | Description                                               |
|---------------------|--------|-----------------------------------------------------------|
| id                  | string | EAM ID (3-6 digits or `BSN` + 7 digits)                   |
| name                | string | Name of the entity                                        |
| dataType            | string | Type: `BusinessApplication`, `BusinessService`, etc.      |
| lineOfBusiness      | string | Line of business                                          |
| businessUnitID      | string | Business unit identifier                                  |
| status              | string | Status (e.g., In Production)                              |
| l2                  | string | Level 2 business unit                                     |
| applicationManager  | object | Manager details (see below)                               |

#### applicationManager

| Name  | Type   | Description                |
|-------|--------|----------------------------|
| name  | string | Name of the manager        |
| email | string | Email address              |
| kid   | string | Internal identifier (KID)  |

---

### Error-JsonResponse

```json
{
  "statusCode": 400,
  "message": "Error message"
}
```

| Name       | Type   | Description           |
|------------|--------|----------------------|
| statusCode | int    | HTTP status code     |
| message    | string | Error description    |

---

### ProblemDetails

```json
{
  "type": "string (URL)",
  "title": "string",
  "status": 400,
  "detail": "string",
  "instance": "string (endpoint path)"
}
```

| Name     | Type   | Description                          |
|----------|--------|--------------------------------------|
| type     | string | Error type URI                       |
| title    | string | Short error summary                  |
| status   | int    | HTTP status code                     |
| detail   | string | Detailed error message               |
| instance | string | Endpoint instance (request path)     |

---

## Code Examples

### cURL

```bash
curl -X GET "https://gateway-dev.apis.uniper.energy/api/eam/v7.0/BaseEAMEntities/123456" \
  -H "Ocp-Apim-Subscription-Key: <your-api-key>" \
  -H "Authorization: Bearer <your-oauth2-token>" \
  -H "Accept: application/json"
```

### Python (requests)

```python
import requests

url = "https://gateway-dev.apis.uniper.energy/api/eam/v7.0/BaseEAMEntities/123456"
headers = {
    "Ocp-Apim-Subscription-Key": "<your-api-key>",
    "Authorization": "Bearer <your-oauth2-token>",
    "Accept": "application/json"
}

response = requests.get(url, headers=headers)
if response.status_code == 200:
    print(response.json())
else:
    print(response.status_code, response.json())
```

### JavaScript (fetch)

```javascript
fetch("https://gateway-dev.apis.uniper.energy/api/eam/v7.0/BaseEAMEntities/123456", {
  method: "GET",
  headers: {
    "Ocp-Apim-Subscription-Key": "<your-api-key>",
    "Authorization": "Bearer <your-oauth2-token>",
    "Accept": "application/json"
  }
})
.then(response => response.json())
.then(data => console.log(data))
.catch(error => console.error(error));
```

---

## Contact & Support

- **Support:** [api-support@example.com](mailto:api-support@example.com)
- **Security Incidents:** [security@uniper.energy](mailto:security@uniper.energy)

---

## Additional Notes

- **GDPR:** No personal data is exposed in examples or responses. Data minimization and subject rights are supported.
- **PCI-DSS:** No cardholder or sensitive payment data is processed or exposed.
- **Audit Trail:** All write and sensitive read operations are logged.

---

For further details or to request additional endpoints, please contact your API administrator or support team.

---

**© Uniper Energy – EAM API v7.0**