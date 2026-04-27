# Currency Converter REST API

## 1. Title
Secured Currency Converter REST API using External Web Service Integration

## 2. Objective
The objective of this assignment is to build a complete and secured REST API that consumes an external web service and demonstrates real service-to-service integration.

## 3. Technologies Used
- Python
- Flask
- Requests library
- XML
- JSON
- Postman
- Frankfurter External Currency API

## 4. External Web Service Used
This project uses Frankfurter API for live currency exchange rates.

External API:
https://api.frankfurter.dev/v2/rates

## 5. Security Used
The REST API is secured using API key authentication.

The client must send this header:

x-api-key: my-secret-key-123

If the API key is missing or wrong, the API returns 401 Unauthorized.

## 6. REST API Endpoints

### /health
Used to check whether the API is running.

### /api/convert
Used to convert currency.

Example:
GET /api/convert?from=USD&to=INR&amount=10

### /api/currencies
Used to fetch supported currency list.

## 7. XML Usage
Although REST APIs commonly use JSON, this project also supports XML output.

Example:
GET /api/convert?from=USD&to=INR&amount=10&format=xml

The API returns structured XML response using tags like:
- currencyConversion
- from
- to
- amount
- rate
- convertedAmount
- date
- externalService

## 8. Service-to-Service Integration
This project demonstrates service-to-service integration.

Flow:
User → Flask REST API → Frankfurter External API → Flask REST API → User

The user calls only our secured REST API. Our API internally calls Frankfurter API to fetch exchange rates.

## 9. Conclusion
This assignment successfully implements a secured REST API that consumes an external web service. It shows how modern applications communicate with other services using REST, JSON, XML and API security.
