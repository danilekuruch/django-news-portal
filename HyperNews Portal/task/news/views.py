import datetime
import itertools
import random
from collections import OrderedDict

from django.forms.fields import CharField
from django.views.generic.base import TemplateView
from django.conf import settings
from django.forms import Form, Textarea
from django.views.generic.edit import FormView
import json


class HomePage(TemplateView):
    template_name = 'news/home_page.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        articles = self.get_articles()
        if self.request.GET.get('q'):
            articles = [article for article in articles if self.request.GET.get('q') in article["title"]]

        for article in articles:
            article["created"] = datetime.datetime.strptime(article["created"], "%Y-%m-%d %H:%M:%S")

        context["article_groups"] = self.group_sort_by_date(articles)

        return context

    def group_sort_by_date(self, articles):
        articles.sort(key=lambda x: x["created"].date())

        grouped = itertools.groupby(articles, key=lambda x: x["created"].date())

        grouped_list = [
            (created_date, list(group))
            for created_date, group in grouped
        ]

        return OrderedDict(
            (
                created_date.strftime("%Y-%m-%d"),
                sorted(group, key=lambda x: x["created"], reverse=True)
            )
            for created_date, group in sorted(grouped_list, key=lambda x: x[0], reverse=True)
        )

    def get_articles(self):
        with open(settings.NEWS_JSON_PATH) as file:
            return json.load(file)


class ArticlePage(TemplateView):
    template_name = 'news/article_page.html'

    def get_context_data(self, post_id, **kwargs):
        context = super().get_context_data(**kwargs)

        with open(settings.NEWS_JSON_PATH) as file:
            context['article'] = next(filter(lambda article: article['link'] == post_id, json.load(file)), None)

        return context


class CreateArticleForm(Form):
    title = CharField(label="title", required=True)
    text = CharField(label="text", widget=Textarea, required=True)


class CreateArticleFormView(FormView):
    template_name = "news/create_article_form.html"
    form_class = CreateArticleForm
    success_url = "/news/"

    def form_valid(self, form):
        with open(settings.NEWS_JSON_PATH) as file:
            articles = json.load(file)

        links = list(map(lambda article_json: article_json['link'], articles))
        while (link := random.randrange(0, 1_000_000, 1)) in links:
            pass

        article = {
            "title": form.cleaned_data["title"],
            "text": form.cleaned_data["text"],
            "link": link,
            "created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        articles.append(article)

        with open(settings.NEWS_JSON_PATH, "w") as file:
            json.dump(articles, file)

        return super().form_valid(form)
