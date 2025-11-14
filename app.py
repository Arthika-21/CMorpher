from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import google.generativeai as genai
import re

app = Flask(__name__)
CORS(app)

genai.configure(api_key="AIzaSyBQUdwJFEfa22bP1XoghAR2CZERj9Rae9I")

model = genai.GenerativeModel("gemini-2.5-flash")

dsl_cache = {}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate_java():
    try:
        data = request.get_json()
        dsl_text = data.get("dsl_input", "")

        if not dsl_text:
            return jsonify({"error": "No DSL input provided"}), 400

        if dsl_text in dsl_cache:
            return jsonify({"java_code": dsl_cache[dsl_text], "cached": True})

        prompt = f"""
        Convert the following DSL statement into Java code.

        DSL RULES:
        1. FILE STRUCTURE - Each Java response must begin with the full file structure: package, imports, class, and methods.
        2. CLASS DEFINITION - Every file must contain one public class. Use PascalCase class names.
        3. METHOD RULES - Methods must have full signature, including main() when required.
        4. VARIABLE NAMING - Use camelCase; constants in UPPER_SNAKE_CASE.
        5. IMPORT RULES - Include only necessary imports.
        6. INDENTATION & FORMATTING - Use 4 spaces per indent; braces required for all blocks.
        7. EXCEPTION HANDLING - Use try-catch only when user requests.
        8. OUTPUT RULES - Use System.out.println().
        9. COMMENT RULES - Include comments only if the user requested.
        10. CODE STYLE - Clean and consistent.
        11. DETERMINISTIC OUTPUT - Same DSL = same Java code.
        12. Do NOT wrap the code inside ```java, ```, or any markdown fences.
        
        DSL: {dsl_text}
        Return only Java code.
        """

        response = model.generate_content(prompt)
        java_code = response.text.strip()

    
        java_code = re.sub(r"```[\s\S]*?```", "", java_code)        
        java_code = re.sub(r"```[\s\S]*", "", java_code)            
        java_code = re.sub(r"```", "", java_code)                   
        java_code = re.sub(r"`{1,3}", "", java_code)                
        java_code = re.sub(r"^java\n", "", java_code, flags=re.I|re.M)  
        java_code = re.sub(r"^//.*$", "", java_code, flags=re.M)    
        java_code = re.sub(r"/\*[\s\S]*?\*/", "", java_code)        
        java_code = java_code.strip()

        dsl_cache[dsl_text] = java_code

        return jsonify({"java_code": java_code, "cached": False})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
