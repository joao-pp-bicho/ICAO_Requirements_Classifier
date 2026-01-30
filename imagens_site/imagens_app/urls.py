"""
URL configuration for imagens_site project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views

from django.contrib import admin
from django.urls import path
from . import views
from django.views.generic.base import RedirectView
from django.urls import include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('avaliacao/', views.avaliacao, name='avaliacao'),
    path('', views.start_app, name='start_app'),
    path('fim_avaliacao/', views.fim_avaliacao, name='fim_avaliacao'),
    path('meio_avaliacao', views.meio_avaliacao, name='meio_avaliacao'),
    path('login', views.login_david, name='home'),
    path('authenticated', views.authenticated, name='authenticated'),



    #path("", views.login, name="login"),
    #path("oauth2/callback/", views.callback2, name="callback"),
    #path("logout/", views.logout2, name="logout"),

    path("accounts/oauth2/callback/", views.callback2, name="callback"),
    path("accounts/logout/", views.logout2, name="logout"),


    #path('accounts/', include(("okta_o_auth2.urls", "okta_oauth2"), namespace="okta_oauth2")),
]