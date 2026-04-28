from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.shortcuts import get_object_or_404, redirect
from django.utils.http import urlsafe_base64_decode
from chat.models import User
from rest_framework.response import Response

class AuthService:
    @staticmethod
    def generate_verification_link(request, user):
        uid = urlsafe_base64_encode(force_bytes(user.id))
        token = default_token_generator.make_token(user)
        domain = request.get_host()
        return f"http://{domain}/verification_link/{uid}/{token}/"

    @staticmethod
    def verify_email(request, uidb64, token):
        uid = urlsafe_base64_decode(uidb64).decode()
        user = get_object_or_404(User, id=uid)
        if default_token_generator.check_token(user, token):
            user.is_verified = True
            user.is_active = 1
            user.is_admin = 1
            user.save()
            return 'verification_success'  # Show a success page
        else:
            return 'verification_failed'

class ForgetPasswordService:

    @staticmethod
    def generate_link_for_resetpassword(request, user):
        uid = urlsafe_base64_encode(force_bytes(user.id))
        token = default_token_generator.make_token(user)
        domain = request.get_host()
        return f"http://{domain}/rest_password_link/{uid}/{token}/"

    @staticmethod
    def verify_rest_password(request,uidb64, token,password):
        uid = urlsafe_base64_decode(uidb64).decode()
        user = get_object_or_404(User, id=uid)
        print("user obj-->", user)
        print("user uid-->", uid)
        if default_token_generator.check_token(user, token):
            user.set_password(password)
            user.save()
            return True

        else:
            return False