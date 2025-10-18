import customtkinter as ctk
import sqlite3
import random
import string
from datetime import datetime
from typing import List, Dict, Any, Optional
from components.botao import Botao


class TelaCompra(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        
        # Database connection
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()
        self.criar_tabelas()
        
        # State variables
        self.itens_compra: List[Dict[str, Any]] = []
        self.total: float = 0.0
        self.id_compra = self.gerar_id_compra()
        
        self.setup_ui()

    def setup_ui(self):
        """Initialize all UI components"""
        self.setup_cabecalho()
        self.setup_info_compra()
        self.setup_botoes_itens()
        self.setup_form_item()
        self.setup_lista_itens()
        self.setup_pagamento()
        self.setup_finalizacao()

    def setup_cabecalho(self):
        """Setup header section"""
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)

        btn_voltar = Botao(frame_topo, "← Voltar", self.voltar_menu, largura=100)
        btn_voltar.pack(side="left", padx=5)

        titulo = ctk.CTkLabel(frame_topo, text="Registrar Compra", 
                             font=("Arial", 24, "bold"))
        titulo.pack(side="left", padx=20)

    def setup_info_compra(self):
        """Setup purchase information section"""
        frame_info = ctk.CTkFrame(self)
        frame_info.pack(fill="x", pady=10, padx=20)

        ctk.CTkLabel(frame_info, text="Atendente:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w")
        
        self.atendente_entry = ctk.CTkEntry(frame_info, width=200)
        self.atendente_entry.grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(frame_info, text=f"ID da Compra: {self.id_compra}", 
                    font=("Arial", 12, "bold")).grid(
            row=0, column=2, padx=20, pady=5)

    def setup_botoes_itens(self):
        """Setup item buttons section"""
        frame_botoes = ctk.CTkFrame(self)
        frame_botoes.pack(pady=10, padx=20, fill="x")

        btn_estoque = Botao(frame_botoes, "+ Item do Estoque", 
                           self.mostrar_form_estoque, largura=180)
        btn_estoque.pack(side="left", padx=5)

        btn_manual = Botao(frame_botoes, "+ Item fora do Estoque", 
                          self.mostrar_form_manual, largura=200)
        btn_manual.pack(side="left", padx=5)

    def setup_form_item(self):
        """Setup item form section"""
        self.frame_form_item = ctk.CTkFrame(self)
        # Initially hidden
        self.frame_form_item.pack_forget()

    def setup_lista_itens(self):
        """Setup items list section"""
        self.frame_lista = ctk.CTkScrollableFrame(self, width=750, height=250)
        self.frame_lista.pack(pady=10, padx=20, fill="both", expand=True)

    def setup_pagamento(self):
        """Setup payment section"""
        self.frame_pag = ctk.CTkFrame(self)
        self.frame_pag.pack(pady=10, padx=20, fill="x")

        # Main payment widgets - using grid
        ctk.CTkLabel(self.frame_pag, text="Forma de pagamento:").grid(
            row=0, column=0, padx=5, pady=5, sticky="w")

        self.forma_var = ctk.StringVar(value="Pix")
        formas_pagamento = ["Pix", "Cartão", "Dinheiro"]
        
        ctk.CTkOptionMenu(self.frame_pag, values=formas_pagamento,
                         variable=self.forma_var, 
                         command=self.atualizar_forma_pag).grid(
            row=0, column=1, padx=5, pady=5, sticky="w")

        # Frame for dynamic payment widgets - using pack inside this frame
        self.frame_pag_dinamico = ctk.CTkFrame(self.frame_pag)
        self.frame_pag_dinamico.grid(row=0, column=2, padx=10, pady=5, sticky="w")

        # Payment-specific widgets (initially empty)
        self.recebido_entry = ctk.CTkEntry(
            self.frame_pag_dinamico, placeholder_text="Valor recebido (R$)", width=150)
        self.label_troco = ctk.CTkLabel(self.frame_pag_dinamico, text="")

    def setup_finalizacao(self):
        """Setup finalization section"""
        # Frame para agrupar total e botão finalizar no canto direito
        frame_final = ctk.CTkFrame(self, fg_color="transparent")
        frame_final.pack(fill="x", pady=10, padx=20)
        
        # Label do total alinhado à direita
        self.label_total = ctk.CTkLabel(frame_final, text="Total: R$ 0.00", 
                                    font=("Arial", 16, "bold"))
        self.label_total.pack(side="right", padx=(0, 20), pady=5)
        
        # Botão finalizar compra alinhado à direita
        btn_finalizar = Botao(frame_final, "Finalizar Compra", 
                            self.finalizar_compra, largura=200)
        btn_finalizar.pack(side="right", padx=(0, 20), pady=5)

    # === Database Methods ===
    def criar_tabelas(self):
        """Create necessary database tables"""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS compras (
                    id TEXT PRIMARY KEY,
                    atendente TEXT,
                    data TEXT,
                    total REAL,
                    forma_pagamento TEXT,
                    recebido REAL,
                    troco REAL
                )
            """)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS itens_compra (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    id_compra TEXT,
                    nome_item TEXT,
                    quantidade INTEGER,
                    valor_unitario REAL,
                    FOREIGN KEY (id_compra) REFERENCES compras(id)
                )
            """)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Erro ao criar tabelas: {e}")

    def gerar_id_compra(self) -> str:
        """Generate unique purchase ID"""
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

    # === Navigation ===
    def voltar_menu(self):
        """Return to main menu"""
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # === Item Management ===
    def mostrar_form_estoque(self):
        """Show stock item form"""
        self.mostrar_form("Item do estoque:")

    def mostrar_form_manual(self):
        """Show manual item form"""
        self.mostrar_form("Item fora do estoque:")

    def mostrar_form(self, label_text: str):
        """Show item form with specified label"""
        self.frame_form_item.pack(pady=5, padx=20, fill="x")
        
        # Clear previous form
        for widget in self.frame_form_item.winfo_children():
            widget.destroy()

        # Create form widgets
        ctk.CTkLabel(self.frame_form_item, text=label_text).grid(
            row=0, column=0, padx=5, pady=5)
        
        self.item_nome = ctk.CTkEntry(self.frame_form_item, placeholder_text="Nome")
        self.item_nome.grid(row=0, column=1, padx=5, pady=5)

        self.item_qtd = ctk.CTkEntry(self.frame_form_item, placeholder_text="Qtd")
        self.item_qtd.grid(row=0, column=2, padx=5, pady=5)

        self.item_valor = ctk.CTkEntry(self.frame_form_item, 
                                      placeholder_text="Valor unitário (R$)")
        self.item_valor.grid(row=0, column=3, padx=5, pady=5)

        btn_adicionar = Botao(self.frame_form_item, "Adicionar", 
                             self.adicionar_item, largura=100)
        btn_adicionar.grid(row=0, column=4, padx=5, pady=5)

    def adicionar_item(self):
        """Add item to purchase"""
        try:
            nome = self.item_nome.get().strip()
            qtd = int(self.item_qtd.get())
            valor = float(self.item_valor.get())

            if not nome:
                raise ValueError("Nome do item é obrigatório")
            if qtd <= 0:
                raise ValueError("Quantidade deve ser maior que zero")
            if valor < 0:
                raise ValueError("Valor não pode ser negativo")

            self.itens_compra.append({
                "nome": nome, 
                "qtd": qtd, 
                "valor": valor
            })
            
            self.atualizar_lista()
            self.frame_form_item.pack_forget()

        except ValueError as e:
            print(f"Erro ao adicionar item: {e}")
        except Exception as e:
            print(f"Erro inesperado ao adicionar item: {e}")

    def atualizar_lista(self):
        """Update items list display"""
        # Clear current list
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        # Calculate total and display items
        self.total = 0.0
        for item in self.itens_compra:
            total_item = item["qtd"] * item["valor"]
            self.total += total_item
            
            texto = (f"{item['nome']} | Qtd: {item['qtd']} | "
                    f"Unit: R${item['valor']:.2f} | Total: R${total_item:.2f}")
            
            label = ctk.CTkLabel(self.frame_lista, text=texto, anchor="w")
            label.pack(fill="x", padx=5, pady=2)

        self.label_total.configure(text=f"Total: R$ {self.total:.2f}")

    # === Payment Methods ===
    def atualizar_forma_pag(self, forma_pagamento: str):
        """Update payment method interface"""
        self.limpar_widgets_pagamento()

        if forma_pagamento == "Dinheiro":
            self.recebido_entry.pack(side="left", padx=10, pady=5)
            self.recebido_entry.bind("<KeyRelease>", self.calcular_troco)
            self.label_troco.pack(side="left", padx=10, pady=5)

        elif forma_pagamento == "Cartão":
            self.setup_cartao_interface()

    def limpar_widgets_pagamento(self):
        """Clear payment widgets"""
        # Clear the dynamic payment frame
        for widget in self.frame_pag_dinamico.winfo_children():
            widget.pack_forget()

    def setup_cartao_interface(self):
        """Setup credit card interface"""
        self.cartao_tipo_var = ctk.StringVar(value="Crédito")
        self.cartao_tipo_menu = ctk.CTkOptionMenu(
            self.frame_pag_dinamico,
            values=["Crédito", "Débito"],
            variable=self.cartao_tipo_var,
            command=self.atualizar_tipo_cartao,
            width=120
        )
        self.cartao_tipo_menu.pack(side="left", padx=10, pady=5)

    def atualizar_tipo_cartao(self, tipo_cartao: str):
        """Update credit card type interface"""
        if hasattr(self, "parcelas_menu"):
            self.parcelas_menu.pack_forget()

        if tipo_cartao == "Crédito":
            self.setup_parcelamento()

    def setup_parcelamento(self):
        """Setup installment options"""
        self.parcelas_var = ctk.StringVar(value="1")
        self.parcelas_menu = ctk.CTkOptionMenu(
            self.frame_pag_dinamico,
            values=[str(i) for i in range(1, 13)],
            variable=self.parcelas_var,
            width=80
        )
        self.parcelas_menu.pack(side="left", padx=10, pady=5)

    def calcular_troco(self, event=None):
        """Calculate change for cash payment"""
        try:
            recebido = float(self.recebido_entry.get())
            troco = recebido - self.total
            
            if troco < 0:
                self.label_troco.configure(
                    text=f"Faltam: R$ {abs(troco):.2f}", 
                    text_color="red")
            else:
                self.label_troco.configure(
                    text=f"Troco: R$ {troco:.2f}", 
                    text_color="green")
                
        except ValueError:
            self.label_troco.configure(text="")

    # === Finalization ===
    def finalizar_compra(self):
        """Finalize the purchase"""
        try:
            if not self.validar_compra():
                return

            # Process payment data
            forma_pag = self.forma_var.get()
            recebido, troco = self.calcular_valores_pagamento(forma_pag)

            # Save to database
            self.salvar_compra_no_banco(recebido, troco, forma_pag)
            self.salvar_itens_no_banco()
            
            self.conn.commit()
            print("Compra registrada com sucesso!")
            self.voltar_menu()

        except Exception as e:
            print(f"Erro ao finalizar compra: {e}")

    def validar_compra(self) -> bool:
        """Validate purchase before finalization"""
        if not self.atendente_entry.get().strip():
            print("Erro: Atendente é obrigatório")
            return False
            
        if not self.itens_compra:
            print("Erro: Adicione pelo menos um item")
            return False

        forma_pag = self.forma_var.get()
        if forma_pag == "Dinheiro":
            try:
                recebido = float(self.recebido_entry.get())
                if recebido < self.total:
                    print("Erro: Valor recebido é menor que o total")
                    return False
            except ValueError:
                print("Erro: Valor recebido inválido")
                return False

        return True

    def calcular_valores_pagamento(self, forma_pag: str) -> tuple[float, float]:
        """Calculate payment values based on payment method"""
        if forma_pag == "Dinheiro":
            recebido = float(self.recebido_entry.get())
            troco = recebido - self.total
            return recebido, troco
        else:
            return 0.0, 0.0

    def salvar_compra_no_banco(self, recebido: float, troco: float, forma_pag: str):
        """Save purchase to database"""
        self.cursor.execute("""
            INSERT INTO compras VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            self.id_compra, 
            self.atendente_entry.get().strip(),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            self.total, 
            forma_pag, 
            recebido, 
            troco
        ))

    def salvar_itens_no_banco(self):
        """Save purchase items to database"""
        for item in self.itens_compra:
            self.cursor.execute("""
                INSERT INTO itens_compra (id_compra, nome_item, quantidade, valor_unitario)
                VALUES (?, ?, ?, ?)
            """, (self.id_compra, item["nome"], item["qtd"], item["valor"]))

    def __del__(self):
        """Ensure database connection is closed"""
        if hasattr(self, 'conn'):
            self.conn.close()