# Secured Currency Converter REST API - XML Assignment

## Project Summary
This project is a complete secured REST API built using Python Flask. It converts currency by consuming an external web service called Frankfurter API.

## Assignment Requirement Covered
- Complete REST API
- Secured API using API key authentication
- Consumes external web service
- Demonstrates service-to-service integration
- Supports JSON and XML response format
- Tested using Postman

## External API Used
Frankfurter Currency Exchange API:
https://api.frankfurter.dev/v2/rates

## Security
Every protected endpoint requires this header:

x-api-key: my-secret-key-123

## How to Run

1. Open terminal in this folder
2. Install dependencies:
   pip install -r requirements.txt

3. Run project:
   python app.py

4. Open:
   http://127.0.0.1:5000/

## Main API Endpoints

### Health Check
GET /health

### Currency Conversion JSON
GET /api/convert?from=USD&to=INR&amount=10

Header:
x-api-key: my-secret-key-123

### Currency Conversion XML
GET /api/convert?from=USD&to=INR&amount=10&format=xml

Header:
x-api-key: my-secret-key-123

### Supported Currencies
GET /api/currencies

Header:
x-api-key: my-secret-key-123

## Example XML Response

<currencyConversion>
    <from>USD</from>
    <to>INR</to>
    <amount>10.0</amount>
    <rate>83.12</rate>
    <convertedAmount>831.2</convertedAmount>
    <date>2026-04-27</date>
    <externalService>Frankfurter API</externalService>
</currencyConversion>

## Viva Explanation
This project demonstrates service-to-service integration because the client calls my Flask REST API, and my Flask REST API internally calls the external Frankfurter currency exchange API. The user does not directly communicate with the external API. My API works as a secure middleware layer.
