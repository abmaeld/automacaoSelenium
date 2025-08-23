
from fastapi import FastAPI, HTTPException
from banco_de_dados import PostgresConnection
import psycopg2
import uvicorn
from pydantic import BaseModel

# pydantic model
class DOMModel(BaseModel):
    titulo: str
    mes: str
    url: str
    nome_arquivo: str
    caminho_arquivo: str = None
    enviado_url: str = None
    caminho_print: str = None

''' 
{
    'titulo': 'Ano XXV - Num. 5818 - 01/08/2025', 
    'mes' : 'Agosto',
    'url': 'https://natal.rn.gov.br/storage/app/media/DOM/anexos/dom_20250731_332e18533ae7f7189a582bea4ac2e443.pdf', 
    'nomeArquivo': 'Ano_XXV_-_Num._5818_-_01-08-2025.pdf', 
    'caminhoArquivo': 'C:\\Users\\Admin\\Documents\\Projects\\seleniumScrapping\\downloads\\Ano_XXV_-_Num._5818_-_01-08-2025.pdf', 
    'enviadoUrl': 'https://0x0.st/KstJ.pdf',
    'caminhoPrint': 'C:\\Users\\Admin\\Documents\\Projects\\seleniumScrapping\\downloads\\prints\\Ano_XXV_-_Num._5818_-_01-08-2025-screenshot.png'
}
'''

class NatalGovScrappingApi:
    def __init__(self):
        self.apiTitulo = 'NatalGovScrappingApi'
        self.apiDescricao = "Api para consulta de DOMs da Prefeitura de Natal"
        self.host = "localhost"
        self.port = 8000
        self.app = FastAPI(title=self.apiTitulo, description=self.apiDescricao)
        self.configurar_rotas()
    
    def configurar_rotas(self):
        @self.app.get("/")
        async def root():
            return {"mensagem": self.apiDescricao}
        
        @self.app.post("/doms")
        async def adicionar_dom(dom_data: DOMModel):
            postgres = PostgresConnection()
            try:
                cursor = postgres.conectar()
                if not cursor:
                    raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
                
                # Converte o modelo Pydantic para dicionário no formato esperado
                doc = {
                    'titulo': dom_data.titulo,
                    'mes': dom_data.mes,
                    'url': dom_data.url,
                    'nomeArquivo': dom_data.nome_arquivo,
                    'caminhoArquivo': dom_data.caminho_arquivo,
                    'enviadoUrl': dom_data.enviado_url,
                    'caminhoPrint': dom_data.caminho_print
                }
                
                postgres.persistirDocumento(doc)
                postgres.conn.commit()
                
                return {
                    "mensagem": "DOM adicionado com sucesso",
                    "dom": {
                        "titulo": dom_data.titulo,
                        "mes": dom_data.mes,
                        "url": dom_data.url,
                        "nome_arquivo": dom_data.nome_arquivo,
                        'caminhoArquivo': dom_data.caminho_arquivo,
                        'enviadoUrl': dom_data.enviado_url,
                        'caminhoPrint': dom_data.caminho_print
                    }
                }
                
            except Exception as e:
                if postgres.conn:
                    postgres.conn.rollback()
                raise HTTPException(status_code=500, detail=f"Erro ao adicionar DOM: {str(e)}")
            finally:
                postgres.fecharConexao()
        
        @self.app.get("/doms")
        async def listar_todos_doms():
            postgres = PostgresConnection()
            try:
                cursor = postgres.conectar()
                if not cursor:
                    raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
                
                cursor.execute("""
                    SELECT id, titulo, mes, url, nome_arquivo, enviado_url, 
                           caminho_print, created_at, updated_at 
                    FROM doms 
                    ORDER BY created_at DESC
                """)
                
                resultados = cursor.fetchall()
                
                doms = []
                for linha in resultados:
                    dom = {
                        "id": linha[0],
                        "titulo": linha[1],
                        "mes": linha[2],
                        "url": linha[3],
                        "nome_arquivo": linha[4],
                        "enviado_url": linha[5],
                        "caminho_print": linha[6],
                        "created_at": linha[7],
                        "updated_at": linha[8]
                    }
                    doms.append(dom)
                
                return {
                    "total": len(doms),
                    "doms": doms
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Erro ao consultar DOMs: {str(e)}")
            finally:
                postgres.fecharConexao()
        
        @self.app.get("/doms/{mes}")
        async def listar_doms_por_mes(mes: str):
            postgres = PostgresConnection()
            try:
                cursor = postgres.conectar()
                if not cursor:
                    raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
                
                cursor.execute("""
                    SELECT id, titulo, mes, url, nome_arquivo, enviado_url, 
                           caminho_print, created_at, updated_at 
                    FROM doms 
                    WHERE LOWER(mes) = LOWER(%s)
                    ORDER BY created_at DESC
                """, (mes,))
                
                resultados = cursor.fetchall()
                
                if not resultados:
                    raise HTTPException(status_code=404, detail=f"Nenhum DOM encontrado para o mês: {mes}")
                
                doms = []
                for linha in resultados:
                    dom = {
                        "id": linha[0],
                        "titulo": linha[1],
                        "mes": linha[2],
                        "url": linha[3],
                        "nome_arquivo": linha[4],
                        "enviado_url": linha[5],
                        "caminho_print": linha[6],
                        "created_at": linha[7],
                        "updated_at": linha[8]
                    }
                    doms.append(dom)
                
                return {
                    "mes": mes,
                    "total": len(doms),
                    "doms": doms
                }
                
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Erro ao consultar DOMs: {str(e)}")
            finally:
                postgres.fecharConexao()
    
    def iniciar(self):
        uvicorn.run(self.app, host=self.host, port=self.port)
    