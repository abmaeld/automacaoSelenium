import os
import requests
import sys

class DOMDownloader:
    def __init__(self, args):
        pathDelimitador = '/'
        if sys.platform == 'win32':
            pathDelimitador = '\\'
        self.args = args
        self.caminhoDestino = os.getcwd()+ pathDelimitador + "downloads" + pathDelimitador
        os.makedirs(self.caminhoDestino, exist_ok=True)

    def baixarArquivo(self, url, nomeArquivo):
        caminhoCompleto = self.caminhoDestino+nomeArquivo
        try:
            response = requests.get(url)
            if response.status_code == 200:
                with open(caminhoCompleto, 'wb') as arquivo:
                    arquivo.write(response.content)
                #print(f"Baixou : {caminhoCompleto}")
                return caminhoCompleto
            else:
                print(f"Falha ao baixar, codigo de erro: {response.status_code}")
        except Exception as e:
            print(f"Erro: " + str(e))
    
    def baixarDocumentos(self, documentosRaspados):
        documentosBaixados = []
        for doc in documentosRaspados:
            doc["nomeArquivo"] = doc["titulo"].replace(' ', '_').replace('/','-')+".pdf"
            doc["caminhoArquivo"] = self.baixarArquivo(doc["url"], doc["nomeArquivo"])
            documentosBaixados.append(doc)
        if self.args.__getattribute__('verbose') :print(str(len(documentosBaixados)) + " DOMs foram baixados")
        return documentosBaixados