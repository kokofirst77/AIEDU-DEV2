from django.urls import path
from . import views

app_name = 'board'

urlpatterns = [
    path('', views.home, name='home'),
    path('calendar/', views.calendar_view, name='calendar'),
    path('kwml/', views.kwml_view, name='kwml'),

    # 공지사항
    path('notice/', views.board_list, {'board_type': 'notice'}, name='notice-list'),
    path('notice/create/', views.board_create, {'board_type': 'notice'}, name='notice-create'),
    path('notice/<int:pk>/', views.board_detail, {'board_type': 'notice'}, name='notice-detail'),
    path('notice/<int:pk>/edit/', views.board_edit, {'board_type': 'notice'}, name='notice-edit'),
    path('notice/<int:pk>/delete/', views.board_delete, {'board_type': 'notice'}, name='notice-delete'),
    path('notice/<int:pk>/comment/add/', views.comment_add, {'board_type': 'notice'}, name='notice-comment-add'),
    path('notice/<int:pk>/comment/<int:comment_pk>/delete/', views.comment_delete, {'board_type': 'notice'}, name='notice-comment-delete'),

    # 학습자료
    path('data/', views.board_list, {'board_type': 'data'}, name='data-list'),
    path('data/create/', views.board_create, {'board_type': 'data'}, name='data-create'),
    path('data/<int:pk>/', views.board_detail, {'board_type': 'data'}, name='data-detail'),
    path('data/<int:pk>/edit/', views.board_edit, {'board_type': 'data'}, name='data-edit'),
    path('data/<int:pk>/delete/', views.board_delete, {'board_type': 'data'}, name='data-delete'),
    path('data/<int:pk>/comment/add/', views.comment_add, {'board_type': 'data'}, name='data-comment-add'),
    path('data/<int:pk>/comment/<int:comment_pk>/delete/', views.comment_delete, {'board_type': 'data'}, name='data-comment-delete'),
]
