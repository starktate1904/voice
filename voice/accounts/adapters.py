from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from django.utils.text import slugify

class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def populate_user(self, request, sociallogin, data):
        user = super().populate_user(request, sociallogin, data)

        email = data.get("email")
        if email:
            user.username = slugify(email.split("@")[0])

        return user
