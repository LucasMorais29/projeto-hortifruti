import random
import time
import psycopg2
import os
from dotenv import load_dotenv

def conectar():
    load_dotenv()
    return psycopg2.connect(os.getenv("DB_URL"))

def atualizar_estoque(cursor, conn, id_produto, qtd):
    cursor.execute("""
        UPDATE tabela_hortifruti
        SET quantidade = quantidade - %s
        WHERE id = %s AND quantidade >= %s
    """, (qtd, id_produto, qtd))

    if cursor.rowcount == 0:
        print("Estoque insuficiente!")
    else:
        conn.commit()
        print("Venda registrada!")


carrinhos = {}

usuario_atual = None

def cadastro():
    while True:
        nome_usuario = input('Adicione o seu nome: ')
        if not nome_usuario:
            print('Cadastro interrompido')
            continue

        endereco = input('Adicione o seu endereço: ')
        if not endereco:
            print('Cadastro interrompido')
            continue

        senha = input('Adicione sua senha (6 dígitos): ')
        if len(senha) != 6 or not senha.isdigit():
            print('Senha inválida! Digite novamente.')
            continue

        try:
            conexao = conectar()
            cursor = conexao.cursor()

            cursor.execute(
                "INSERT INTO tabela_clientes (nome, endereco, senha_cartao) VALUES (%s, %s, %s)",
                (nome_usuario, endereco, senha)
            )

            conexao.commit()
            cursor.close()
            conexao.close()

            print("\nCadastro realizado com sucesso!")
            carrinhos[nome_usuario] = []
            menu()
            break

        except Exception as erro:
            print("Erro ao cadastrar no banco:", erro)
            continue
        finally:
            if cursor:
                cursor.close()
            if conexao:
                conexao.close()

def ver_catalogo():
    conexao = None
    cursor = None

    try:    
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("""SELECT id, produto, preco, quantidade
        FROM tabela_hortifruti
        ORDER BY id""")
        produtos = cursor.fetchall()


        cursor.execute("SELECT nome FROM tabela_clientes")
        nomes_cadastrados = [row[0] for row in cursor.fetchall()]

        global usuario_atual

        while True:
            nome_usuario = input('Digite o nome que você se cadastrou: ')

            if nome_usuario not in nomes_cadastrados:
                print('Nome não encontrado no sistema! Digite novamente.')
                continue
            else:
                print(f'Bem-vindo, {nome_usuario}!')
                usuario_atual = nome_usuario

            if nome_usuario not in carrinhos:
                carrinhos[nome_usuario] = []

            carrinho_do_usuario = carrinhos[nome_usuario]
            break
        
        while True:
            print("\n--- LISTA DE PRODUTOS ---")

            for produto in produtos:
                id_produto = produto[0]
                nome = produto[1]
                preco = produto[2]
                quantidade = produto[3]
                print(f"ID: {id_produto} | Produto: {nome} | Preço: R${preco:.2f} | Quantidade: {quantidade}")
                print()

            pesquisa = input('Selecione o item que deseja ver (ou digite "sair"): ')

            if pesquisa.lower() == 'sair':
                print('Processo finalizado')
                return menu()

            resultados = [
                (id_produto, nome, preco, quantidade)
                for id_produto, nome, preco, quantidade in produtos
                if pesquisa.lower() in nome.lower()
            ]

            if not resultados:
                print('Desculpe, não achamos nenhum item com este nome.')
                continue

            if len(resultados) == 1:
                produto_encontrado = resultados[0]

            else:
                print("\nForam encontrados vários produtos similares:")
                for i, (id_produto, nome, preco, quantidade) in enumerate(resultados, start=1):
                    print(f"({i}) {nome} - R${preco:.2f} | Estoque: {quantidade}")

                while True:
                    escolha_item = input("Escolha o número do item desejado: ")
                    if escolha_item.isdigit() and 1 <= int(escolha_item) <= len(resultados):
                        produto_encontrado = resultados[int(escolha_item) - 1]
                        break
                    else:
                        print("Opção inválida! Digite apenas um número da lista.")


            id_produto, nome, preco, quantidade = produto_encontrado
            print()
            print(f"ID: {id_produto} | Produto: {nome} | Preço: R${preco:.2f} | Quantidade: {quantidade}")
            print()

            adicionar_ao_carrinho = input('Deseja adicionar este item no carrinho? (1)Sim (2)Não: ')
            print()
            
            if adicionar_ao_carrinho == '1':
                while True:
                    quantidade_compra = int(input('Indique a quantidade que você deseja comprar: '))
                    print()
                    if quantidade == 0:
                        print('Desculpe, mas este produto acabou no estoque.')
                        print()
                        break

                    elif quantidade_compra > quantidade:
                        print('Quantidade maior do que o estoque, tente novamente.')
                        print()
                        continue

                    else:
                        carrinho_do_usuario.append({
                            "id": id_produto,
                            "nome": nome,
                            "preco": preco,
                            "quantidade": quantidade_compra
                        })
                        print()
                        print('Produto adicionado ao carrinho!')
                        print()
                        break

            elif adicionar_ao_carrinho == '2':
                print()
                print('Certo! Vamos selecionar outro produto.')
                print()
                continue
            else:
                print()
                print('Por favor selecione uma opção válida.')
                print()
            
            adicionar_mais_itens = input('Deseja adicionar mais algum item ao carrinho? Sim(1) Não(2)')
            if adicionar_mais_itens == '1':
                continue
            elif adicionar_mais_itens == '2':
                print()
                ver_carrinho(nome_usuario)
                print()
            else:
                print('Por favor, digite uma opção válida')
                continue
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()
        

