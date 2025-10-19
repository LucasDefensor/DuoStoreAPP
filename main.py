import customtkinter as ctk
from screens.tela_menu import TelaMenu

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Duo Store V2")
        self.geometry("800x600")

        self.tela_atual = None
        self.mostrar_tela(TelaMenu)

    def mostrar_tela(self, tela):
        if self.tela_atual:
            self.tela_atual.destroy()
        self.tela_atual = tela(self)
        self.tela_atual.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = App()
    app.mainloop()
