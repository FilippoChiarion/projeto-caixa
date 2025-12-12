from vespa.package import ApplicationPackage, Field
from vespa.deployment import VespaDocker

# 1. Configuração do Banco
app_package = ApplicationPackage(name="caixabot")

app_package.schema.add_fields(
    # ID
    Field(name="id", type="string", indexing=["attribute", "summary"]),
    # Título
    Field(name="titulo", type="string", indexing=["index", "summary"], index="enable-bm25"),
    # Conteúdo
    Field(name="conteudo", type="string", indexing=["index", "summary"], index="enable-bm25"),
    # Vetor (IA)
    Field(name="embedding", type="tensor<float>(x[384])", indexing=["attribute", "index"], attribute=["distance-metric: angular"])
)

# 2. Conectar no Docker (A CORREÇÃO ESTÁ AQUI)
# Usamos esse comando ".from_..." para pegar o container que você já subiu manualmente
print("🐳 Procurando o container 'vespa'...")
try:
    vespa_docker = VespaDocker.from_container_name_or_id("vespa")
    
    # 3. Fazer o Deploy
    print("⏳ Conectando e enviando configuração... (Isso pode demorar 1 minutinho)")
    app = vespa_docker.deploy(application_package=app_package)
    print("✅ SUCESSO! O Vespa foi configurado e está pronto.")

except Exception as e:
    print(f"❌ Deu erro: {e}")
    print("Dica: Verifique se o container está rodando com 'docker ps'")