def ver_carrinho(nome_usuario):

    carrinho_do_usuario = carrinhos.get(nome_usuario, [])

    if not carrinho_do_usuario:
        print("\nSeu carrinho está vazio!")
        return
    
    total_geral = 0

    for item in carrinho_do_usuario:
        subtotal = item["preco"] * item["quantidade"]
        total_geral += subtotal

        print(f"""
                ID do Item: {item['id']}
                Produto: {item['nome']}
                Preço Unitário: R$ {item['preco']:.2f}
                Quantidade: {item['quantidade']}
                Subtotal: R$ {subtotal:.2f}
                ----------------------------------------""")

    print(f"TOTAL DA COMPRA: R$ {total_geral:.2f}")

    while True:
        print('\nO que deseja fazer agora?')
        print('(1) Ir para pagamento')
        print('(2) Voltar ao catálogo')
        print('(3) Remover um item do carrinho')
        print('(4) Esvaziar carrinho')

        escolha = input('Escolha uma opção:  ')

        if escolha == '1':
            pagamento(nome_usuario)
            break
        elif escolha == '2':
            ver_catalogo(nome_usuario)
            break
        elif escolha == '3':
            remover_item_carrinho(nome_usuario)
        elif escolha == '4':
            carrinho_do_usuario.clear()
            print("Carrinho esvaziado!")
            menu()
        else:
            print('Por favor, digite uma opção válida')
    

    
def remover_item_carrinho(nome_usuario):

    carrinho_do_usuario = carrinhos.get(nome_usuario, [])

    if not carrinho_do_usuario:
        print("\nSeu carrinho está vazio!")
        return

    for i, item in enumerate(carrinho_do_usuario, start=1):
        print(f"{i} - {item['nome']} (Qtd: {item['quantidade']})")

    try:
        item_a_ser_removido = int(input('Digite qual item você deseja remover: '))
        indice = item_a_ser_removido - 1

        if indice < 0 or indice >= len(carrinho_do_usuario):
            print("Opção inválida!")
            return

        item_escolhido = carrinho_do_usuario[indice]

        quantidade_a_remover = int(
            input(f"Quantas unidades deseja remover? (Máx: {item_escolhido['quantidade']}): ")
        )

        if quantidade_a_remover <= 0:
            print("Quantidade inválida!")
            return

        if quantidade_a_remover > item_escolhido['quantidade']:
            print("Quantidade maior que a existente no carrinho!")
            return

        if quantidade_a_remover == item_escolhido['quantidade']:
            del carrinho_do_usuario[indice]
            print("Item removido totalmente do carrinho!")
        else:
            item_escolhido['quantidade'] -= quantidade_a_remover
            print("Quantidade atualizada no carrinho!")

    except ValueError:
        print("Digite apenas números!")

    ver_carrinho(nome_usuario)

    menu()
        
