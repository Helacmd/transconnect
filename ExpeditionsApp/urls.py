from django.urls import path
from .views import home,afficher,listExpeditions,detail,ExpeditionListView,ExpeditionCreateView,ExpeditionDetailView,ExpeditionUpdateView,ExpeditionDeleteView
from .models import Expedition
app_name='expedition'
urlpatterns =[
    path('',home,name='home'),
    #path('home/',home,name='home'),
    path('afficher/<str:name>',afficher,name='afficher'),
    path('list/',listExpeditions,name='list_expeditions'),
    path('detail/<int:expedition_id>/',detail,name='detail'),
    path('listView/',ExpeditionListView.as_view(),name='listcbv'),
    path('detailView/<int:pk>/',ExpeditionDetailView.as_view(),name='detailcbv'),
    path('deleteView/<int:pk>/',ExpeditionDeleteView.as_view(),name='deletecbv'),
    path('CreateView/',ExpeditionCreateView.as_view(),name='createcbv'),
    path('UpdateView/<int:pk>/',ExpeditionUpdateView.as_view(),name='updatecbv'),
]