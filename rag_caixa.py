from vespa.application import Vespa
from sentence_transformers import SentenceTransformer
import ollama

# --- 1. CONEXÃO ---
print("🔌 Conectando ao Vespa...")
try:
    app = Vespa(url="http://localhost", port=8080)
    print("✅ Vespa conectado!")
except Exception as e:
    print(f"❌ Erro ao conectar: {e}")
    exit()

print("🧠 Carregando modelo de vetores...")
encoder = SentenceTransformer('all-MiniLM-L6-v2')

# --- 2. DADOS DO USUÁRIO ---
formulario_usuario = {
    "fase": "Discovery (até 90 dias)",
    "titulo": "Assistente de Atendimento via Whatsapp",
    "descricao": "Quero criar um bot que responde clientes automaticamente.",
    "problema": "Os gerentes perdem muito tempo respondendo perguntas básicas.",
    "objetivos": "Reduzir tempo de espera.",
    "desafios": ""
}
print(f"\n📄 Analisando projeto: '{formulario_usuario['titulo']}'...")

# --- 3. BUSCA VETORIAL (CORRIGIDA) ---
vetor_busca = encoder.encode(formulario_usuario["descricao"]).tolist()

# Aqui estava o segredo: O Vespa quer o vetor formatado direitinho no 'hits'
yql = "select * from sources * where ({targetHits:3}nearestNeighbor(embedding, user_embedding));"

try:
    # Enviamos a query sem corpo JSON complexo, direto na API
    results = app.query(
        yql=yql,
        hits=3,
        ranking="default",
        body={
            "ranking.features.query(user_embedding)": vetor_busca
        }
    )
except Exception as e:
    # Se der erro (comum se o banco tiver vazio), a gente ignora pra não travar
    results = None

contexto_banco = ""
if results and hasattr(results, 'hits') and len(results.hits) > 0:
    print("\n🔎 Projetos similares encontrados:")
    for hit in results.hits:
        titulo = hit['fields'].get('titulo', 'Sem Título')
        conteudo = hit['fields'].get('conteudo', '')
        contexto_banco += f"- {titulo}: {conteudo}\n"
else:
    print("\n🔎 Nenhum projeto similar encontrado (Inovação total ou banco vazio).")

# --- 4. LLAMA ---
print("\n🤖 Llama gerando consultoria...")
prompt = f"""
Você é um Especialista de Inovação da Caixa.
Analise este projeto da fase {formulario_usuario['fase']}:

PROJETO:
- Ideia: {formulario_usuario['descricao']}
- Problema: {formulario_usuario['problema']}
- Objetivos: {formulario_usuario['objetivos']}

CONTEXTO DA EMPRESA:
{contexto_banco}

SUA TAREFA:
1. Valide o objetivo.
2. Cite 2 riscos técnicos.
3. Seja breve.
"""

resposta = ollama.generate(model='llama3.2', prompt=prompt)
print("\n" + "="*40)
print(resposta['response'])
print("="*40)