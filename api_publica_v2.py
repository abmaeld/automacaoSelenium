from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.sql import func
import uvicorn
from pydantic import BaseModel
from typing import Optional
import os

# Configuração do banco de dados
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost/postgres")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Modelo SQLAlchemy
class DOM(Base):
    __tablename__ = "doms"
    
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String, nullable=False)
    mes = Column(String, nullable=False)
    url = Column(Text, nullable=False, unique=True)
    nome_arquivo = Column(String, nullable=False)
    caminho_arquivo = Column(Text, nullable=True)
    enviado_url = Column(Text, nullable=True)
    caminho_print = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

# Criar as tabelas
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(e)
    
# Modelo Pydantic para entrada
class DOMModel(BaseModel):
    titulo: str
    mes: str
    url: str
    nome_arquivo: str
    caminho_arquivo: Optional[str] = None
    enviado_url: Optional[str] = None
    caminho_print: Optional[str] = None

# Modelo Pydantic para resposta
class DOMResponse(BaseModel):
    id: int
    titulo: str
    mes: str
    url: str
    nome_arquivo: str
    enviado_url: Optional[str] = None
    caminho_print: Optional[str] = None
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True

# Dependência para obter sessão do banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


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
            return {"mensagem": "acesse /api e /api/doms"}

        @self.app.get("/api")
        async def root():
            return {"mensagem": self.apiDescricao}
        
        @self.app.post("/api/doms")
        async def adicionar_dom(dom_data: DOMModel, db: Session = Depends(get_db)):
            try:
                # Criar novo DOM usando o modelo SQLAlchemy
                novo_dom = DOM(
                    titulo=dom_data.titulo,
                    mes=dom_data.mes,
                    url=dom_data.url,
                    nome_arquivo=dom_data.nome_arquivo,
                    caminho_arquivo=dom_data.caminho_arquivo,
                    enviado_url=dom_data.enviado_url,
                    caminho_print=dom_data.caminho_print
                )
                
                db.add(novo_dom)
                db.commit()
                db.refresh(novo_dom)
                
                return {
                    "mensagem": "DOM adicionado com sucesso",
                    "dom": {
                        "id": novo_dom.id,
                        "titulo": novo_dom.titulo,
                        "mes": novo_dom.mes,
                        "url": novo_dom.url,
                        "nome_arquivo": novo_dom.nome_arquivo,
                        "caminho_arquivo": novo_dom.caminho_arquivo,
                        "enviado_url": novo_dom.enviado_url,
                        "caminho_print": novo_dom.caminho_print,
                        "created_at": novo_dom.created_at.isoformat(),
                        "updated_at": novo_dom.updated_at.isoformat()
                    }
                }
                
            except Exception as e:
                db.rollback()
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/api/doms")
        async def listar_todos_doms(db: Session = Depends(get_db)):
            try:
                doms = db.query(DOM).order_by(DOM.created_at.desc()).all()
                
                doms_response = []
                for dom in doms:
                    dom_dict = {
                        "id": dom.id,
                        "titulo": dom.titulo,
                        "mes": dom.mes,
                        "url": dom.url,
                        "nome_arquivo": dom.nome_arquivo,
                        "enviado_url": dom.enviado_url,
                        "caminho_print": dom.caminho_print,
                        "created_at": dom.created_at.isoformat(),
                        "updated_at": dom.updated_at.isoformat()
                    }
                    doms_response.append(dom_dict)
                
                return {
                    "total": len(doms_response),
                    "doms": doms_response
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
        
        @self.app.get("/api/doms/{mes}")
        async def listar_doms_por_mes(mes: str, db: Session = Depends(get_db)):
            try:
                doms = db.query(DOM).filter(
                    func.lower(DOM.mes) == func.lower(mes)
                ).order_by(DOM.created_at.desc()).all()
                
                if not doms:
                    return {"Nenhum DOM encontrado para o mês: " + mes}
                
                doms_response = []
                for dom in doms:
                    dom_dict = {
                        "id": dom.id,
                        "titulo": dom.titulo,
                        "mes": dom.mes,
                        "url": dom.url,
                        "nome_arquivo": dom.nome_arquivo,
                        "enviado_url": dom.enviado_url,
                        "caminho_print": dom.caminho_print,
                        "created_at": dom.created_at.isoformat(),
                        "updated_at": dom.updated_at.isoformat()
                    }
                    doms_response.append(dom_dict)
                
                return {
                    "mes": mes,
                    "total": len(doms_response),
                    "doms": doms_response
                }

                print(doms_response)
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))
    
    def iniciar(self):
        uvicorn.run(self.app, host=self.host, port=self.port)