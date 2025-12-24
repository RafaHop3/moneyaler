import os
from flask import Flask, request, jsonify, render_template  # <--- Adicionei render_template aqui
from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes

app = Flask(__name__)

# --- ROTA DA TELA (FRONTEND) ---
@app.route('/')
def home():
    # Aqui a mágica acontece: ele busca o arquivo dentro da pasta 'templates'
    return render_template('index.html') 

# --- ROTA DO MOTOR (BACKEND) ---
@app.route('/ler_documento', methods=['POST'])
def ler_documento():
    if 'file' not in request.files:
        return jsonify({"erro": "Nenhum arquivo enviado"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"erro": "Nenhum arquivo selecionado"}), 400

    try:
        texto_extraido = ""
        filename = file.filename.lower()

        # Lógica para PDF
        if filename.endswith('.pdf'):
            images = convert_from_bytes(file.read())
            for i, image in enumerate(images):
                texto_pagina = pytesseract.image_to_string(image, lang='por')
                texto_extraido += f"\n--- Página {i+1} ---\n{texto_pagina}"
        
        # Lógica para Imagens (JPG, PNG)
        else:
            image = Image.open(file.stream)
            texto_extraido = pytesseract.image_to_string(image, lang='por')

        return jsonify({
            "mensagem": "Leitura concluída com sucesso",
            "nome_arquivo": file.filename,
            "texto_bruto": texto_extraido
        })

    except Exception as e:
        print(f"Erro no servidor: {e}") # Ajuda a ver o erro no terminal
        return jsonify({"erro": f"Falha ao processar arquivo: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)