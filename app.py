from flask import Flask, render_template, request

app = Flask(__name__)

# Mapeamento para traduzir os códigos dos checkboxes para texto legível
MAPA_LABELS = {
    # Mercado
    "concorrencia": "Identificação de Concorrentes",
    "swot": "Análise SWOT (Forças/Fraquezas)",
    "diferencial": "Definição de Diferencial Competitivo",
    "lacunas": "Identificação de Lacunas de Mercado",
    
    # Clientes
    "perfil": "Definição de Perfil Demográfico",
    "necessidades": "Mapeamento de Dores e Necessidades",
    "habitoss": "Análise de Hábitos de Consumo",
    "persona": "Criação de Personas",
    
    # Marketing
    "posicionamento": "Posicionamento de Marca",
    "canais": "Definição de Canais de Venda",
    "fidelizacao": "Plano de Fidelização",
    "metricas": "Definição de Métricas (KPIs)",
    
    # Operação
    "local": "Estrutura/Local Adequado",
    "equipe": "Equipe Qualificada",
    "tecnologia": "Tecnologia e Equipamentos",
    "processos": "Processos Operacionais Definidos",
    
    # Finanças
    "faturamento": "Projeção de Faturamento",
    "fluxo": "Fluxo de Caixa",
    "ponto": "Cálculo do Ponto de Equilíbrio",
    "roi": "Cálculo do ROI (Retorno)"
}

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # 1. Coleta das respostas principais
        respostas = {
            "concorrencia": request.form.get("concorrencia"),
            "clientes": request.form.get("clientes"),
            "marketing": request.form.get("marketing"),
            "estrutura": request.form.get("estrutura"),
            "financeiro": request.form.get("financeiro")
        }

        # 2. Coleta das opções marcadas
        opcoes = {
            "concorrencia": request.form.getlist("conc_opcoes"),
            "clientes": request.form.getlist("clientes_opcoes"),
            "marketing": request.form.getlist("marketing_opcoes"),
            "estrutura": request.form.getlist("estrutura_opcoes"),
            "financeiro": request.form.getlist("financeiro_opcoes")
        }

        # Listas com TODOS os itens possíveis de cada categoria (para comparar o que falta)
        todos_itens = {
            "concorrencia": ["concorrentes", "swot", "diferencial", "lacunas"],
            "clientes": ["perfil", "necessidades", "habitoss", "persona"],
            "marketing": ["posicionamento", "canais", "fidelizacao", "metricas"],
            "estrutura": ["local", "equipe", "tecnologia", "processos"],
            "financeiro": ["faturamento", "fluxo", "ponto", "roi"]
        }

        detalhes = [] 

        # --- FUNÇÃO AUXILIAR INTELIGENTE (SEM LINKS) ---
        def analisar_pilar(nome_pilar, chave_categoria, resposta_principal):
            marcados = opcoes[chave_categoria]
            lista_todos = todos_itens[chave_categoria]
            
            # Calcula pontos
            if resposta_principal == "sim":
                pts = len(marcados) * 5
            else:
                pts = 0
                marcados = [] # Se respondeu "não", não tem nada marcado

            # Identifica QUAIS itens faltam
            itens_faltantes = [item for item in lista_todos if item not in marcados]
            
            # Traduz os códigos faltantes para texto bonito
            nomes_faltantes = [MAPA_LABELS.get(i, i) for i in itens_faltantes]

            # Gera Diagnóstico
            status = ""
            cor = ""
            texto = ""
            acao = ""

            if pts == 20:
                status = "Excelente"
                cor = "#27ae60" # Verde
                texto = f"A área de {nome_pilar} está completa."
                acao = "Monitore periodicamente para manter a qualidade."
            elif pts >= 10:
                status = "Em Desenvolvimento"
                cor = "#f39c12" # Laranja
                texto = f"Você iniciou bem em {nome_pilar}, mas o planejamento está incompleto."
                # Lista exatamente o que falta (apenas texto)
                lista_formatada = ", ".join(nomes_faltantes)
                acao = f"Implemente o seguinte: {lista_formatada}."
            else:
                status = "Crítico"
                cor = "#c0392b" # Vermelho
                if resposta_principal == "nao":
                    texto = f"A área de {nome_pilar} não foi planejada."
                    acao = "Prioridade Total: Comece estudando os fundamentos desta área."
                else:
                    texto = f"A área de {nome_pilar} está muito frágil."
                    lista_formatada = ", ".join(nomes_faltantes)
                    acao = f"Urgente! Você precisa definir: {lista_formatada}."
            
            return {"nome": nome_pilar, "pts": pts, "status": status, "cor": cor, "texto": texto, "acao": acao}

        # --- PROCESSAMENTO DOS PILARES ---
        detalhes.append(analisar_pilar("Mercado", "concorrencia", respostas["concorrencia"]))
        detalhes.append(analisar_pilar("Público-Alvo", "clientes", respostas["clientes"]))
        detalhes.append(analisar_pilar("Marketing", "marketing", respostas["marketing"]))
        detalhes.append(analisar_pilar("Operação", "estrutura", respostas["estrutura"]))
        detalhes.append(analisar_pilar("Finanças", "financeiro", respostas["financeiro"]))

        # Extrai apenas os pontos para o gráfico e soma total
        notas_pilares = [d['pts'] for d in detalhes]
        pontuacao = sum(notas_pilares)

        # --- PLANO DE AÇÃO MACRO ---
        plano_acao_macro = []
        pilares_vermelhos = [d['nome'] for d in detalhes if d['status'] == "Crítico"]
        pilares_amarelos = [d['nome'] for d in detalhes if d['status'] == "Em Desenvolvimento"]

        if len(pilares_vermelhos) > 0:
            plano_acao_macro.append(f"🔴 <strong>URGENTE:</strong> Resolva imediatamente as falhas em: {', '.join(pilares_vermelhos)}.")
            plano_acao_macro.append("⚠️ Não invista dinheiro alto até corrigir esses pilares críticos.")
        elif len(pilares_amarelos) > 0:
            plano_acao_macro.append(f"🟠 <strong>Melhoria Contínua:</strong> Foque em completar o planejamento de: {', '.join(pilares_amarelos)}.")
            plano_acao_macro.append("✅ Use as sugestões detalhadas acima para gabaritar esses itens.")
        else:
            plano_acao_macro.append("🌟 <strong>Excelência:</strong> Seu projeto está redondo. Foco total em execução e vendas.")

        # Nível Geral
        if pontuacao >= 80:
            nivel = "Alta"
            cor_geral = "#27ae60"
            recomendacao = "Negócio pronto para escalar."
        elif pontuacao >= 50:
            nivel = "Média"
            cor_geral = "#f39c12"
            recomendacao = "Potencial visível, mas requer ajustes pontuais."
        else:
            nivel = "Baixa"
            cor_geral = "#c0392b"
            recomendacao = "Alto risco. Refaça o planejamento."

        return render_template("resultado.html",
                               pontuacao=pontuacao,
                               notas_pilares=notas_pilares,
                               nivel=nivel,
                               cor=cor_geral,
                               recomendacao=recomendacao,
                               detalhes=detalhes,
                               plano_acao_macro=plano_acao_macro)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)