def pagamento(nome_usuario):
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("SELECT senha_cartao FROM tabela_clientes WHERE nome = %s", (nome_usuario,))
        resultado = cursor.fetchone()

        if not resultado:
            print("Usuário não encontrado!")
            return

        senha_correta = resultado[0]

        total_geral = 0

        carrinho_usuario = carrinhos[nome_usuario]

        for item in carrinho_usuario:
            subtotal = item["preco"] * item["quantidade"]
            total_geral += subtotal

            print(f"""
                ID do Item: {item['id']}
                Produto: {item['nome']}
                Preço Unitário: R$ {item['preco']:.2f}
                Quantidade: {item['quantidade']}
                Subtotal: R$ {subtotal:.2f}
                ----------------------------------------""")

            print(f"TOTAL DA COMPRA: R$ {total_geral:.2f}")


        while True:
                print('Como deseja pagar?')
                print('(1) Débito')
                print('(2) Crédito')
                print('(3) Pix')

                escolha = input('Escolha uma opção: ')
                print()

                if escolha == '1':

                        while True:
                            print('(1) Elo')
                            print('(2) Mastercard')
                            print('(3) Visa')
                            print('(4) Hipercard')

                            escolha_bandeira = int(input('Escolha uma opção: '))
                            print()

                            if escolha_bandeira not in (1, 2, 3, 4):
                                print('Por favor escolha uma opção válida')
                                print()
                                continue

                            while True:
                                senha_digitada = input('Digite sua senha (6 dígitos): ')
                                print()

                                if len(senha_digitada) != 6 or not senha_digitada.isdigit():
                                    print('Senha inválida! Digite novamente')
                                    print()
                                    continue

                                if senha_digitada != senha_correta:
                                    print('Senha incorreta! Tente novamente.')
                                    print()
                                    continue

                                print('Compra finalizada com sucesso!')
                                print()
        
                                for item in carrinho_usuario:
                                    atualizar_estoque(cursor, conexao, item["id"], item["quantidade"])

                                    carrinhos[nome_usuario].clear()

                                return menu()


                elif escolha == '2':

                    while True:
                            print('Qual a bandeira do seu cartão?')
                            print('(1) Elo')
                            print('(2) Mastercard')
                            print('(3) Visa')
                            print('(4) Hipercard')

                            escolha_bandeira = int(input('Escolha uma opção: '))
                            print()

                            if escolha_bandeira not in (1, 2, 3, 4):
                                print('Por favor escolha uma opção válida')
                                print()
                                continue

                            else:
                                parcelar = int(input('Deseja parcelar a compra? (1)Sim (2)Não'))
                                print()
                                if parcelar == 1:
                                    quantas_parcelas = int(input('Em quantas parcelas deseja fazer? '))
                                    if quantas_parcelas > 12:
                                        print('Não é possível fazer este número de parcelas!')
                                        print()
                                        continue
                                    else:
                                        valor_parcelado = total_geral / quantas_parcelas
                                        print(f"""
                                            ID do Item: {item['id']}
                                            Produto: {item['nome']}
                                            Preço Unitário: R$ {item['preco']:.2f}
                                            Quantidade: {item['quantidade']}
                                            Subtotal: R$ {subtotal:.2f}
                                            ----------------------------------------""")

                                        print(f"TOTAL DA COMPRA: R$ {total_geral:.2f}")
                                        print(f"TOTAL DE CADA PARCELA: R${valor_parcelado:.2f}")
                                        print()
                                        
                                        while True:
                                            senha_digitada = input('Digite sua senha (6 dígitos): ')
                                            print()

                                            if len(senha_digitada) != 6 or not senha_digitada.isdigit():
                                                print('Senha inválida! Digite novamente')
                                                print()
                                                continue

                                            if senha_digitada != senha_correta:
                                                print("Senha incorreta! Tente novamente.")
                                                print()
                                                continue

                                            else:
                                                print('Compra finalizada com sucesso!')
                                                print()
                                                for item in carrinho_usuario:
                                                    atualizar_estoque(cursor, conexao, item["id"], item["quantidade"])

                                                    carrinhos[nome_usuario].clear()
                                                
                                                return menu()

                                elif parcelar == 2:
                                    while True:
                                        senha_digitada = input('Digite sua senha (6 dígitos): ')
                                        print()

                                        if len(senha_digitada) != 6 or not senha_digitada.isdigit():
                                            print('Senha inválida! Digite novamente')
                                            print()
                                            continue

                                        if senha_digitada != senha_correta:
                                            print("Senha incorreta! Tente novamente.")
                                            print()
                                            continue

                                        else:
                                            print('Compra finalizada com sucesso!')
                                            print()
                                            for item in carrinho_usuario:
                                                atualizar_estoque(cursor, conexao, item["id"], item["quantidade"])

                                                carrinhos[nome_usuario].clear()

                                            return menu()
                                    
                                else:
                                    print('Por favor digite uma opção válida')
                                    print()
                                    continue
                
                elif escolha == '3':
                    
                    chave_pix = ''.join([str(random.randint(0, 9)) for _ in range(15)])
                    print(f'Total a pagar: {total_geral}')

                    print("Escolha a forma de pagamento PIX:")
                    print("(1) Copiar chave")
                    print("(2) Escanear QR Code")
        
                    opcao = input("Opção: ")
                    print()

                    if opcao == '1':
                        print(f"Chave Pix: {chave_pix}")

                        insira_chave_pix = input('Insira a chave pix: ')
                        time.sleep(2.5)

                        if insira_chave_pix == chave_pix:
                            while True:
                                senha_digitada = input('Digite sua senha (6 dígitos): ')
                                print()

                                if len(senha_digitada) != 6 or not senha_digitada.isdigit():
                                    print('Senha inválida! Digite novamente')
                                    print()
                                    continue

                                if senha_digitada != senha_correta:
                                    print("Senha incorreta! Tente novamente.")
                                    print()
                                    continue

                                else:
                                    print('Compra finalizada com sucesso!')
                                    print()
                                    for item in carrinho_usuario:
                                        atualizar_estoque(cursor, conexao, item["id"], item["quantidade"])

                                        carrinhos[nome_usuario].clear()
                                    return menu()


                        else: 
                            print('Chave inserida incorretamente. Tente novamente')
                            print()
                            continue    

                    elif opcao == '2':
                        print("\nMostrando QR Code:")
                        print("""
                            
                        ▓▓█ █ ▓█▓ ▓▓█▓▓
                        █ ▓ ▓ ▓ █ ▓█ ▓▓
                        ▓█ ▓██ ▓██ █ ▓█
                        """)
                        
                        print("\nAguardando confirmação do pagamento...")
                        time.sleep(2)

                        while True:
                            senha_digitada = input('Digite sua senha (6 dígitos): ')
                            print()

                            if len(senha_digitada) != 6 or not senha_digitada.isdigit():
                                print('Senha inválida! Digite novamente')
                                print()
                                continue

                            if senha_digitada != senha_correta:
                                print("Senha incorreta! Tente novamente.")
                                print()
                                continue

                            else:
                                print('Compra finalizada com sucesso!')
                                print()
                                for item in carrinho_usuario:
                                    atualizar_estoque(cursor, conexao, item["id"], item["quantidade"])

                                    carrinhos[nome_usuario].clear()
                                return menu()
                            
                
                else:
                    print('Por favor digite uma opção válida')
    finally:
        if cursor:
            cursor.close()
        if conexao:
            conexao.close()

def menu():
    global usuario_atual

    while True:
        print('''\nSelecione a opção desejada:
        (1) Realizar cadastro
        (2) Ver catálogo
        (3) Ver carrinho
        (4) Remover item do carrinho
        (5) Pagamento''')

        selecao = input('> ')

        if selecao == '1':
            cadastro()
        elif selecao == '2':
            ver_catalogo()
        elif selecao == '3':
            if usuario_atual:
                ver_carrinho(usuario_atual)
            else:
                print("Você precisa realizar o cadastro ou fazer o login no catálogo")
        elif selecao == '4':
            if usuario_atual:
                remover_item_carrinho(usuario_atual)
            else:
                print("Você precisa realizar o cadastro ou fazer o login no catálogo")
        elif selecao == '5':
            if usuario_atual:
                pagamento(usuario_atual)
            else:
                print("Você precisa realizar o cadastro ou fazer o login no catálogo")
        else:
            print('Por favor selecione uma opção válida')
            continue
        
menu()
