from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="home"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("contact/submit/", views.submit_contact, name="submit_contact"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap_xml"),
]
