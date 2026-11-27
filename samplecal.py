
from flask import Flask, render_template_string, request, jsonify
import operator

app = Flask(__name__)

OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}

PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Calculator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #eef2f7;
            display: flex;
            justify-content: center;
            padding-top: 80px;
        }

        .calculator {
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
            width: 300px;
        }

        input, select, button {
            box-sizing: border-box;
            width: 100%;
            margin: 8px 0;
            padding: 12px;
            font-size: 16px;
        }

        button {
            color: white;
            background: #2563eb;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }

        button:hover {
            background: #1d4ed8;
        }

        #result {
            margin-top: 15px;
            font-size: 20px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="calculator">
        <h2>Modern Calculator</h2>

        <input id="number1" type="number" step="any" placeholder="First number">
        <select id="operation">
            <option value="+">+</option>
            <option value="-">−</option>
            <option value="*">×</option>
            <option value="/">÷</option>
        </select>
        <input id="number2" type="number" step="any" placeholder="Second number">

        <button onclick="calculate()">Calculate</button>
        <div id="result"></div>
    </div>

    <script>
        async function calculate() {
            const number1 = document.getElementById("number1").value;
            const number2 = document.getElementById("number2").value;
            const operation = document.getElementById("operation").value;

            const response = await fetch("/calculate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    number1: number1,
                    number2: number2,
                    operation: operation
                })
            });

            const data = await response.json();
            document.getElementById("result").textContent =
                data.error ? `Error: ${data.error}` : `Result: ${data.result}`;
        }
    </script>
</body>
</html>
"""


@app.get("/")
def index():
    return render_template_string(PAGE)


@app.post("/calculate")
def calculate():
    data = request.get_json(silent=True)

    if not data:
        return jsonify(error="Invalid request"), 400

    try:
        number1 = float(data["number1"])
        number2 = float(data["number2"])
        operation = data["operation"]
    except (KeyError, TypeError, ValueError):
        return jsonify(error="Invalid numbers or operation"), 400

    if operation not in OPERATIONS:
        return jsonify(error="Unsupported operation"), 400

    if operation == "/" and number2 == 0:
        return jsonify(error="Cannot divide by zero"), 400

    result = OPERATIONS[operation](number1, number2)

    if result.is_integer():
        result = int(result)

    return jsonify(result=result)


if __name__ == "__main__":
    app.run(debug=True)