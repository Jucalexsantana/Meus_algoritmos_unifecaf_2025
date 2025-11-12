import uuid

# --- VARIÁVEIS GLOBAIS DE CONTROLE E ARMAZENAMENTO ---
CAPACIDADE_CAIXA = 10
caixa_atual = []
caixas_fechadas = []
pecas_reprovadas = [] # Armazena peças reprovadas para o menu de listagem
pecas_aprovadas = [] # Armazena peças aprovadas para o menu de listagem (todas)

total_aprovadas = 0
total_reprovadas = 0
motivos_reprovacao = {
    "Peso Fora da Faixa": 0,
    "Cor Inválida": 0,
    "Comprimento Fora da Faixa": 0
}

# --- CRITÉRIOS DE QUALIDADE ---
LIMITE_PESO_MIN = 95
LIMITE_PESO_MAX = 105
CORES_VALIDAS = ["azul", "verde"]
LIMITE_COMPRIMENTO_MIN = 10
LIMITE_COMPRIMENTO_MAX = 20

# -------------------------- FUNÇÕES DE LÓGICA DE NEGÓCIO --------------------------

def avaliar_peca(peca):
    """
    Avalia se a peça atende aos critérios de qualidade.
    Retorna (True, None) se aprovada, ou (False, motivo_falha) se reprovada.
    """
    erros = []

    # 1. Avaliação do Peso (em gramas)
    if not (LIMITE_PESO_MIN <= peca['peso'] <= LIMITE_PESO_MAX):
        erros.append("Peso Fora da Faixa")

    # 2. Avaliação da Cor
    if peca['cor'].lower() not in CORES_VALIDAS:
        erros.append("Cor Inválida")

    # 3. Avaliação do Comprimento (em centímetros)
    if not (LIMITE_COMPRIMENTO_MIN <= peca['comprimento'] <= LIMITE_COMPRIMENTO_MAX):
        erros.append("Comprimento Fora da Faixa")

    if erros:
        return False, "; ".join(erros)
    else:
        return True, None

def fechar_caixa():
    """Move a caixa atual para o armazenamento de caixas fechadas e inicia uma nova."""
    global caixa_atual
    # Cria uma cópia da caixa_atual antes de limpar
    caixa_para_fechar = list(caixa_atual)
    caixas_fechadas.append(caixa_para_fechar)
    print(f"\n📦 CAIXA FECHADA: {len(caixas_fechadas)}ª caixa completa com {CAPACIDADE_CAIXA} peças!")
    caixa_atual = [] # Inicia nova caixa

def processar_peca(peca):
    """Recebe a peça, avalia, atualiza contadores e armazena se aprovada."""
    global total_aprovadas, total_reprovadas

    aprovada, motivo_falha = avaliar_peca(peca)

    if aprovada:
        # 1. PEÇA APROVADA
        total_aprovadas += 1
        pecas_aprovadas.append(peca)
        caixa_atual.append(peca)
        print(f"✅ ID {peca['id']} APROVADA. Peças na caixa: {len(caixa_atual)}/{CAPACIDADE_CAIXA}")

        # 2. Verificação de Capacidade
        if len(caixa_atual) == CAPACIDADE_CAIXA:
            fechar_caixa()

    else:
        # 3. PEÇA REPROVADA
        total_reprovadas += 1
        peca['motivo_reprovacao'] = motivo_falha
        pecas_reprovadas.append(peca)

        falhas = motivo_falha.split("; ")
        for falha in falhas:
            if falha in motivos_reprovacao:
                motivos_reprovacao[falha] += 1
        print(f"❌ ID {peca['id']} REPROVADA. Motivo(s): {motivo_falha}")

# -------------------------- FUNÇÕES DO MENU INTERATIVO --------------------------

def cadastrar_nova_peca():
    """Solicita dados da peça e a processa."""
    print("\n--- CADASTRO DE NOVA PEÇA ---")
    try:
        # Usa UUID para garantir ID único, simulando um sistema real
        peca_id = str(uuid.uuid4()).split('-')[0].upper()
        print(f"ID da Peça gerado automaticamente: {peca_id}")

        peso = float(input("Digite o peso da peça (g): "))
        cor = input("Digite a cor da peça (azul ou verde): ").strip()
        comprimento = float(input("Digite o comprimento da peça (cm): "))

        nova_peca = {
            'id': peca_id,
            'peso': peso,
            'cor': cor,
            'comprimento': comprimento
        }
        processar_peca(nova_peca)

    except ValueError:
        print("🛑 ERRO: Por favor, digite valores numéricos válidos para peso e comprimento.")
    except Exception as e:
        print(f"🛑 ERRO inesperado: {e}")

def listar_pecas():
    """Lista peças aprovadas e reprovadas."""
    print("\n--- LISTAGEM DE PEÇAS ---")
    print(f"Aprovadas ({len(pecas_aprovadas)}):")
    if pecas_aprovadas:
        for p in pecas_aprovadas:
            print(f"  [Aprovada] ID: {p['id']}, Peso: {p['peso']}g, Cor: {p['cor']}, Comp.: {p['comprimento']}cm")
    else:
        print("  Nenhuma peça aprovada ainda.")

    print(f"\nReprovadas ({len(pecas_reprovadas)}):")
    if pecas_reprovadas:
        for p in pecas_reprovadas:
            print(f"  [REPROVADA] ID: {p['id']}, Peso: {p['peso']}g, Motivo: {p['motivo_reprovacao']}")
    else:
        print("  Nenhuma peça reprovada ainda.")

