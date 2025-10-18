# components/botao.py
import customtkinter as ctk

class Botao(ctk.CTkButton):
    def __init__(self, master, texto, comando, largura=200, altura=40, pad_x=0, pad_y=0):
        super().__init__(
            master,
            text=texto,
            command=comando,
            width=largura,
            height=altura,
            corner_radius=15,
            fg_color="#2E8B57",
            hover_color="#3CB371",
            text_color="white",
            font=("Arial", 14, "bold")
        )
        # armazenar padding, mas não sobrescrever pack
        self.pad_x = pad_x
        self.pad_y = pad_y


