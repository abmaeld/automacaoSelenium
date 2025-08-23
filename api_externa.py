import os
import requests
import sys

class ApiEnvio0x0:
    def __init__(self, args):
        self.args = args
        self.urlSite = "https://0x0.st"
        self.serviceName = '0x0.st'
        self.headers = {
            'User-Agent': 'RaspadorNatalGov/1.0'
        }

    def enviarArquivo(self, caminhoArquivo):
        pathDelimitador = '/'
        if sys.platform == 'win32':
            pathDelimitador = '\\'
        try:
            with open(caminhoArquivo, "rb") as file_object:
                name = caminhoArquivo[caminhoArquivo.rfind(pathDelimitador)+1:]
                #print(name)
                files = {"file": file_object}
                response = requests.post(self.urlSite, files=files, headers=self.headers)
                #print(response.content)
                return response.content.decode().strip()
        except Exception as e:
            print(e)
    
    def enviarDocumentos(self, documentosBaixados):
        try:
            documentosEnviados = []
            for doc in documentosBaixados:
                doc["enviadoUrl"] = self.enviarArquivo(doc["caminhoArquivo"])
                doc["caminhoPrint"] = ""
                documentosEnviados.append(doc)
            if self.args.__getattribute__('verbose') : print(str(len(documentosEnviados)) + " DOMs foram enviados para " + self.serviceName)
            return documentosEnviados
        except Exception as e:
            print(e)