def remover_peca_cadastrada():
    """Simula a remoção de uma peça pelo ID."""
    print("\n--- REMOÇÃO DE PEÇA ---")
    peca_id = input("Digite o ID da peça a ser removida: ").strip().upper()

    # Tenta remover das aprovadas
    peca_removida = None
    
    # 1. Tenta remover da caixa atual
    for i, p in enumerate(caixa_atual):
        if p['id'] == peca_id:
            peca_removida = caixa_atual.pop(i)
            break
    
    # 2. Tenta remover das reprovadas
    if not peca_removida:
        for i, p in enumerate(pecas_reprovadas):
            if p['id'] == peca_id:
                peca_removida = pecas_reprovadas.pop(i)
                # Também ajusta o contador de reprovação e global
                if 'motivo_reprovacao' in peca_removida:
                     falhas = peca_removida['motivo_reprovacao'].split("; ")
                     for falha in falhas:
                         if falha in motivos_reprovacao:
                             motivos_reprovacao[falha] -= 1
                global total_reprovadas
                total_reprovadas -= 1
                break

    # 3. Se removida da caixa atual, ajusta o contador global e a lista principal
    if peca_removida:
        # Ajusta a lista geral de aprovadas
        for i, p in enumerate(pecas_aprovadas):
            if p['id'] == peca_id:
                pecas_aprovadas.pop(i)
                break
        
        if 'motivo_reprovacao' not in peca_removida: # Era uma peça aprovada
            global total_aprovadas
            total_aprovadas -= 1
            print(f"🗑️ Peça APROVADA ID {peca_id} removida da caixa atual.")
        else:
            print(f"🗑️ Peça REPROVADA ID {peca_id} removida do registro.")
    else:
        print(f"⚠️ Peça ID {peca_id} não encontrada na caixa atual ou no registro de reprovadas.")
        print("NOTA: Peças em caixas FECHADAS não podem ser removidas neste sistema.")


def listar_caixas_fechadas():
    """Lista o conteúdo das caixas que atingiram a capacidade máxima."""
    print("\n--- CAIXAS FECHADAS ---")
    if caixas_fechadas:
        for i, caixa in enumerate(caixas_fechadas):
            print(f"📦 Caixa #{i+1} (Peças: {len(caixa)}):")
            for peca in caixa:
                print(f"  > ID: {peca['id']}, Peso: {peca['peso']}g, Cor: {peca['cor']}")
    else:
        print("Nenhuma caixa foi fechada ainda.")
    
    # Exibe a caixa atual, se houver
    if caixa_atual:
        print(f"\n📦 Caixa Atual (Aberta, Peças: {len(caixa_atual)}/{CAPACIDADE_CAIXA}):")
        for peca in caixa_atual:
            print(f"  > ID: {peca['id']}, Peso: {peca['peso']}g, Cor: {peca['cor']}")
    else:
        print("Caixa atual está vazia ou foi fechada recentemente.")

def gerar_relatorio():
    """Gera e exibe o relatório consolidado de produção e qualidade."""
    print("\n" + "="*70)
    print("                 📋 RELATÓRIO CONSOLIDADO DE PRODUÇÃO E QUALIDADE")
    print("="*70)

    # Contabiliza a última caixa para o relatório final (sem alterar o estado global)
    total_caixas_fechadas = len(caixas_fechadas)
    
    if caixa_atual:
        total_caixas_utilizadas = total_caixas_fechadas + 1
        pecas_na_ultima_caixa = len(caixa_atual)
    else:
        total_caixas_utilizadas = total_caixas_fechadas
        pecas_na_ultima_caixa = 0

    print(f"✅ Total de Peças Aprovadas: {total_aprovadas}")
    print(f"❌ Total de Peças Reprovadas: {total_reprovadas}")
    print("-" * 70)
    print(f"📦 Quantidade de Caixas Utilizadas: {total_caixas_utilizadas}")
    if pecas_na_ultima_caixa > 0:
        print(f"(A última caixa, a de número {total_caixas_utilizadas}, possui {pecas_na_ultima_caixa} peças e está aberta.)")

    print("\nDetalhe das Reprovações (Motivo e Contagem):")
    tem_reprovacoes = False
    for motivo, count in motivos_reprovacao.items():
        if count > 0:
            print(f"  - {motivo}: {count} ocorrência(s)")
            tem_reprovacoes = True
    if not tem_reprovacoes:
        print("  Nenhuma reprovação registrada.")

    print("="*70)

def menu_principal():
    """Exibe o menu principal e processa a escolha do usuário."""
    while True:
        print("\n" + "="*40)
        print("DESAFIO DE AUTOMAÇÃO - GESTÃO DE PEÇAS")
        print("="*40)
        print("1. Cadastrar nova peça (Entrada de Dados)")
        print("2. Listar peças aprovadas/reprovadas")
        print("3. Remover peça cadastrada (da caixa atual ou reprovadas)")
        print("4. Listar caixas fechadas")
        print("5. Gerar relatório final")
        print("0. Sair do Sistema")
        print("-" * 40)
        
        escolha = input("Escolha uma opção: ").strip()

        if escolha == '1':
            cadastrar_nova_peca()
        elif escolha == '2':
            listar_pecas()
        elif escolha == '3':
            remover_peca_cadastrada()
        elif escolha == '4':
            listar_caixas_fechadas()
        elif escolha == '5':
            gerar_relatorio()
        elif escolha == '0':
            print("Saindo do sistema. Obrigado por usar o protótipo de automação.")
            break
        else:
            print("Opção inválida. Por favor, escolha um número de 0 a 5.")

# --- INÍCIO DO PROGRAMA ---
if __name__ == "__main__":
    menu_principal()