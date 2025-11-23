import customtkinter as ctk
from ui.app_window import App


ctk.set_appearance_mode("Light") 
ctk.set_default_color_theme("blue")

if __name__ == "__main__":
    app = App()
    
    app.mainloop()