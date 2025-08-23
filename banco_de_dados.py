import psycopg2

class PostgresConnection:
    def __init__(self, args):
        self.args = args
        self.database = "postgres"
        self.hostname = "localhost"
        self.port = "5432"
        self.user = {
            'user': 'postgres',
            'password': 'postgres'
        }

    def conectar(self):
        try:
            self.conn = psycopg2.connect(database = self.database, 
                            user = self.user['user'], 
                            host= self.hostname,
                            password = self.user['password'],
                            port = self.port)
            self.cur = self.conn.cursor()
            if not self.cur:
                raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
            if self.args.__getattribute__('verbose') : print("Conexão estabelecida com sucesso!")
            return self.cur
        except Exception as e:
            print(f"Erro ao conectar: " + str(e))
            return None
    
    def fecharConexao(self):
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()
        if self.args.__getattribute__('verbose') : print("Conexão fechada.")

    def criarTabela(self):
        try:
            if not self.cur:
                raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
            else:
                self.cur.execute("""
                    CREATE TABLE IF NOT EXISTS doms (
                        id SERIAL PRIMARY KEY,
                        titulo VARCHAR(255) NOT NULL,
                        mes VARCHAR(255) NOT NULL,
                        url TEXT NOT NULL UNIQUE,
                        nome_arquivo VARCHAR(255) NOT NULL,
                        caminho_arquivo TEXT,
                        enviado_url TEXT,
                        caminho_print TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                #self.cur.execute("ALTER TABLE doms ADD CONSTRAINT unique_url UNIQUE (url)")
                # Commit the changes
                self.conn.commit()
        except Exception as e:
            print(f"Erro ao criar tabela: " + str(e))
            self.conn.rollback()
    
    def persistirDocumento(self, doc):
        try:
            if not self.cur:
                raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
            else:
                # Example insert statement for your data structure
                insert_query = """
                    INSERT INTO doms (titulo, mes, url, nome_arquivo, caminho_arquivo, enviado_url, caminho_print)
                    VALUES (%(titulo)s, %(mes)s, %(url)s, %(nomeArquivo)s, %(caminhoArquivo)s, %(enviadoUrl)s, %(caminhoPrint)s)
                    ON CONFLICT (url) DO NOTHING
                """
                self.cur.execute(insert_query, doc)
                if self.args.__getattribute__('verbose') : print(f"DOM inserido: {doc['titulo']}")
        except Exception as e:
            print("Erro ao inserir DOM: "+ str(e))
            raise e

    def persistirDocumentos(self, docs):
        try:
            if not self.cur:
                raise HTTPException(status_code=500, detail="Erro ao conectar com o banco de dados")
            else:
                for doc in docs:
                    self.persistirDocumento(doc)
                self.conn.commit()
                return True
                if self.args.__getattribute__('verbose') : print(f"Total de {len(docs)} DOM persistidos com sucesso!")    
        except Exception as e:
            print(f"Erro ao persistir DOM: " + str(e))
            self.conn.rollback()
            return False