
## Desafio Técnico – Desenvolvedor Python: Automação com Selenium 

### Instalando as dependências 

Para instalar as dependências execute o comando do instalador de pacotes do python

```pip install -r requirements.txt```

### Execução:
```python main.py -v```

*a execução do comando acima cumpre o que pedido pelo desafio, raspando os dados do mês anterior ao atual e imprimindo mensagens no terminal*

*o programa também aceita a escolha do mês feita por parametro opcional -m ou -mes que aceita o número do mês 1...12 ou o nome do mês*

```python main.py -m 1```\
```python main.py -m janeiro```\
```python main.py -m 12``` \
```python main.py -m Dezembro```  
```python main.py -m atual```

*o mês pode ser especificado, também, como (sem diferenciar maiusculas/minusculas):*

```python main.py -m Corrente```;  ```python main.py -m passado```; ```python main.py -m Ultimo``` 

### para rodar apenas api
```python main.py --api```
*para executar apenas a api do projeto ex: rodou uma vez a api foi iniciada, e agora quer fazer um novo teste direto na api ou apenas quer consultar os dados*

## Api pública
acesse localhost:8000/api, deve ser retornado/exibido a mensagem: 
```{"mensagem":"Api para consulta de DOMs da Prefeitura de Natal"}```

Para adicionar um DOM ao banco pela api
```
curl -X POST "http://localhost:8000/api/doms" \
     -H "Content-Type: application/json" \
     -d '{
       "titulo": "DOM Março 2025",
       "mes": "março",
       "url": "https://natal.rn.gov.br/dom-marco-2025.pdf",
       "nome_arquivo": "dom_marco_2025.pdf"
     }'
```
Para recuperar todos os DOMs
```
curl -X GET "http://localhost:8000/api/doms"
```

Para recuperar todos os DOMs do mês específico (ex Janeiro)
```
curl -X GET "http://localhost:8000/api/doms/Janeiro"
```
### execução gravada
*clique para assistir*

[![video_execucao_temp](https://img.youtube.com/vi/ViE4HoIzLPc/0.jpg)](https://www.youtube.com/watch?v=ViE4HoIzLPc)

*aviso: Esse teste foi executado usando uma rede lenta, pois o IP da minha rede principal está temporariamente bloquado por excesso de requisições (testes e retestes). Tanto a performance, velocidade como algumas exceções não ocorrerão em condições normais.*

### para rodar teste

```python main.py --test``` 
*para executar um teste programado raspando e aplicando todo o processamento exigido pelo desafio em todos os meses do ano atual (2025). Esse teste no momento atual raspa, baixa, envia, persiste e expõe os dados relativos a 217 DOMs (edição do diário oficial municipal)*

### mensagens e logs no terminal

```python main.py --verbose``` *(-v na forma curta)
para habilitar mensagens e logs no terminal*

### ajuda
```python main.py --help``` *(-h na forma curta) para obter ajuda no terminal*

## Descrição do Desafio
O projeto trata-se da minha solução contra o Desafio Técnico – Desenvolvedor Python ***** (Automação com Selenium)
Os requisitos funcionais do programa/solução são:
    
1. Acesse o site da prefeitura de Natal com Selenium 
2. Após coletar os arquivos, faça o upload deles para o site https://0x0.st
3. Armazenar em um Banco de Dados PostgreSQL
4. Criar Rota na API de Acesso Público
5. Disponibilize o código em um repositório Git público, acompanhado de um arquivo README.md que explique de forma clara

### Sobre a Solução
Modularizei encapsulando o código por responsabilidades bem definidas:

raspador.py: Web scraping com Selenium\
coletor.py: Download de arquivos\
api_externa.py: Upload para 0x0.st\
banco_de_dados.py: Persistência PostgreSQL com querys pura\
api_publica_v2.py: Api com FastAPI, Pydantic e SQL Alchemy\
api_publica_v1.py (deprecated): Trata-se da primeira versão da api que fiz 

Uma estruturação diferente poderia ser implementada, porém dado ao escopo e objetivo do projeto essa estruturação simples foi percebida como adequada.

Toda a implementação foi pensada para ser evoluida e escalável, o teste ```python main.py --test``` demonstra a capacidade atual que o programa tem de lidar com múltiplos meses
 
 Implementei algumas otimizações opcionais como a maximização de elementos por página. Essa otimização em questão, caso desativada, demonstra que o programa raspa os dados corretamente mesmo em casos de múltiplas páginas. Caso houvesse mais de 100 DOMs em um mês essa solução continua correta.

 A solução também foi testada ajustando o relógio em todos os meses possíveis, assim foi identificado que o único caso de raspagem de mês anterior precisar alterar o ano é em Janeiro. Janeiro de 2025 raspa Dezembro de 2024 como o comando do desafio. 
 
    
