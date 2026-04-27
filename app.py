from flask import Flask, request, jsonify, Response, render_template_string
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

app = Flask(__name__)

API_KEY = "my-secret-key-123"

FRANKFURTER_BASE_URL = "https://api.frankfurter.dev/v1"


def check_api_key():
    client_key = request.headers.get("x-api-key")
    return client_key == API_KEY


def create_error(message, status_code=400, response_format="json"):
    if response_format.lower() == "xml":
        root = ET.Element("error")
        ET.SubElement(root, "message").text = message
        ET.SubElement(root, "statusCode").text = str(status_code)
        xml_data = ET.tostring(root, encoding="utf-8", method="xml")
        return Response(xml_data, status=status_code, mimetype="application/xml")

    return jsonify({
        "error": message,
        "statusCode": status_code
    }), status_code


def conversion_to_xml(data):
    root = ET.Element("currencyConversion")

    ET.SubElement(root, "from").text = str(data["from"])
    ET.SubElement(root, "to").text = str(data["to"])
    ET.SubElement(root, "amount").text = str(data["amount"])
    ET.SubElement(root, "rate").text = str(data["rate"])
    ET.SubElement(root, "convertedAmount").text = str(data["convertedAmount"])
    ET.SubElement(root, "date").text = str(data["date"])
    ET.SubElement(root, "externalService").text = str(data["externalService"])

    return ET.tostring(root, encoding="utf-8", method="xml")


@app.route("/", methods=["GET"])
def home():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Currency Converter REST API</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f4f7fb;
                margin: 0;
                padding: 40px;
                color: #222;
            }
            .container {
                max-width: 900px;
                background: white;
                margin: auto;
                padding: 30px;
                border-radius: 12px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            }
            h1 {
                color: #1565c0;
            }
            code {
                background: #eeeeee;
                padding: 4px 7px;
                border-radius: 5px;
            }
            .box {
                background: #e3f2fd;
                border-left: 5px solid #1565c0;
                padding: 15px;
                margin: 15px 0;
            }
            .success {
                background: #e8f5e9;
                border-left-color: #2e7d32;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Secured Currency Converter REST API</h1>
            <p>This project is made for XML subject assignment: Web Services Implementation.</p>

            <div class="box success">
                <b>Assignment Covered:</b>
                <ul>
                    <li>Complete REST API</li>
                    <li>API key based security</li>
                    <li>Consumes external web service</li>
                    <li>Service-to-service integration</li>
                    <li>JSON and XML response support</li>
                </ul>
            </div>

            <h2>Security Header</h2>
            <p>Use this header in Postman:</p>
            <p><code>x-api-key: my-secret-key-123</code></p>

            <h2>Test Endpoints</h2>

            <p><b>JSON Response:</b></p>
            <p><code>GET /api/convert?from=USD&to=INR&amount=10</code></p>

            <p><b>XML Response:</b></p>
            <p><code>GET /api/convert?from=USD&to=INR&amount=10&format=xml</code></p>

            <p><b>Supported Currencies:</b></p>
            <p><code>GET /api/currencies</code></p>

            <div class="box">
                <b>Service-to-Service Flow:</b>
                <p>User → Flask REST API → Frankfurter External API → Flask API → User</p>
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "running",
        "project": "Secured Currency Converter REST API",
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route("/api/convert", methods=["GET"])
def convert_currency():
    response_format = request.args.get("format", "json").lower()

    if not check_api_key():
        return create_error(
            "Unauthorized access. Invalid or missing API key.",
            401,
            response_format
        )

    from_currency = request.args.get("from", "").upper().strip()
    to_currency = request.args.get("to", "").upper().strip()
    amount = request.args.get("amount", "").strip()

    if not from_currency or not to_currency or not amount:
        return create_error(
            "Please provide from, to and amount query parameters.",
            400,
            response_format
        )

    try:
        amount = float(amount)
        if amount <= 0:
            return create_error(
                "Amount must be greater than 0.",
                400,
                response_format
            )
    except ValueError:
        return create_error(
            "Amount must be a valid number.",
            400,
            response_format
        )

    if from_currency == to_currency:
        result = {
            "from": from_currency,
            "to": to_currency,
            "amount": amount,
            "rate": 1,
            "convertedAmount": amount,
            "date": datetime.now().date().isoformat(),
            "externalService": "No external call needed because both currencies are same"
        }

        if response_format == "xml":
            return Response(conversion_to_xml(result), mimetype="application/xml")

        return jsonify(result), 200

    try:
        external_url = f"{FRANKFURTER_BASE_URL}/latest"

        params = {
            "base": from_currency,
            "symbols": to_currency
        }

        external_response = requests.get(
            external_url,
            params=params,
            timeout=10
        )

        if external_response.status_code != 200:
            return create_error(
                "External currency service failed or currency code is invalid.",
                502,
                response_format
            )

        external_data = external_response.json()

        rates = external_data.get("rates", {})

        if to_currency not in rates:
            return create_error(
                "Target currency not supported by external service.",
                400,
                response_format
            )

        rate = rates[to_currency]
        converted_amount = round(amount * rate, 2)

        result = {
            "from": from_currency,
            "to": to_currency,
            "amount": amount,
            "rate": rate,
            "convertedAmount": converted_amount,
            "date": external_data.get("date"),
            "externalService": "Frankfurter API"
        }

        if response_format == "xml":
            return Response(conversion_to_xml(result), mimetype="application/xml")

        return jsonify(result), 200

    except requests.exceptions.Timeout:
        return create_error(
            "External service timeout. Please try again.",
            504,
            response_format
        )

    except requests.exceptions.RequestException:
        return create_error(
            "Could not connect to external currency service.",
            502,
            response_format
        )

    except Exception as e:
        return create_error(
            f"Internal server error: {str(e)}",
            500,
            response_format
        )


@app.route("/api/currencies", methods=["GET"])
def get_supported_currencies():
    response_format = request.args.get("format", "json").lower()

    if not check_api_key():
        return create_error(
            "Unauthorized access. Invalid or missing API key.",
            401,
            response_format
        )

    try:
        external_url = f"{FRANKFURTER_BASE_URL}/currencies"
        external_response = requests.get(external_url, timeout=10)

        if external_response.status_code != 200:
            return create_error(
                "External currency service failed.",
                502,
                response_format
            )

        currencies = external_response.json()

        if response_format == "xml":
            root = ET.Element("currencies")

            for code, name in currencies.items():
                currency = ET.SubElement(root, "currency")
                ET.SubElement(currency, "code").text = code
                ET.SubElement(currency, "name").text = name

            xml_data = ET.tostring(root, encoding="utf-8", method="xml")
            return Response(xml_data, mimetype="application/xml")

        return jsonify({
            "totalCurrencies": len(currencies),
            "currencies": currencies,
            "externalService": "Frankfurter API"
        }), 200

    except requests.exceptions.RequestException:
        return create_error(
            "Could not connect to external currency service.",
            502,
            response_format
        )


if __name__ == "__main__":
    app.run(debug=True, port=5000)