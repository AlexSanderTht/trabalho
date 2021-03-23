from django.urls import path
from .views import a1_flex_lira, a1_flex_dil, a1_flex_rigidez, a1_flex_sup, a1_flex_vao, a1flex_calc

urlpatterns = [
    path('', a1flex_calc, name='a1flex'),
    path('vao/', a1_flex_vao, name='flex_vao'),
    path('lira/', a1_flex_lira, name='flex_lira'),
    path('rigidez/', a1_flex_rigidez, name='flex_rigidez'),
    path('dil/', a1_flex_dil, name='flex_dil'),
    path('sup/', a1_flex_sup, name='flex_sup')
]
