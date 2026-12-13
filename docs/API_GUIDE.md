# BG Studio AI — REST API Learning Guide

## 1. What is an API?

An Application Programming Interface allows software
applications to communicate with other applications
or services.

BG Studio AI sends an image to an external AI service
and receives a processed image.

## 2. What is a REST API?

A REST API exposes resources or operations through
HTTP endpoints.

Our application communicates using HTTPS requests.

## 3. API Client

The main integration file is:

app/services/api_client.py

It contains authentication, request execution,
timeouts, response validation and error handling.

## 4. GET Request

GET retrieves information.

The configured account endpoint is:

https://api.cutoutlabs.com/v1.0/account

The application uses this operation to verify
authentication and retrieve account information.

## 5. POST Request

POST submits information for processing.

The configured background removal endpoint is:

https://api.cutoutlabs.com/v1.0/removebg

The request contains an image file and processing
parameters.

## 6. Authentication

The API client sends the user's API key through
the configured X-Api-Key request header.

The key is retrieved from Windows Credential Manager.

Never hardcode a real API key.

## 7. Multipart Form Data

Multipart form data allows an HTTP request to carry
a file together with additional parameters.

Python Requests constructs this request when the
files and data arguments are provided.

## 8. JSON Responses

JSON is structured text commonly used for account
information and error details.

The application uses response.json() when it expects
a JSON response.

## 9. Binary Responses

Images can be returned as binary bytes.

The application validates the response and uses
Pillow to decode the returned image.

## 10. HTTP Status Codes

- 200: Successful response
- 400: Invalid request
- 401/403: Authentication or authorization problem
- 402: Possible quota or payment restriction
- 413: Request too large
- 415: Unsupported media type
- 429: Too many requests
- 5xx: Server-side error

Exact meanings depend on provider documentation.

## 11. Rate Limits

Rate limits restrict how frequently requests can
be sent.

The API client serializes requests and applies
a conservative interval between operations.

## 12. Timeouts

A connection timeout limits connection establishment.

A read timeout limits waiting for response data.

A timeout does not prove that the external service
failed to process the request.

## 13. Postman Practice

Create a local HTTP request in Postman.

Method: GET

URL:
https://api.cutoutlabs.com/v1.0/account

Add the documented authentication header.

Store your API key in a local secret variable.

Do not publish or synchronize private credentials.

Send the request and inspect the HTTP status and
response structure.

Use official documentation to confirm the endpoint,
authentication and response schema.

## 14. Frontend to Backend Communication

WorkspacePage
    -> ApplicationController
    -> ProcessingWorker
    -> CutoutLabsClient
    -> External API
    -> ImageService
    -> WorkspacePage

Background workers prevent network operations from
blocking the desktop interface.

## 15. Credit Management

Only external processing operations should consume
image-processing credits.

Importing, previewing, background compositing and
exporting are performed locally.

Do not automatically retry uncertain requests.

## 16. Official Documentation

https://www.cutoutlabs.com/docs

The configured API contract must be verified against
current official documentation and a live API account
before public release.