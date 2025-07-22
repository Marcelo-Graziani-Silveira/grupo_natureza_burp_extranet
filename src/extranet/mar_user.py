# Classe para gerenciar o usuário MAR

class MARUser:
    def __init__(self, id: str, name: str, password: str, display_name: str, correlation_id: dict):
        self.id = id
        self.name = name
        self.password = password
        self.display_name = display_name
        self.correlation_id = correlation_id

    def get_id(self):
        return self.id

    def get_name(self):
        return self.name

    def get_correlation_id(self):
        return self.correlation_id
    
    def get_password(self):
        return self.password
    
    def get_display_name(self):
        return self.display_name
    
    
    
