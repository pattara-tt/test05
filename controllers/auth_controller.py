from models.services import AuthService

class AuthController:
    def __init__(self, app):
        self.app = app
        self.service = AuthService()

    def login(self, email: str):
        user = self.service.login(email)
        self.app.set_session(user["email"], user["role"], user["student_id"])

        if user["role"] == "admin":
            self.app.show_admin_student_list()
        else:
            self.app.show_student_profile(user["student_id"])
