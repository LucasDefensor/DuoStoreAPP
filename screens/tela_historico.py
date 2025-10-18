import customtkinter as ctk
import sqlite3
from components.botao import Botao
from datetime import datetime

class TelaHistorico(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master

        # === Banco de dados ===
        self.conn = sqlite3.connect("duostore.db")
        self.cursor = self.conn.cursor()

        # === Cabeçalho ===
        frame_topo = ctk.CTkFrame(self, corner_radius=0)
        frame_topo.pack(fill="x", pady=10, padx=20)
        
        Botao(frame_topo, "← Voltar", self.voltar_menu, largura=100).pack(side="left", padx=5)
        titulo = ctk.CTkLabel(frame_topo, text="Histórico de Compras", font=("Arial", 24, "bold"))
        titulo.pack(side="left", padx=20)

        # === Lista de compras ===
        self.frame_lista = ctk.CTkScrollableFrame(self, width=800, height=400)
        self.frame_lista.pack(pady=10, padx=20, fill="both", expand=True)

        self.carregar_historico()

    # ==== Voltar ====
    def voltar_menu(self):
        from screens.tela_menu import TelaMenu
        self.master.mostrar_tela(TelaMenu)

    # ==== Carregar histórico do DB ====
    def carregar_historico(self):
        for w in self.frame_lista.winfo_children():
            w.destroy()

        try:
            self.cursor.execute("SELECT * FROM compras ORDER BY data DESC")
            compras = self.cursor.fetchall()

            if not compras:
                ctk.CTkLabel(self.frame_lista, text="Nenhuma compra registrada.", font=("Arial", 14)).pack(pady=20)
                return

            for compra in compras:
                id_compra, atendente, data, total, forma_pag, recebido, troco = compra
                data_format = datetime.strptime(data, "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M")
                texto_compra = f"ID: {id_compra} | Atendente: {atendente} | Data: {data_format} | Total: R${total:.2f} | Pagamento: {forma_pag}"
                
                frame_compra = ctk.CTkFrame(self.frame_lista)
                frame_compra.pack(fill="x", pady=5, padx=5)

                ctk.CTkLabel(frame_compra, text=texto_compra, font=("Arial", 12, "bold"), anchor="w").pack(fill="x", padx=5, pady=2)

                # Puxar itens da compra
                self.cursor.execute("SELECT nome_item, quantidade, valor_unitario FROM itens_compra WHERE id_compra=?", (id_compra,))
                itens = self.cursor.fetchall()
                for nome_item, qtd, valor in itens:
                    ctk.CTkLabel(frame_compra, text=f"  - {nome_item} | Qtd: {qtd} | Unit: R${valor:.2f}", anchor="w").pack(fill="x", padx=20, pady=1)

        except Exception as e:
            ctk.CTkLabel(self.frame_lista, text=f"Erro ao carregar histórico: {e}", text_color="red").pack(pady=20)
