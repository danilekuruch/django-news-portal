from django.urls import path
from django.views.generic import RedirectView

from news.views import HomePage, ArticlePage, CreateArticleFormView

urlpatterns = [
    path('news/', HomePage.as_view(), name='home'),
    path('', RedirectView.as_view(url='/news/')),
    path('news/<int:post_id>/', ArticlePage.as_view(), name='article'),
    path('news/create/', CreateArticleFormView.as_view(), name='article'),
]
