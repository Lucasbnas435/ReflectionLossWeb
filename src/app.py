import os

from dotenv import load_dotenv
from flask import Flask, render_template

from src.controllers import register_controllers
from src.exceptions import ArquivoVnaInvalidoError
from src.utils.caminhos import garantir_pastas, pasta_static

load_dotenv()

app = Flask(__name__, static_folder=str(pasta_static()))
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
garantir_pastas()
register_controllers(app)


@app.errorhandler(ArquivoVnaInvalidoError)
def arquivo_invalido_handler(error):
    print(f"Arquivo enviado inválido: {error}")
    return render_template("tela_erro.html", detalhe=str(error)), 400


@app.errorhandler(Exception)
def error_handler(error):
    print(f"Ocorreu um erro: {str(error)}")
    return render_template("tela_erro.html"), 500


if __name__ == "__main__":
    app.run(debug=True)
