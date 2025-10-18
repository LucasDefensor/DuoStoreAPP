import customtkinter as ctk
from components.botao import Botao
from screens.tela_cadastroCompra import TelaCompra
from screens.tela_estoque import TelaEstoque
from screens.tela_historico import TelaHistorico

class TelaMenu(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        # Frame lateral (menu)
        frame_lateral = ctk.CTkFrame(self, width=220, corner_radius=10)
        frame_lateral.pack(side="left", fill="y", padx=20, pady=20)

        # Botões no menu lateral (padding agora no componente)
        Botao(frame_lateral, "Registrar Compra", self.registrar_compra, pad_x=20, pad_y=10).pack(anchor="w")
        Botao(frame_lateral, "Estoque", self.ver_estoque, pad_x=20, pad_y=10).pack(anchor="w")
        Botao(frame_lateral, "Historico", self.ver_historico, pad_x=20, pad_y=10).pack(anchor="w")

        # Frame para conteúdo principal
        frame_conteudo = ctk.CTkFrame(self, corner_radius=10)
        frame_conteudo.pack(side="left", fill="both", expand=True, padx=(0,20), pady=20)

    # Funções dos botões
    def registrar_compra(self):
        self.master.mostrar_tela(TelaCompra)

    def ver_estoque(self):
        self.master.mostrar_tela(TelaEstoque)

    def ver_historico(self):
        self.master.mostrar_tela(TelaHistorico)
