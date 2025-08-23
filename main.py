
from raspador import NatalGovDOMScrapper
from coletor import DOMDownloader
from api_externa import ApiEnvio0x0
from banco_de_dados import PostgresConnection
from api_publica_v2 import NatalGovScrappingApi
import argparse

parser = argparse.ArgumentParser(description='DOM Scraper')
parser.add_argument('-mes', '-m', help='Mês específico para processar', type=str, action="store", default="Anterior")
parser.add_argument('--test', default=False, action='store_true', help='Modo teste')
parser.add_argument('--api', default=False, action='store_true', help='Executar api apenas')
parser.add_argument('--verbose', '-v', default=False, action='store_true', help='Executar no mobo verboso (mostrar dados no console)')
args = parser.parse_args()

mes = args.__getattribute__('mes')
teste = args.__getattribute__('test')
api = args.__getattribute__('api')
verbose = args.__getattribute__('verbose')

if not api:
    raspadorNatalGov = NatalGovDOMScrapper(args)
    raspadorNatalGov.inicializarDriver()
    raspadorNatalGov.abrirSite()
    documentosRaspados = raspadorNatalGov.rasparDocumentos()
    raspadorNatalGov.liberarDriver()
        
    coletorNatalGov = DOMDownloader(args)
    documentosBaixados = coletorNatalGov.baixarDocumentos(documentosRaspados)

    apiEnvio = ApiEnvio0x0(args)
    documentosEnviados = apiEnvio.enviarDocumentos(documentosBaixados)
    raspadorNatalGov.inicializarDriver()
    documentosPrintados = raspadorNatalGov.printarDocumentos(documentosEnviados[0:1]) # um print como pede o desafio
    # documentosPrintados = raspadorNatalGov.printarDocumentos(documentosEnviados) para abrir todos links 0x0.st e printar
    documentosPrintados = documentosEnviados
    raspadorNatalGov.liberarDriver()

    postgres = PostgresConnection(args)
    postgres.conectar()
    postgres.criarTabela()
    postgres.persistirDocumentos(documentosEnviados)
    postgres.fecharConexao()

apiPublica = NatalGovScrappingApi()
apiPublica.iniciar()