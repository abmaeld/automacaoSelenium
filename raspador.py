from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.print_page_options import PrintOptions
import time
import os
import sys
from datetime import datetime


class NatalGovDOMScrapper:
    def __init__(self, args):
        pathDelimitador = '/'
        if sys.platform == 'win32':
            pathDelimitador = '\\'

        self.args = args
        self.urlSite = "https://www.natal.rn.gov.br/dom"
        self.caminhoPrints = os.getcwd() + pathDelimitador+"downloads"+pathDelimitador+"prints"+pathDelimitador
        os.makedirs(self.caminhoPrints, exist_ok=True)
        # mapeamento das opções da interface
        self.mapaOpcoes = {
            "meses" : ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"],
            "registrosPorPagina" : [10, 25, 50, 100],
        }
        # mapeamento dos caminhos XPath 
        self.mapaXPath = {
            # dos elementos de entrada do usuário como seletores, campos de texto e botões
            "entradas": {
                "selectMes" : "/html/body/div[3]/section[2]/div/div/div[1]/div[1]/form/select[1]",
                "selectAno" : "/html/body/div[3]/section[2]/div/div/div[1]/div[1]/form/select[2]",
                "selectRegistrosPorPagina" : "/html/body/div[3]/section[2]/div/div/div[1]/div[2]/div/div/div[1]/div[1]/div/label/select",
                "botaoPesquisar" : "/html/body/div[3]/section[2]/div/div/div[1]/div[1]/form/button",
            },
            # dos elementos da interface que contém dados relevante
            "elementos" : {
                "tabelaDOMsDoMes" : "/html/body/div[3]/section[2]/div/div/div[1]/div[2]/div/div/div[2]/div/table",
                "paginacao": "/html/body/div[3]/section[2]/div/div/div[1]/div[2]/div/div/div[3]/div[2]/div/ul",
            }
        }

    def esperar(self):
        time.sleep(1)
        wait = WebDriverWait(self.driver, 60)

    def inicializarDriver(self):
        try:
            chrome_options = Options()
            chrome_options.add_experimental_option('prefs', {
                'download.default_directory': '/downloads/',
                'download.prompt_for_download': False,
                'download.directory_upgrade': True,
                'safebrowsing.enabled': True,
            })
            chrome_options.add_argument("--start-maximized")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-notifications")
            chrome_options.add_argument("--log-level=3")
            self.driver = webdriver.Chrome(options=chrome_options)
            self.esperar()
        except Exception as e:
            print(e)
    
    def liberarDriver(self):
        self.driver.quit()

    def abrirSite(self):
        self.driver.get(self.urlSite)
        self.esperar()

    def printarDocumento(self, doc):
        try:
            self.esperar()
            self.driver.get(doc['enviadoUrl'])
            for i in range(5): #pdfs grandes podem pedir 4 segundos
                self.esperar()
            printTelaCaminho = self.caminhoPrints + f"{doc['nomeArquivo']}-screenshot.png"
            doc['caminhoPrint'] = printTelaCaminho
            self.driver.save_screenshot(printTelaCaminho)
            return doc
        except Exception as e:
            print(e)

    def printarDocumentos(self, docs):
        try:
            documentosPrintados = []
            self.esperar()
            for doc in docs:
                documentosPrintados.append(self.printarDocumento(doc))
            if self.args.__getattribute__('verbose') : print(str(len(documentosPrintados)) + " documentos foram printados em " + self.caminhoPrints)
            return documentosPrintados
        except Exception as e:
            print(e)

    def rasparMes(self, indiceMes):
        documentosMes = []
        opcaoMes = self.mapaOpcoes["meses"][(indiceMes%12)]
        if self.args.__getattribute__('verbose') : print("selecionando mês de " + opcaoMes)
        selectMes = self.driver.find_element(By.XPATH, self.mapaXPath["entradas"]["selectMes"])
        selectMes = Select(selectMes)
        selectMes.select_by_visible_text(opcaoMes)            
        self.esperar()
        
        if self.args.__getattribute__('verbose') : print("pesquisando DOMs")
        botaoPesquisar = self.driver.find_element(By.XPATH, self.mapaXPath["entradas"]["botaoPesquisar"])
        botaoPesquisar.click()
        self.esperar()
        
        if self.args.__getattribute__('verbose') : print("OPCIONAL! selecionando máximo de registros por página")
        # apenas uma estratégia opcional para otimizar a raspagem de dados
        # pode ser comentado para demonstrar a capacidade do programa de navegar pela paginação, 
        # já que no contexto dos DOMs da prefeitura de natal não é esperado mais 30 registros visto que é um periódico diário e pesquisados por mês
        #''' 
        selectRegistrosPorPagina = self.driver.find_element(By.XPATH, self.mapaXPath["entradas"]["selectRegistrosPorPagina"])
        selectRegistrosPorPagina = Select(selectRegistrosPorPagina)
        opcaoRegistrosPorPagina = str(max(self.mapaOpcoes["registrosPorPagina"]))
        selectRegistrosPorPagina.select_by_visible_text(opcaoRegistrosPorPagina)
        self.esperar()
        #'''

        # num contexto com mais de 100 elementos, esse programa será capaz de percorrer todas as páginas, raspando completa e corretamente os dados
        # no valor padrão de paginação do natal.rn.gov.br/dom (caso não seja alterado o numero de registros por página): 
        # percorre as 3 páginas de julho no momento do teste
        if self.args.__getattribute__('verbose') : print("raspando DOMs do mês " + opcaoMes)
        
        numeroDePaginas = len(self.driver.find_element(By.XPATH, self.mapaXPath["elementos"]["paginacao"]).find_elements(By.TAG_NAME, "li"))
        for i in range(numeroDePaginas):
            # caso precise de algo específico para múltiplas páginas
            if numeroDePaginas > 1:
                if self.args.__getattribute__('verbose') : print("página " + str(i+1) + ": ")                  

            # clica no elemento que atualiza a página das DOMs
            botoesPaginas = self.driver.find_element(By.XPATH, self.mapaXPath["elementos"]["paginacao"]).find_elements(By.TAG_NAME, "li")
            botoesPaginas[i].click()
            self.esperar()
            self.esperar()
            # itera sob a tabela da página
            tabelaDOMsDoMes = self.driver.find_element(By.XPATH, self.mapaXPath["elementos"]["tabelaDOMsDoMes"])
            diarios = tabelaDOMsDoMes.find_elements(By.TAG_NAME, "td")
            for dom in diarios:
                titulo = dom.text
                linkPdf = dom.find_elements(By.TAG_NAME,"a")[0].get_attribute("href")
                #print(dom.text + ' : ' + linkPdf)
                documentosMes.append({"titulo":dom.text, "mes": opcaoMes, "url": linkPdf, "nomeArquivo": dom.text})
            if self.args.__getattribute__('verbose') : print(str(len(diarios)) + " DOMs foram encontrados")
            self.esperar()
        return documentosMes

    def rasparDocumentos(self):
        try:
            documentosRaspados = []
            mes = self.args.__getattribute__('mes')
            if mes:
                if self.args.__getattribute__('verbose') : print("mes: " + str(mes))
                if mes.lower() == "Anterior".lower() or mes.lower() == "Passado".lower() or mes.lower() == "Ultimo".lower():
                    indiceMes = (datetime.now().month-1)-1 # caso padrão
                    if self.args.__getattribute__('verbose') : print("selecionando mês anterior")
                    if indiceMes == 0:
                        selectAno = self.driver.find_element(By.XPATH, self.mapaXPath["entradas"]["selectAno"])
                        selectAno = Select(selectAno)
                        selectAno.select_by_visible_text(str(datetime.now().year-1))
                elif mes.lower() == "Atual".lower() or mes.lower() == "Agora".lower() or mes.lower() == "Corrente".lower():
                    indiceMes = datetime.now().month-1
                    if self.args.__getattribute__('verbose') : print("selecionando mês atual")
                elif mes.isnumeric(): 
                    mes_numero = int(mes)
                    if mes_numero > 0 and mes_numero <=12:
                        indiceMes = mes_numero -1;
                        if self.args.__getattribute__('verbose') : print("selecionando por numero do mes")
                    else:
                        raise Exception("mês numérico só pode ser 1...12")
                else:
                    lowerMeses = [s.lower() for s in self.mapaOpcoes['meses']]
                    if mes.lower() in lowerMeses:
                        indiceMes = lowerMeses.index(mes.lower())
                        if self.args.__getattribute__('verbose') : print("selecionando por nome do mes")
                    else:
                        raise Exception("problema ao selecionar mês, tente Janeiro, fevereiro, março, abril")                    
            else:
                indiceMes = (datetime.now().month-1)-1 # default
            
            if self.args.__getattribute__('test') : 
                for i in range(12):
                    documentosRaspados.extend(self.rasparMes(i))
            else:
                documentosRaspados.extend(self.rasparMes(indiceMes))
            # caso fosse requisito, essa implementação conseguiria facilmente lidar com a raspagem de múltiplos meses
            
            return documentosRaspados # cuidado pra nao identar  

        except Exception as e:
            print(e)

        
       