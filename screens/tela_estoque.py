# screens/tela_estoque.py
import customtkinter as ctk
import sqlite3
from components.botao import Botao

class TelaEstoque(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.produtos = []
        self.produto_selecionado_index = None

        # === Conexão com banco de dados ===
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()
        self.criar_tabela_estoque()

        # ===== Frame topo =====
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)
        Botao(frame_topo, "← Back", self.voltar_menu, pad_x=5, pad_y=5).pack(side="left")
        titulo = ctk.CTkLabel(frame_topo, text="Estoque", font=("Arial", 24, "bold"))
        titulo.pack(side="left", padx=20)

        # ===== Frame de botões =====
        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=10, padx=20, fill="x")
        Botao(frame_botoes, "+", self.mostrar_area_criacao, pad_x=5, pad_y=5).pack(side="left")
        Botao(frame_botoes, "Del", self.deletar_produto, pad_x=5, pad_y=5).pack(side="left")
        Botao(frame_botoes, "Recarregar", self.recarregar, pad_x=5, pad_y=5).pack(side="left")

        # ===== Frame de criação de produto =====
        self.frame_criacao = ctk.CTkFrame(self)
        self.frame_criacao.pack_forget()

        self.id_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="ID")
        self.id_entry.grid(row=0, column=0, padx=5, pady=5)
        self.nome_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Nome")
        self.nome_entry.grid(row=0, column=1, padx=5, pady=5)
        self.tipo_var = ctk.StringVar(value="Camisa")
        ctk.CTkOptionMenu(self.frame_criacao, values=["Camisa", "Short"], variable=self.tipo_var).grid(row=0, column=2, padx=5, pady=5)
        self.quantidade_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Quantidade")
        self.quantidade_entry.grid(row=1, column=0, padx=5, pady=5)
        self.cor_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Cor")
        self.cor_entry.grid(row=1, column=1, padx=5, pady=5)
        self.valor_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Valor unitário (R$)")
        self.valor_entry.grid(row=2, column=0, padx=5, pady=5)
        self.lucro_entry = ctk.CTkEntry(self.frame_criacao, placeholder_text="Lucro (%) ou R$")
        self.lucro_entry.grid(row=2, column=1, padx=5, pady=5)
        Botao(self.frame_criacao, "Adicionar Produto", self.adicionar_produto, largura=200).grid(row=2, column=2, padx=5, pady=5)

        # ===== Frame lista de produtos =====
        self.frame_lista = ctk.CTkScrollableFrame(self, width=760, height=300, corner_radius=10)
        self.frame_lista.pack(pady=20, padx=20, fill="both", expand=True)

        self.carregar_produtos()  # carrega do banco

    # ==== Banco de dados ====
    def criar_tabela_estoque(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS estoque (
                id TEXT PRIMARY KEY,
                nome TEXT,
                tipo TEXT,
                quantidade INTEGER,
                cor_principal TEXT,
                valor_unitario REAL,
                lucro TEXT
            )
        """)
        self.conn.commit()

    def carregar_produtos(self):
        self.cursor.execute("SELECT * FROM estoque")
        rows = self.cursor.fetchall()
        self.produtos = []
        for row in rows:
            self.produtos.append({
                "id": row[0],
                "nome": row[1],
                "tipo": row[2],
                "quantidade": row[3],
                "cor_principal": row[4],
                "valor_unitario": row[5],
                "lucro": row[6]
            })
        self.atualizar_lista()

    # Mostrar/ocultar criação
    def mostrar_area_criacao(self):
        if self.frame_criacao.winfo_ismapped():
            self.frame_criacao.pack_forget()
        else:
            self.frame_criacao.pack(pady=10, padx=20, fill="x")

    # Voltar menu
    def voltar_menu(self):
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # Adicionar produto ao banco
    def adicionar_produto(self):
        try:
            produto = {
                "id": self.id_entry.get(),
                "nome": self.nome_entry.get(),
                "tipo": self.tipo_var.get(),
                "quantidade": int(self.quantidade_entry.get()),
                "cor_principal": self.cor_entry.get(),
                "valor_unitario": float(self.valor_entry.get()),
                "lucro": self.lucro_entry.get()
            }
            self.cursor.execute("""
                INSERT INTO estoque (id, nome, tipo, quantidade, cor_principal, valor_unitario, lucro)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (produto["id"], produto["nome"], produto["tipo"], produto["quantidade"],
                  produto["cor_principal"], produto["valor_unitario"], produto["lucro"]))
            self.conn.commit()
            self.limpar_campos()
            self.carregar_produtos()
        except Exception as e:
            print("Erro ao adicionar produto:", e)

    def limpar_campos(self):
        self.id_entry.delete(0, ctk.END)
        self.nome_entry.delete(0, ctk.END)
        self.quantidade_entry.delete(0, ctk.END)
        self.cor_entry.delete(0, ctk.END)
        self.valor_entry.delete(0, ctk.END)
        self.lucro_entry.delete(0, ctk.END)

    # Deletar produto do banco
    def deletar_produto(self):
        if self.produto_selecionado_index is not None:
            produto = self.produtos[self.produto_selecionado_index]
            self.cursor.execute("DELETE FROM estoque WHERE id=?", (produto["id"],))
            self.conn.commit()
            self.produto_selecionado_index = None
            self.carregar_produtos()
        else:
            print("Nenhum produto selecionado")

    def recarregar(self):
        self.carregar_produtos()

    # Atualiza lista e permite seleção
    def atualizar_lista(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        for index, produto in enumerate(self.produtos):
            texto = f"ID: {produto['id']} | Nome: {produto['nome']} | Tipo: {produto['tipo']} | Qtd: {produto['quantidade']} | Cor: {produto['cor_principal']} | Valor: R${produto['valor_unitario']} | Lucro: {produto['lucro']}"
            label = ctk.CTkLabel(self.frame_lista, text=texto, font=("Arial", 14), anchor="w")
            label.pack(pady=3, padx=5, fill="x")
            label.bind("<Button-1>", lambda e, i=index: self.selecionar_produto(i))

    # Selecionar produto
    def selecionar_produto(self, index):
        self.produto_selecionado_index = index
        for i, widget in enumerate(self.frame_lista.winfo_children()):
            if i == index:
                widget.configure(fg_color="#87CEFA")  # azul claro
            else:
                widget.configure(fg_color=self.cget("fg_color") or "transparent")
